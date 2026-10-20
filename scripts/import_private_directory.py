"""Finite owner-only ERP import. No upload endpoint, email or network activity.

Run through the backend environment after the owner has signed in personally.
The reviewed source workbook is hashed, never stored in the app or indexed.
"""
from pathlib import Path
from collections import Counter
from contextlib import closing
import argparse
import hashlib
import json
import os
import sqlite3
import time
import re
import stat
import subprocess
import tempfile

from saqr.controls.local_accounts import owner_database,import_authorization,check_database_location
from saqr.storage.database import Database,utc_now
from saqr.storage.directory import InternalDirectory
from pydantic import ValidationError,TypeAdapter
from saqr.contracts.directory import DirectoryInput

SOURCE_FIELDS={'Source Excel row','SUPPLIER_NUMBER','SUPPLIER_NAME','SUPPLIER_TYPE','PRODUCTS_SERVICES_CATEGORY','BUSINESS_CLASSIFICATION','TRADE_LICENSE_NUM','TRADE_LICENSE_EXPIRY','INCOME_TAX_ID','TRN','CONTACT_NAME','CONTACT_EMAIL','VENDOR_SITE_CODE','ADDRESS1','ADDRESS2','SITE_PHONE','SITE_EMAIL','CITY','STATE','COUNTRY','POSTAL_CODE','ENABLED_FLAG'}
SEARCH_FIELDS=['SUPPLIER_NUMBER','SUPPLIER_NAME','SUPPLIER_TYPE','PRODUCTS_SERVICES_CATEGORY','BUSINESS_CLASSIFICATION','CITY','STATE','COUNTRY','ENABLED_FLAG']
SOURCE_TYPES={'Supplier','Contractor','Consultant','Services','Government'}


def strict_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Duplicate JSON field in import bundle')
        result[key]=value
    return result


def validate_bundle(payloads,source_sha256,expected_suppliers,expected_contacts):
    if not isinstance(payloads,list) or not 1<=len(payloads)<=5000:raise ValueError('Use a finite record bundle')
    if not all(isinstance(p,dict) and isinstance(p.get('fields'),dict) for p in payloads):raise ValueError('Use explicit record objects and field objects')
    if type(expected_suppliers) is not int or not 1<=expected_suppliers<=2500 or type(expected_contacts) is not int or not 0<=expected_contacts<=5000:raise ValueError('Use bounded approved record counts')
    adapter=TypeAdapter(DirectoryInput)
    for payload in payloads:adapter.validate_python(payload)
    suppliers={p.get('fields',{}).get('Supplier ID'):p['fields'] for p in payloads if p.get('kind')=='Suppliers'}
    counts=Counter(p.get('kind') for p in payloads)
    if counts['Suppliers']!=expected_suppliers or len(suppliers)!=expected_suppliers or counts['Evidence']!=expected_suppliers or counts['Contacts']!=expected_contacts:
        raise ValueError('Supplier/evidence/contact counts differ from the approved bundle')
    if set(counts)-{'Suppliers','Evidence','Contacts'}:raise ValueError('Unexpected record kind')
    seen_suppliers=set();seen_rows=set()
    for p in payloads:
        f=p.get('fields',{})
        if p.get('kind')=='Suppliers':
            metadata=json.loads(f.get('Notes') or '{}')
            if not isinstance(metadata,dict):raise ValueError('Use an explicit source metadata object')
            if metadata.get('source_sha256')!=source_sha256:raise ValueError('Source digest does not match')
            if f.get('Products or Services')!='Not provided in the ERP export.' or any(f.get(k) for k in ['Areas Served','Website','Legal Name','Confirmed By','Confirmation Date','Evidence ID']):
                raise ValueError('Do not infer missing supplier facts')
        if p.get('kind')=='Evidence':
            ref=f.get('Supplier ID');supplier=suppliers.get(ref)
            if not supplier or ref in seen_suppliers:raise ValueError('Each imported supplier needs exactly one source evidence record')
            seen_suppliers.add(ref)
            notes=json.loads(f.get('Notes') or '{}')
            if not isinstance(notes,dict):raise ValueError('Use an explicit source metadata object')
            rows=notes.get('non_bank_source_rows')
            if not isinstance(rows,list) or not 1<=len(rows)<=20:raise ValueError('Use bounded original non-bank source rows')
            for row in rows:
                if not isinstance(row,dict) or set(row)!=SOURCE_FIELDS or row['SUPPLIER_TYPE'] not in SOURCE_TYPES:raise ValueError('Employee, bank or unexpected source fields are excluded')
                if not isinstance(row['SUPPLIER_NUMBER'],str) or ref!='MBZ-'+row['SUPPLIER_NUMBER'] or row['SUPPLIER_NAME']!=supplier['Supplier Name']:raise ValueError('Source row does not belong to its supplier')
                if type(row['Source Excel row']) is not int or row['Source Excel row'] in seen_rows:raise ValueError('Duplicate or invalid source row reference')
                seen_rows.add(row['Source Excel row'])
            exact='\n'.join(dict.fromkeys(json.dumps({k:r[k] for k in SEARCH_FIELDS},ensure_ascii=False,sort_keys=True) for r in rows))
            if f.get('Exact Passage or Observation')!=exact:raise ValueError('Only the approved safe source projection may enter BM25')
            if source_sha256 not in f.get('Source Reference',''):raise ValueError('Evidence source digest is missing')
        if p.get('kind')=='Contacts' and (f.get('Supplier ID') not in suppliers or f.get('Last Confirmed Date')):
            raise ValueError('Contacts must remain linked, historical private references')
    return dict(counts)


def checked_path(value, *, private=False):
    path=Path(value).absolute()
    if any(p.is_symlink() for p in (path,*path.parents)):
        raise ValueError('Private import paths must not use symlinks')
    path=path.resolve()
    if path.parent==path:raise ValueError('Use a private file path, not a filesystem root')
    if private and any((p/'.git').exists() or ((p/'HEAD').is_file() and (p/'objects').is_dir() and (p/'refs').is_dir()) for p in path.parents):
        raise ValueError('Keep private source bundles, backups and receipts outside Git')
    return path


def validate_paths(database,bundle,source,backup_path,receipt):
    paths=[checked_path(database),*(checked_path(p,private=True) for p in (bundle,source,backup_path,receipt))]
    if len(set(paths))!=len(paths):raise ValueError('Database, inputs, backup and receipt need distinct paths')
    for i,p in enumerate(paths):
        for q in paths[:i]:
            if p.exists() and q.exists() and os.path.samefile(p,q):raise ValueError('Import paths must not alias the same file')
    check_database_location(paths[0])
    for p in paths[:3]:
        if not p.is_file() or not stat.S_ISREG(p.stat().st_mode):raise ValueError('Use existing regular input files')
    bundle=paths[1]
    if bundle.stat().st_uid!=os.getuid() or bundle.stat().st_mode&0o077 or bundle.stat().st_size>64*1024*1024:
        raise ValueError('Use an owner-only bounded private bundle')
    if paths[3].exists():raise ValueError('Choose a new private backup path')
    for p in paths[3:]:
        parent=next(q for q in p.parents if q.exists())
        if parent.stat().st_uid!=os.getuid() or not parent.is_dir():raise ValueError('The OS account must own private output directories')
        if p.exists() and (not p.is_file() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077):
            raise ValueError('An existing receipt must be an owner-only regular file')
    return paths


def file_digest(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as source:
        for block in iter(lambda:source.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def write_receipt(path,result):
    path=checked_path(path,private=True);path.parent.mkdir(parents=True,exist_ok=True,mode=0o700);path.parent.chmod(0o700)
    temporary=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,prefix='.saqr-import-',delete=False) as f:
            temporary=Path(f.name);os.chmod(temporary,0o600)
            json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
        os.replace(temporary,path)
        fd=os.open(path.parent,os.O_RDONLY)
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:
        if temporary:temporary.unlink(missing_ok=True)


def backup(database,destination):
    destination=checked_path(destination,private=True)
    if destination==Path(database).resolve():raise ValueError('Backup must not replace its source')
    destination.parent.mkdir(parents=True,exist_ok=True,mode=0o700);destination.parent.chmod(0o700)
    fd=os.open(destination,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.close(fd)
    end=time.monotonic()+30
    def progress(*_):
        if time.monotonic()>end:raise TimeoutError('Database backup deadline exhausted')
    try:
        with closing(sqlite3.connect(f'file:{database}?mode=ro',uri=True,timeout=.05)) as source,closing(sqlite3.connect(destination)) as target:
            source.backup(target,pages=128,progress=progress,sleep=.01)
    except BaseException:
        destination.unlink(missing_ok=True);raise


def main():
    parser=argparse.ArgumentParser(description='Import the reviewed private non-bank ERP bundle after personal sign-in.')
    parser.add_argument('--database',required=True)
    parser.add_argument('--username',required=True)
    parser.add_argument('--bundle',required=True)
    parser.add_argument('--source-file',required=True)
    parser.add_argument('--source-sha256',required=True)
    parser.add_argument('--bundle-sha256',required=True)
    parser.add_argument('--expected-suppliers',required=True,type=int)
    parser.add_argument('--expected-contacts',required=True,type=int)
    parser.add_argument('--backup',required=True)
    parser.add_argument('--receipt',required=True)
    args=parser.parse_args()
    for value in (args.source_sha256,args.bundle_sha256):
        if not re.fullmatch('[0-9a-f]{64}',value):raise ValueError('Use exact reviewed SHA-256 digests')
    path,bundle,source,backup_path,receipt=validate_paths(args.database,args.bundle,args.source_file,args.backup,args.receipt)
    data=bundle.read_bytes()
    if hashlib.sha256(data).hexdigest()!=args.bundle_sha256:raise ValueError('The cleaned bundle differs from the reviewed private preview')
    if file_digest(source)!=args.source_sha256:raise ValueError('The original source workbook changed')
    payloads=json.loads(data,object_pairs_hook=strict_object,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Non-finite JSON')))
    counts=validate_bundle(payloads,args.source_sha256,args.expected_suppliers,args.expected_contacts)
    owner_database(path);db=Database(path);authorization=import_authorization(db,args.username)
    if receipt.exists():
        if receipt.stat().st_size>1024*1024:raise ValueError('Existing receipt is not a bounded matching import receipt')
        prior=json.loads(receipt.read_text(),object_pairs_hook=strict_object)
        if not isinstance(prior,dict) or any(prior.get(k)!=v for k,v in {'source_sha256':args.source_sha256,'bundle_sha256':args.bundle_sha256,'owner_id':authorization['principal_id']}.items()):
            raise ValueError('An existing receipt belongs to a different or legacy import; choose a new path')
    backup(path,backup_path)
    result=InternalDirectory(db,authorization['principal_id']).import_private_batch(payloads,source_sha256=args.source_sha256,authorization=authorization)
    result['bundle_sha256']=args.bundle_sha256
    result.update(counts=counts,imported_at=utc_now(),status='imported_needs_review',source_rows_indexed_as_safe_projection=True)
    try:write_receipt(receipt,result)
    except OSError:
        raise SystemExit('Import committed, but its receipt could not be saved. Replay the identical reviewed bundle with a new backup path to recover the receipt.') from None
    for suffix in ('','-wal','-shm','-journal'):
        side=Path(str(path)+suffix)
        if side.exists():side.chmod(0o600)
    print(json.dumps({'status':result['status'],'counts':counts,'replayed':result['replayed']}))


if __name__=='__main__':
    try:main()
    except ValidationError:raise SystemExit('Import stopped: a record failed native validation. No record values are printed.') from None
    except (ValueError,OSError,TimeoutError,sqlite3.Error,subprocess.SubprocessError) as exc:raise SystemExit('Import stopped: '+str(exc)) from None

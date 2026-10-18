"""Historical offline WET/parser regression; not the current live acquisition route.

Use automatic_discovery_fixture.py for the current recipe-driven comparison.
No network is permitted by this recorded legacy fixture.
"""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from saqr.storage.database import Database,utc_now
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.supplier_collection import SupplierCollection


class RecordedReader:
    def execute(self,kind,*,url):
        if kind=='robots':return {'sources':[{'text':'User-agent: *\nAllow: /'}]}
        hub='directory' in url
        text='Recorded directory lists event photography serving Dubai.' if hub else 'Known Studio provides event photography serving Dubai.'
        return {'sources':[{'url':url,'title':'Directory' if hub else 'Known Studio','text':text}],
                'links':['https://known.example.com/services'] if hub else [],'response_bytes':len(text.encode())}


def run():
    with TemporaryDirectory(prefix='saqr-acquisition-') as folder:
        db=Database(Path(folder)/'fixture.db');db.migrate();index=SupplierIndex(db)
        base={'label':'Synthetic acquisition fixture','permission':'permitted','permission_basis':'Author-created fixtures; no live access permission claimed','fixture':True}
        index.save_profile({**base,'id':'fixture-hub','kind':'trusted_hub','seed_urls':['https://directory.example.com/']},actor='offline-evaluation')
        index.save_profile({**base,'id':'fixture-archive','kind':'wider_web_archive'},actor='offline-evaluation')
        text=b'Novel Studio provides event photography serving Dubai.'
        raw=(f'WARC/1.0\r\nWARC-Type: conversion\r\nWARC-Target-URI: https://novel.example.com/services\r\nWARC-Date: 2025-01-01T00:00:00+00:00\r\nContent-Length: {len(text)}\r\n\r\n'.encode()+text+b'\r\n\r\n')
        flow=SupplierCollection(db,reader=RecordedReader(),archive_fetch=lambda *a,**k:raw)
        started=perf_counter()
        hub=flow.start({'source_id':'fixture-hub','expected_config_id':'','request_key':'hub-comparison','fixture':True,'max_requests':10},actor='offline-evaluation')
        for _ in range(4):hub=flow.step(hub['id'])
        before=index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)
        archive=flow.start({'source_id':'fixture-archive','expected_config_id':'','request_key':'archive-comparison','fixture':True,'max_requests':2,'archive_manifest':[{'url':'https://data.commoncrawl.org/crawl-data/fixture/sample.wet.gz','sha256':hashlib.sha256(raw).hexdigest()}]},actor='offline-evaluation')
        for _ in range(2):archive=flow.step(archive['id'])
        after=index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)
        return {'data_class':'synthetic_fixture','independent_labels':False,'network_requests':0,'as_of':utc_now(),
            'hubs_only':{'documents':len(before),'usage':hub['usage']},'hubs_plus_archive':{'documents':len(after),'archive_usage':archive['usage']},
            'novel_urls':sorted({h['url'] for h in after}-{h['url'] for h in before}),
            'archive_dates_preserved':all(h['freshness']=='historical' and not h['checked_at'] for h in after if h['route']=='wider_web_archive'),
            'elapsed_seconds':perf_counter()-started,'database_bytes':db.path.stat().st_size,
            'release':'offline only; this proves route composition, not real supplier coverage or useful sourcing quality'}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
    Path(args.output).write_text(json.dumps(run(),indent=2)+'\n')

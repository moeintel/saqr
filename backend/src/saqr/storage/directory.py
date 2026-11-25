"""Permission-bound internal records, exact field round trips and local retrieval.

These records never enter public collection. Known suppliers remain leads until
the existing case-specific qualification and evidence checks are performed.
"""
from __future__ import annotations
from datetime import UTC, date, datetime
from decimal import Decimal
from contextlib import nullcontext
import hashlib
import json
import re
from pydantic import TypeAdapter

from saqr.contracts.directory import DirectoryInput, FIELD_MODELS, MONEY_COLUMNS, legacy_money_fields
from saqr.controls.access import ROLE_PERMISSIONS
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import CaseRepository, new_id, normalize_identity, supplier_website
from saqr.workflows.research_retrieval import passages

KINDS=tuple(FIELD_MODELS)
REFERENCE_KINDS={'Evidence ID':'Evidence','Agreement Evidence ID':'Evidence','Outcome Evidence ID':'Evidence',
 'Replaces Evidence ID':'Evidence','Replaces Check ID':'Checks','Replaces Knowledge ID':'Knowledge'}
SEARCH_KINDS=('Suppliers','Evidence','Capabilities','Knowledge')
SUPPLIER_SORT_FIELDS={'updated','number','name','categories','city','country','website','review'}


def quotation_money(quote):
    """Only explicit native equivalents; no tax, fee or total calculation."""
    commercial=read_json(quote['commercial_json'],{}) or {}
    return {'Unit Price':quote['unit_price'],'Delivery Charge':quote['delivery_charge'],
            'Tax Amount':None,'Other Charges':None,
            'Quoted Total':commercial.get('quoted_grand_total')}

def supplier_browse_values(fields,reference):
    # Display provenance only; never infer a category or change canonical fields.
    number=fields.get('Supplier ID') or reference
    notes=fields.get('Notes')
    if isinstance(notes,str) and len(notes)<=16384:
        try:
            original=json.loads(notes)
            candidate=original.get('erp_supplier_number') if isinstance(original,dict) else None
            if isinstance(candidate,str) and candidate.strip():number=candidate
        except ValueError:pass
    categories=[v.strip() for v in re.split(r'[;\n]+',fields.get('Primary Category') or '') if v.strip()]
    return {'supplier_number':number,'categories':list(dict.fromkeys(categories))}

def _supplier_order(value):
    # Natural numbers without int conversion limits; original strings stay intact.
    return tuple((0,len(v.lstrip('0') or '0'),v.lstrip('0') or '0') if v.isascii() and v.isdigit() else (1,v.casefold()) for v in re.split(r'([0-9]+)',value))

SUPPLIER_BROWSE_FIELDS=('Supplier ID','Supplier Name','Legal Name','Primary Category','City','Country','Products or Services','Website')


class InternalDirectory:
    def __init__(self,database,principal_id):
        self.database=database
        self.principal_id=principal_id

    def _permissions(self,principal_id):
        if not principal_id or not self.database.fetch_one("SELECT id FROM principals WHERE id=? AND status='active'",(principal_id,)):
            return set()
        return set().union(*(ROLE_PERMISSIONS.get(r['role'],()) for r in self.database.fetch_all('SELECT role FROM workspace_roles WHERE principal_id=?',(principal_id,))))

    def _case_ids(self,principal_id,operate=False):
        permission='case:operate' if operate else 'case:view'
        if permission not in self._permissions(principal_id):return set()
        return {r['case_id'] for r in self.database.fetch_all('SELECT case_id,access_level FROM case_access WHERE principal_id=?',(principal_id,))
                if not operate or r['access_level'] in {'operate','owner'}}

    def _all(self):
        rows={r['id']:r for r in self.database.fetch_all('SELECT * FROM directory_records')}
        grants={key:set() for key in rows};refs={key:[] for key in rows}
        for r in self.database.fetch_all('SELECT * FROM directory_grants'):grants[r['record_id']].add(r['principal_id'])
        for r in self.database.fetch_all('SELECT * FROM directory_references'):refs[r['record_id']].append(r)
        return rows,grants,refs

    def _readable(self,record_id,principal_id,records,grants,refs,seen=None):
        seen=set() if seen is None else seen
        if record_id in seen:return True
        row=records.get(record_id)
        if not row or 'directory:read' not in self._permissions(principal_id):return False
        cases=self._case_ids(principal_id)
        if row['access_scope']=='Case only' and row['case_id'] and row['case_id'] not in cases:return False
        for table,key in (('evidence',row['source_evidence_id']),('quotations',row['source_quotation_id'])):
            if key:
                original=self.database.fetch_one(f'SELECT case_id FROM {table} WHERE id=?',(key,))
                if not original or original['case_id'] not in cases:return False
        owner=row['owner_id']==principal_id
        if row['archived'] and not owner:return False
        if owner:
            allowed=True
        elif not row['permission_resolved'] or read_json(row['unresolved_json']):
            allowed=False
        elif row['access_scope']=='Workspace':allowed=True
        elif row['access_scope']=='Case only':allowed=bool(row['case_id'] and row['case_id'] in cases)
        else:allowed=principal_id in grants.get(record_id,set())
        if not allowed:return False
        seen=seen|{record_id}
        dependencies=([row['supplier_id']] if row['supplier_id'] else [])+[r['target_id'] for r in refs.get(record_id,[]) if not r['relation'].startswith('Replaces ')]
        return all(self._readable(key,principal_id,records,grants,refs,seen) for key in dependencies)

    def _view(self,row,refs=None,*,superseded=False):
        origin=None
        for table,key in (('evidence',row['source_evidence_id']),('quotations',row['source_quotation_id'])):
            if key:origin=self.database.fetch_one(f'SELECT * FROM {table} WHERE id=?',(key,))
        result={'id':row['id'],'kind':row['kind'],'reference':row['reference'],'supplier_id':row['supplier_id'],
            'owner_id':row['owner_id'],'origin_case_id':origin['case_id'] if origin else None,'origin_supplier_id':origin['supplier_id'] if origin else None,'data_label':row['data_label'],'fields':read_json(row['payload_json']),
            'version':row['version'],'archived':bool(row['archived']),'access_scope':row['access_scope'],
            'permission_resolved':bool(row['permission_resolved']),'superseded':superseded,'unresolved':read_json(row['unresolved_json']),
            'case_id':row['case_id'],'source_evidence_id':row['source_evidence_id'],'source_quotation_id':row['source_quotation_id'],
            'references':{**({'Supplier ID':row['supplier_id']} if row['supplier_id'] else {}),**{r['relation']:r['target_id'] for r in (refs or [])}},
            'principal_ids':[r['principal_id'] for r in self.database.fetch_all('SELECT principal_id FROM directory_grants WHERE record_id=? ORDER BY principal_id',(row['id'],))],
            'created_at':row['created_at'],'updated_at':row['updated_at'],
            'qualification_notice':'Directory relationships and checks do not qualify a supplier for a case.'}
        if row['kind']=='Offers':
            legacy=legacy_money_fields(result['fields'])
            if legacy:result['legacy_money_fields']=legacy
            if origin and row['source_quotation_id']:
                unstated=[alias for alias,value in quotation_money(origin).items()
                          if value is None and result['fields'].get(alias) is not None]
                if unstated:result['unstated_money_fields']=unstated
        return result

    def get(self,record_id,*,browse=False):
        with self.database.read_snapshot():
            records,grants,refs=self._all()
            if not self._readable(record_id,self.principal_id,records,grants,refs):raise PermissionError('Directory record is unavailable')
            result=self._view(records[record_id],refs.get(record_id),superseded=record_id in self._superseded_ids())
            if browse and result['kind']=='Suppliers':result.update(supplier_browse_values(result['fields'],result['reference']))
            return result

    def list(self,*,kind=None,data_class='recorded',query='',limit=50,offset=0,case_id=None,review='all',sort='updated',direction='desc'):
        if kind is not None and kind not in KINDS:raise ValueError('Choose a directory record type')
        if data_class not in {'recorded','fixture'}:raise ValueError('Choose recorded or fixture data')
        if not 1<=limit<=100 or offset<0:raise ValueError('Use a bounded directory page')
        if review not in {'all','needs_review'} or (review!='all' and kind!='Suppliers'):raise ValueError('Choose a supplier review filter')
        supplier_view=kind=='Suppliers'
        if sort not in SUPPLIER_SORT_FIELDS or direction not in {'asc','desc'}:raise ValueError('Choose a supplier sort order')
        if not supplier_view and (sort!='updated' or direction!='desc'):raise ValueError('Sorting is available for suppliers')
        if supplier_view and (not isinstance(query,str) or len(query)>200):raise ValueError('Use a bounded supplier query')
        term=query.strip().casefold() if supplier_view else query.casefold()
        with self.database.read_snapshot():
            records,grants,refs=self._all();visible=[];retired=self._superseded_ids()
            browse={}
            summary={'total_suppliers':0,'needs_review':0,'private_to_you':False};all_private=True;private_ids=set()
            for row in records.values():
                if row['archived'] or (row['data_label']=='development_fixture')!=(data_class=='fixture') or (kind and row['kind']!=kind):continue
                if case_id and row['case_id']!=case_id:continue
                if not self._readable(row['id'],self.principal_id,records,grants,refs):continue
                fields=read_json(row['payload_json'])
                if supplier_view:
                    browse[row['id']]=supplier_browse_values(fields,row['reference'])
                    summary['total_suppliers']+=1
                    needs_review=fields.get('Relationship Status')=='Needs review'
                    summary['needs_review']+=int(needs_review)
                    private=row['owner_id']==self.principal_id and row['access_scope']=='Restricted' and not grants[row['id']] and not row['case_id'] and not row['source_evidence_id'] and not row['source_quotation_id']
                    all_private=all_private and private
                    if private:private_ids.add(row['id'])
                    if review=='needs_review' and not needs_review:continue
                    if term and not any(term in str(value or '').casefold() for value in [*(fields.get(key) for key in SUPPLIER_BROWSE_FIELDS),browse[row['id']]['supplier_number']]):continue
                elif term and term not in json_text(fields).casefold():continue
                visible.append(row)
            visible.sort(key=lambda r:r['id'])
            if supplier_view and sort!='updated':
                def sort_value(row):
                    fields=read_json(row['payload_json']);details=browse[row['id']]
                    if sort=='number':return details['supplier_number']
                    if sort=='categories':return '; '.join(details['categories'])
                    return fields.get({'name':'Supplier Name','city':'City','country':'Country','website':'Website','review':'Relationship Status'}[sort]) or ''
                known=[r for r in visible if sort_value(r).strip()]
                unknown=[r for r in visible if not sort_value(r).strip()]
                known.sort(key=lambda r:_supplier_order(sort_value(r)),reverse=direction=='desc')
                visible=known+unknown
            else:visible.sort(key=lambda r:(r['updated_at'],r['id']),reverse=direction=='desc')
            items=[self._view(r,refs.get(r['id']),superseded=r['id'] in retired) for r in visible[offset:offset+limit]]
            if supplier_view:
                for item in items:
                    item['private_to_you']=item['id'] in private_ids
                    item.update(browse[item['id']])
            result={'items':items,
                    'total':len(visible),'offset':offset,'next_offset':offset+limit if offset+limit<len(visible) else None}
            if supplier_view:
                summary['private_to_you']=bool(summary['total_suppliers'] and all_private)
                result['summary']=summary
            return result

    def _resolve(self,reference,kind,data_label,records,grants,refs):
        if not reference:return None
        exact=records.get(reference)
        candidates=[exact] if exact else [r for r in records.values() if r['reference']==reference and r['owner_id']==self.principal_id]
        candidates=[r for r in candidates if r['kind']==kind and r['data_label']==data_label and not r['archived']]
        candidates=[r for r in candidates if self._readable(r['id'],self.principal_id,records,grants,refs)]
        if len(candidates)!=1:return None
        return candidates[0]

    def _case_reference(self,reference):
        if not reference:return None
        row=self.database.fetch_one('SELECT id FROM cases WHERE id=?',(reference,))
        if not row and re.fullmatch(r'PR-\d+',reference):row=self.database.fetch_one('SELECT id FROM cases WHERE serial_number=?',(int(reference[3:]),))
        if row and row['id'] in self._case_ids(self.principal_id):return row['id']
        return None

    def save(self,payload,record_id=None,*,_connection=None):
        typed=TypeAdapter(DirectoryInput).validate_python(payload)
        fields=typed.fields.model_dump(mode='json',by_alias=True)
        reference=fields[next(iter(FIELD_MODELS[typed.kind].model_fields.values())).alias]
        with (self.database.transaction() if _connection is None else nullcontext(_connection)) as c, self.database.bind_reads(c):
            if 'directory:write' not in self._permissions(self.principal_id):raise PermissionError('Directory writing is not permitted')
            records,grants,refs=self._all();old=records.get(record_id) if record_id else None
            if record_id and (not old or old['owner_id']!=self.principal_id or not self._readable(record_id,self.principal_id,records,grants,refs)):
                raise PermissionError('Only the accessible record owner may change it')
            if old and (old['archived'] or old['kind']!=typed.kind or old['data_label']!=typed.data_label or old['reference']!=reference):
                raise ValueError('Record type, preparation ID and data class are immutable; create a replacement')
            if old and old['version']!=typed.expected_version:raise ValueError('Directory record changed. Refresh before saving')
            if not old and typed.expected_version:raise ValueError('A new record starts at version zero')
            if not old and c.execute('SELECT id FROM directory_records WHERE owner_id=? AND kind=? AND reference=? AND data_label=?',
                    (self.principal_id,typed.kind,reference,typed.data_label)).fetchone():raise ValueError('This preparation ID already exists for this record type')
            corrections=[];carried=[]
            if old and typed.kind=='Offers':
                previous=read_json(old['payload_json'])
                submitted={MONEY_COLUMNS[name] for name in typed.fields.model_fields_set if name in MONEY_COLUMNS}
                for alias in legacy_money_fields(previous):
                    if alias in submitted:
                        if fields[alias] is None:raise ValueError('A legacy monetary value needs a reviewed exact replacement, not clearing or a numeric echo')
                        corrections.append(alias)
                    else:
                        fields[alias]=previous[alias]
                        carried.append(alias)
                if carried:
                    for alias in ('Currency','Unit','Quantity','Item or Service','Scope and Deliverables','Price Includes or Excludes','Revision'):
                        before,after=previous.get(alias),fields.get(alias)
                        same=(Decimal(str(before))==Decimal(str(after))) if alias=='Quantity' and before is not None and after is not None else before==after
                        if not same:raise ValueError('Review the legacy monetary values before changing their currency, basis, scope or revision')
            for source_key in ('source_evidence_id','source_quotation_id'):
                if old and old[source_key] and getattr(typed,source_key)!=old[source_key]:raise ValueError('Original source binding is immutable; create a corrected replacement')
            unresolved=[];links={};parent=None
            supplier_reference=fields.get('Supplier ID') if typed.kind!='Suppliers' else None
            if supplier_reference:
                parent=self._resolve(typed.references.get('Supplier ID',supplier_reference),'Suppliers',typed.data_label,records,grants,refs)
                if not parent:unresolved.append('Supplier ID')
                else:
                    if supplier_reference not in {parent['id'],parent['reference']}:raise ValueError('Supplier preparation reference does not match its selected identity')
                    links['Supplier ID']=parent['id']
            if old and old['supplier_id'] and (not parent or parent['id']!=old['supplier_id']):
                raise ValueError('Supplier binding is immutable; create a corrected replacement')
            primary_alias=next(iter(FIELD_MODELS[typed.kind].model_fields.values())).alias
            allowed_refs=(set(REFERENCE_KINDS)&set(fields))-{primary_alias}
            if typed.kind!='Suppliers' and 'Supplier ID' in fields:allowed_refs.add('Supplier ID')
            if set(typed.references)-allowed_refs:raise ValueError('Unknown directory reference field')
            for relation,kind in REFERENCE_KINDS.items():
                if relation==primary_alias:continue
                ref=fields.get(relation)
                if not ref:continue
                target=self._resolve(typed.references.get(relation,ref),kind,typed.data_label,records,grants,refs)
                if old and target and target['id']==old['id'] and relation.startswith('Replaces '):raise ValueError('Replacement cycle is not allowed')
                if not target or (old and target['id']==old['id']):unresolved.append(relation);continue
                if ref not in {target['id'],target['reference']}:raise ValueError('The preparation reference does not match its selected record')
                if relation.startswith('Replaces '):
                    if target['owner_id']!=self.principal_id:raise PermissionError('Only the owner may replace a record')
                    if target['supplier_id']!=(parent['id'] if parent else None):raise ValueError('A replacement must retain its supplier binding')
                    edges=[(r['record_id'],r['target_id']) for links_ in refs.values() for r in links_ if r['relation'].startswith('Replaces ')]+self._replacement_edges()
                    pending=[target['id']];seen=set()
                    while pending:
                        item=pending.pop()
                        if old and item==old['id']:raise ValueError('Replacement cycle is not allowed')
                        if item in seen:continue
                        seen.add(item);pending.extend(b for a,b in edges if a==item)
                expected_parent=parent['id'] if parent else (old['id'] if old and typed.kind=='Suppliers' else None)
                if typed.kind=='Suppliers' and not old and target['supplier_id']:raise ValueError('Evidence is already bound to another directory identity')
                if target['supplier_id'] and expected_parent and target['supplier_id']!=expected_parent:raise ValueError('Evidence or replacement belongs to another supplier')
                links[relation]=target['id']
            case_id=self._case_reference(typed.case_id)
            field_case=self._case_reference(fields.get('Case Reference'))
            if typed.case_id and not case_id:raise PermissionError('Referenced case is unavailable')
            if typed.case_id and fields.get('Case Reference') and field_case!=case_id:raise ValueError('The template case reference and access case must agree')
            if fields.get('Case Reference') and not field_case:unresolved.append('Case Reference')
            case_id=case_id or field_case
            if case_id:
                case=c.execute('SELECT data_label FROM cases WHERE id=?',(case_id,)).fetchone()
                if (case['data_label']=='development_fixture')!=(typed.data_label=='development_fixture'):raise ValueError('Case and directory data class differ')
            quotation=None
            for table,key,required_kind in (('evidence',typed.source_evidence_id,'Evidence'),('quotations',typed.source_quotation_id,'Offers')):
                if not key:continue
                if typed.kind!=required_kind:raise ValueError('Original case references need their matching record type')
                source=c.execute(f'SELECT * FROM {table} WHERE id=?',(key,)).fetchone()
                if not source or source['case_id'] not in self._case_ids(self.principal_id):raise PermissionError('Original case record is unavailable')
                original_case=c.execute('SELECT data_label FROM cases WHERE id=?',(source['case_id'],)).fetchone()
                native_class=c.execute('SELECT data_label FROM suppliers WHERE id=?',(source['supplier_id'],)).fetchone() if source['supplier_id'] else None
                if native_class and native_class['data_label']=='development_fixture' and typed.data_label!='development_fixture':raise ValueError('Fixture source identity cannot become recorded directory evidence')
                if (original_case['data_label']=='development_fixture')!=(typed.data_label=='development_fixture'):raise ValueError('Original record and directory data class differ')
                if source['supplier_id'] and parent:
                    native=c.execute('SELECT name,website FROM suppliers WHERE id=?',(source['supplier_id'],)).fetchone()
                    identity=read_json(parent['payload_json'])
                    if not native or normalize_identity(native['name'])!=normalize_identity(identity['Supplier Name']) or not supplier_website(identity.get('Website')) or supplier_website(native['website'])!=supplier_website(identity['Website']):
                        raise ValueError('Original case record belongs to a different or unconfirmed supplier identity')
                if table=='evidence':
                    if fields['Exact Passage or Observation'] not in source['passage']:raise ValueError('Retain an exact passage from the original case evidence')
                    observed=fields.get('Observed or Captured Date')
                    if observed and observed!=(source['observed_at'] or '')[:10]:raise ValueError('The observation date must match the original source; unknown stays unknown')
                if table=='quotations':
                    quotation=source
                    for alias,key_name in (('Currency','currency'),('Unit Price','unit_price'),('Delivery Charge','delivery_charge'),('Quantity','quantity'),('Revision','revision')):
                        if fields.get(alias) is not None and source[key_name] is not None:
                            left,right=(str(fields[alias]),str(source[key_name])) if alias in {'Currency','Revision'} else (Decimal(str(fields[alias])),Decimal(str(source[key_name])))
                            if left!=right:raise ValueError('The directory offer differs from the linked original quotation')
            if corrections:
                from saqr.contracts.money import source_amount
                from saqr.domain.validity import quotation_validity
                # Existing clients echo text inputs on every full update. An
                # unchanged old source link is not an explicit price review.
                if old['source_quotation_id']:
                    raise ValueError('Keep the legacy value omitted and unverified; its original source binding is immutable. Create a corrected replacement record for a new quotation.')
                if (not quotation or not parent or case_id!=quotation['case_id']
                        or not fields.get('Currency') or fields['Currency']!=quotation['currency']):
                    raise ValueError('A legacy monetary correction needs its reviewed original quotation, currency, supplier and case')
                latest=c.execute('SELECT id FROM quotations WHERE case_id=? AND supplier_id=? ORDER BY revision DESC LIMIT 1',
                    (quotation['case_id'],quotation['supplier_id'])).fetchone()
                quote={**dict(quotation),'commercial':read_json(quotation['commercial_json'],{})}
                if latest['id']!=quotation['id'] or quotation_validity(quote)['status'] in {'expired','unresolved'}:
                    raise ValueError('Review the current quotation revision before correcting legacy money')
                evidence=c.execute('SELECT * FROM evidence WHERE id=? AND case_id=? AND supplier_id=?',
                    (quotation['source_evidence_id'],quotation['case_id'],quotation['supplier_id'])).fetchone()
                if not evidence:raise ValueError('A legacy monetary correction needs retained quotation source evidence')
                repository=CaseRepository(self.database)
                version=repository.require_case(quotation['case_id'])['active_requirement_version']
                equivalents=quotation_money(quotation)
                for alias in corrections:
                    value=fields[alias];basis=fields.get('Unit') if alias=='Unit Price' else None
                    if alias=='Unit Price' and not basis:
                        raise ValueError('A reviewed unit-price replacement needs its explicit pricing basis')
                    if equivalents[alias] is None or Decimal(value)!=Decimal(str(equivalents[alias])):
                        raise ValueError('The quotation does not explicitly state this exact replacement amount')
                    record={'supplier_id':quotation['supplier_id'],'passage':evidence['passage'],'page':evidence['page'],
                        'value':{'value_type':'money','value':value,'currency':fields['Currency'],
                            'case_id':quotation['case_id'],'requirement_version':version,
                            'subject_kind':'offer','subject_ref':quotation['id']}}
                    context=repository.money_source_context(quotation['case_id'],record)
                    if not context or not source_amount(value,fields['Currency'],basis,evidence['passage'],source=context['text']):
                        raise ValueError('The complete retained quotation source does not verify this replacement currency, amount and basis')
            scope=fields.get('Access Scope') or 'Unspecified'
            principals=set(typed.principal_ids)
            labels=fields.get('Allowed Users or Groups') or ''
            for label in filter(None,(p.strip() for p in re.split(r'[;,\n]',labels))):
                if c.execute("SELECT id FROM principals WHERE id=? AND status='active'",(label,)).fetchone():principals.add(label)
                else:unresolved.append('Allowed Users or Groups: '+label)
            for principal in principals:
                if not c.execute("SELECT id FROM principals WHERE id=? AND status='active'",(principal,)).fetchone():raise ValueError('Use existing active principal IDs for access grants')
            if scope=='Workspace' and 'directory:share' not in self._permissions(self.principal_id):raise PermissionError('Workspace sharing requires the existing Data Owner responsibility')
            if scope=='Case only' and not case_id:unresolved.append('Case-only access needs a resolved case')
            if scope=='Named group' and not principals:unresolved.append('Named group needs resolved principal IDs')
            resolved=scope!='Unspecified' and not any(x.startswith(('Allowed Users','Case Reference','Case-only','Named group')) for x in unresolved)
            now=utc_now();ident=old['id'] if old else new_id('directory');version=old['version']+1 if old else 1
            values=(typed.kind,reference,parent['id'] if parent else None,self.principal_id,typed.data_label,scope,case_id,typed.source_evidence_id,
                typed.source_quotation_id,int(resolved),json_text(unresolved),json_text(fields),version,now)
            if old:
                c.execute('''UPDATE directory_records SET kind=?,reference=?,supplier_id=?,owner_id=?,data_label=?,access_scope=?,case_id=?,source_evidence_id=?,
                    source_quotation_id=?,permission_resolved=?,unresolved_json=?,payload_json=?,version=?,updated_at=? WHERE id=?''',(*values,ident))
            else:
                c.execute('''INSERT INTO directory_records(kind,reference,supplier_id,owner_id,data_label,access_scope,case_id,source_evidence_id,
                    source_quotation_id,permission_resolved,unresolved_json,payload_json,version,updated_at,id,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',(*values,ident,now))
            c.execute('DELETE FROM directory_grants WHERE record_id=?',(ident,))
            c.executemany('INSERT INTO directory_grants VALUES (?,?)',[(ident,p) for p in sorted(principals)])
            c.execute('DELETE FROM directory_references WHERE record_id=?',(ident,))
            c.executemany('INSERT INTO directory_references VALUES (?,?,?)',[(ident,key,target) for key,target in links.items() if key!='Supplier ID'])
            c.execute('DELETE FROM directory_passages WHERE record_id=?',(ident,))
            # Contacts and offer prices never enter the research passage index.
            if typed.kind in SEARCH_KINDS:
                text=self._search_text(typed.kind,fields)
                c.executemany('INSERT INTO directory_passages VALUES (?,?,?)',[(ident,str(pos),text) for pos,text in passages(text)])
            snapshot={'fields':fields,'data_label':typed.data_label,'references':links,'principal_ids':sorted(principals),'case_id':case_id,
                'source_evidence_id':typed.source_evidence_id,'source_quotation_id':typed.source_quotation_id,'archived':False,'unresolved':unresolved}
            if carried:snapshot['legacy_money_fields']=carried
            if corrections:snapshot['monetary_correction']={'fields':corrections,'source_quotation_id':quotation['id'],
                'quotation_revision':quotation['revision'],'previous_version':old['version']}
            c.execute('INSERT INTO directory_versions VALUES (?,?,?,?,?)',(ident,version,json_text(snapshot),self.principal_id,now))
        return self.get(ident)

    def import_private_batch(self,payloads,*,source_sha256,authorization=None,deadline_seconds=120):
        """Finite owner-only import, using exactly the normal native save path.

        This is an OS-owner CLI boundary, not a public upload endpoint. Reference
        uniqueness and source identity make an interrupted post-commit retry
        inspectable without overwriting edited or partly existing records.
        """
        import time
        from saqr.controls.local_accounts import require_import_session
        if not re.fullmatch('[0-9a-f]{64}',source_sha256):raise ValueError('Use the exact reviewed source digest')
        if not isinstance(payloads,list) or not 1<=len(payloads)<=5000 or len(json_text(payloads).encode())>64*1024*1024:
            raise ValueError('Use a finite private record batch')
        if not 1<=deadline_seconds<=180:raise ValueError('Use a finite import deadline')
        validated=[];seen=set()
        for p in payloads:
            typed=TypeAdapter(DirectoryInput).validate_python(p)
            f=typed.fields.model_dump(mode='json',by_alias=True)
            if typed.kind not in {'Suppliers','Evidence','Contacts'} or typed.data_label!='user_supplied' or typed.principal_ids or typed.case_id or typed.source_evidence_id or typed.source_quotation_id or typed.references or typed.expected_version:
                raise ValueError('Only new, private, user-supplied directory records belong in this import')
            if f.get('Access Scope')!='Restricted' or f.get('Allowed Users or Groups') or f.get('Case Reference'):
                raise ValueError('Import visibility must be native owner only')
            if typed.kind=='Suppliers' and f.get('Relationship Status')!='Needs review':raise ValueError('Imported suppliers stay Needs review')
            if typed.kind=='Evidence' and (f.get('Review Status')!='Unreviewed' or f.get('Observed or Captured Date') or f.get('Date Checked') or f.get('Published Date')):
                raise ValueError('ERP source review and observation dates remain unknown')
            ref=f[next(iter(FIELD_MODELS[typed.kind].model_fields.values())).alias]
            if (typed.kind,ref) in seen:raise ValueError('Duplicate import preparation reference')
            seen.add((typed.kind,ref));validated.append((typed.kind,ref,f,typed.model_dump(mode='json',by_alias=True)))
        end=time.monotonic()+deadline_seconds
        with self.database.transaction(timeout=1) as c:
            token=self.database._read_connection.set(c)
            try:
                require_import_session(c,authorization,self.principal_id)
                owner=c.execute('SELECT p.status,p.issuer FROM principals p JOIN local_credentials l ON l.principal_id=p.id WHERE p.id=?',(self.principal_id,)).fetchone()
                if not owner or owner['status']!='active' or owner['issuer']!='urn:saqr:local':raise PermissionError('Use the real active local account as import owner')
                if 'directory:write' not in self._permissions(self.principal_id):raise PermissionError('Directory import is not permitted')
                config=c.execute("SELECT config_json FROM operating_config_versions WHERE status='active' ORDER BY version DESC LIMIT 1").fetchone()
                cfg=read_json(config['config_json']) if config else {}
                retrieval=cfg.get('retrieval',{})
                if retrieval.get('mode','bm25')!='bm25' or retrieval.get('reranking',{}).get('mode','off')!='off' or cfg.get('integrations',{}).get('search',{}).get('enabled') is not False or cfg.get('integrations',{}).get('mailbox',{}).get('enabled') is not False or cfg.get('release',{}).get('external_actions')!='disabled':
                    raise PermissionError('Keep BM25 default, reranking off and all live controls disabled before import')
                previous=[]
                for kind,ref,fields,p in validated:
                    row=c.execute('SELECT * FROM directory_records WHERE owner_id=? AND kind=? AND reference=? AND data_label=?',(self.principal_id,kind,ref,'user_supplied')).fetchone()
                    previous.append(row)
                if any(previous) and not all(previous):raise ValueError('A partial or colliding batch already exists. Review it without overwriting.')
                existing=all(previous)
                records=[]
                for (kind,ref,fields,p),old in zip(validated,previous):
                    if time.monotonic()>end:raise TimeoutError('Import deadline exhausted; the whole batch rolls back')
                    if existing:
                        record=self.get(old['id'])
                        if record['fields']!=fields or record['archived'] or record['principal_ids'] or not record['permission_resolved'] or record['unresolved']:
                            raise ValueError('An imported record changed. Do not silently overwrite it on replay.')
                    else:record=self.save(p,_connection=c)
                    if record['owner_id']!=self.principal_id or record['access_scope']!='Restricted' or record['principal_ids'] or not record['permission_resolved'] or record['unresolved']:
                        raise PermissionError('Imported record permissions or references did not resolve')
                    records.append({'id':record['id'],'kind':kind,'reference':ref})
                supplier_refs={ref for kind,ref,_,_ in validated if kind=='Suppliers'}
                for kind,ref,fields,_ in validated:
                    if kind!='Suppliers' and fields.get('Supplier ID') not in supplier_refs:raise ValueError('Supporting records must belong to this imported supplier batch')
                identities={(r['kind'],r['reference']):r['id'] for r in records}
                for kind,ref,fields,_ in validated:
                    native_id=identities[kind,ref]
                    current=c.execute('SELECT supplier_id,case_id,source_evidence_id,source_quotation_id FROM directory_records WHERE id=?',(native_id,)).fetchone()
                    actual={r['relation']:r['target_id'] for r in c.execute('SELECT relation,target_id FROM directory_references WHERE record_id=?',(native_id,))}
                    if current['supplier_id']:actual['Supplier ID']=current['supplier_id']
                    expected={}
                    if kind!='Suppliers':expected['Supplier ID']=identities['Suppliers',fields['Supplier ID']]
                    for relation,target_kind in REFERENCE_KINDS.items():
                        if relation==next(iter(FIELD_MODELS[kind].model_fields.values())).alias:continue
                        if fields.get(relation):
                            target=identities.get((target_kind,fields[relation]))
                            if not target:raise ValueError('Import reference leaves the approved batch')
                            expected[relation]=target
                    if actual!=expected or current['case_id'] or current['source_evidence_id'] or current['source_quotation_id']:
                        raise ValueError('Imported native references changed or do not match the approved bundle')
                for kind,ref,fields,_ in validated:
                    if kind=='Suppliers':
                        metadata=read_json(fields.get('Notes'),{})
                        if metadata.get('source_sha256')!=source_sha256:raise ValueError('Supplier source digest differs from the reviewed import')
                if time.monotonic()>end:raise TimeoutError('Import deadline exhausted; the whole batch rolls back')
                require_import_session(c,authorization,self.principal_id)
                c.execute("INSERT INTO access_audit VALUES (?,?,'CLI','private-directory-import',?,?, 'allow','Atomic owner-only import verified',?)",
                    (new_id('audit'),self.principal_id,'directory_import_replayed' if existing else 'directory_import_created',source_sha256,utc_now()))
            finally:self.database._read_connection.reset(token)
        return {'source_sha256':source_sha256,'owner_id':self.principal_id,'replayed':existing,'records':records}

    @staticmethod
    def _search_text(kind,fields):
        keys={'Suppliers':['Supplier Name','Legal Name','Primary Category','Products or Services','Areas Served'],
              'Evidence':['Source Title','Exact Passage or Observation'],
              'Capabilities':['Statement','Service or Product','Area or Location','Conditions or Exclusions'],
              'Knowledge':['Title','Category','Service or Product','Area or Location','Reusable Content','Applies When','Exceptions or Limits']}
        values=[]
        if kind=='Suppliers':
            try:number=read_json(fields.get('Notes'),{}).get('erp_supplier_number')
            except (ValueError,TypeError,AttributeError):number=None
            if number:values.append('Supplier number: '+str(number))
        for key in keys.get(kind,[]):
            value=str(fields.get(key) or '').strip()
            if value and value.casefold()!='not provided in the erp export.':values.append(value)
        # City is retained as address provenance, never an Areas Served claim.
        if kind=='Suppliers' and fields.get('City'):values.append('Office address city: '+fields['City'])
        return '\n'.join(values)

    def rebuild_search_projection(self,connection=None):
        """Explicit disposable maintenance; never edits native fields, versions or source dates."""
        from saqr.workflows.research_retrieval import passages
        with (nullcontext(connection) if connection is not None else self.database.transaction()) as c:
            rows=c.execute('SELECT id,kind,payload_json FROM directory_records WHERE archived=0').fetchall()
            c.execute('DELETE FROM directory_passages')
            for row in rows:
                text=self._search_text(row['kind'],read_json(row['payload_json']))
                c.executemany('INSERT INTO directory_passages VALUES (?,?,?)',[(row['id'],str(a),p) for a,p in passages(text)])
        return len(rows)

    def archive(self,record_id,expected_version):
        with self.database.transaction() as c:
            record=self.get(record_id)
            if record['owner_id']!=self.principal_id or 'directory:write' not in self._permissions(self.principal_id):raise PermissionError('Only the record owner may archive it')
            row=c.execute('SELECT * FROM directory_records WHERE id=?',(record_id,)).fetchone()
            if row['version']!=expected_version:raise ValueError('Directory record changed. Refresh before archiving')
            if row['archived']:return record
            version=row['version']+1;now=utc_now()
            c.execute('UPDATE directory_records SET archived=1,version=?,updated_at=? WHERE id=?',(version,now,record_id))
            c.execute('DELETE FROM directory_passages WHERE record_id=?',(record_id,))
            c.execute('INSERT INTO directory_versions VALUES (?,?,?,?,?)',(record_id,version,json_text({**record,'archived':True}),self.principal_id,now))
        return self.get(record_id)

    def versions(self,record_id):
        with self.database.read_snapshot():
            current=self.get(record_id)
            if current['owner_id']!=self.principal_id:raise PermissionError('Version history is available only to the record owner')
            records,grants,refs=self._all();items=[]
            for version in self.database.fetch_all('SELECT * FROM directory_versions WHERE record_id=? ORDER BY version DESC',(record_id,)):
                snapshot=read_json(version.pop('snapshot_json'))
                # Historical native references retain their original case access too.
                allowed=True
                historical_scope=snapshot.get('access_scope') or snapshot.get('fields',{}).get('Access Scope')
                if historical_scope=='Case only' and snapshot.get('case_id') and snapshot['case_id'] not in self._case_ids(self.principal_id):allowed=False
                for table,key in (('evidence',snapshot.get('source_evidence_id')),('quotations',snapshot.get('source_quotation_id'))):
                    origin=self.database.fetch_one(f'SELECT case_id FROM {table} WHERE id=?',(key,)) if key else None
                    if key and (not origin or origin['case_id'] not in self._case_ids(self.principal_id)):allowed=False
                for key,target in snapshot.get('references',{}).items():
                    if not key.startswith('Replaces ') and not self._readable(target,self.principal_id,records,grants,refs):allowed=False
                items.append({**version,'snapshot':snapshot if allowed else {'notice':'Original record access is no longer available'}})
            return {'items':items}


    def _case_reuse_allowed(self,record_id,case_id,records,refs,seen=None):
        seen=set() if seen is None else seen
        if record_id in seen:return True
        row=records[record_id]
        if row['access_scope']=='Case only' and row['case_id']!=case_id:return False
        if row['source_evidence_id']:
            source=self.database.fetch_one('SELECT case_id,confidentiality FROM evidence WHERE id=?',(row['source_evidence_id'],))
            if not source or (source['case_id']!=case_id and source['confidentiality']!='reusable'):return False
        children=([row['supplier_id']] if row['supplier_id'] else [])+[r['target_id'] for r in refs.get(record_id,[]) if not r['relation'].startswith('Replaces ')]
        return all(self._case_reuse_allowed(child,case_id,records,refs,seen|{record_id}) for child in children)

    def _shareable(self,record_id,case_id,records,grants,refs):
        case=self.database.fetch_one('SELECT data_label FROM cases WHERE id=?',(case_id,))
        row=records.get(record_id)
        if not case or not row or (case['data_label']=='development_fixture')!=(row['data_label']=='development_fixture'):return False
        viewers=[r['principal_id'] for r in self.database.fetch_all("SELECT a.principal_id FROM case_access a JOIN principals p ON p.id=a.principal_id WHERE a.case_id=? AND p.status='active'",(case_id,))
                 if case_id in self._case_ids(r['principal_id'])]
        return bool(viewers) and self._case_reuse_allowed(record_id,case_id,records,refs) and all(self._readable(record_id,p,records,grants,refs) for p in viewers)

    def link_supplier(self,record_id,case_id,*,expected_version,identity_reviewed):
        if identity_reviewed is not True:raise ValueError('Review the supplier identity explicitly before linking it')
        with self.database.transaction() as c:
            if case_id not in self._case_ids(self.principal_id,operate=True):raise PermissionError('Case operation is not permitted')
            if c.execute('SELECT status FROM cases WHERE id=?',(case_id,)).fetchone()[0]=='stopped':raise ValueError('Stopped cases cannot link or reaffirm supplier identities')
            records,grants,refs=self._all();row=records.get(record_id)
            if not row or row['kind']!='Suppliers' or not self._readable(record_id,self.principal_id,records,grants,refs):raise PermissionError('Directory supplier is unavailable')
            if row['archived'] or row['version']!=expected_version or not row['permission_resolved'] or read_json(row['unresolved_json']):raise ValueError('Review the current supplier and resolve its references/access before linking')
            if not self._shareable(record_id,case_id,records,grants,refs):raise PermissionError('Directory identity cannot be disclosed to every current case reader')
            fields=read_json(row['payload_json']);website=fields.get('Website')
            if not website or not supplier_website(website):raise ValueError('Review an explicit company website before identity linking')
            previous=c.execute('SELECT * FROM directory_case_links WHERE directory_supplier_id=? AND case_id=?',(record_id,case_id)).fetchone()
            if previous:
                native=c.execute('SELECT * FROM suppliers WHERE id=? AND case_id=?',(previous['supplier_id'],case_id)).fetchone()
                if not native or (native['data_label']=='development_fixture')!=(row['data_label']=='development_fixture') or normalize_identity(native['name'])!=normalize_identity(fields['Supplier Name']) or supplier_website(native['website'])!=supplier_website(website):
                    raise ValueError('Linked case identity differs; resolve it separately before linking again')
                if previous['directory_version']!=row['version']:
                    c.execute('UPDATE directory_case_links SET directory_version=?,actor_id=?,created_at=? WHERE directory_supplier_id=? AND case_id=?',(row['version'],self.principal_id,utc_now(),record_id,case_id))
                    repo=CaseRepository(self.database,allowed_case_ids={case_id})
                    repo._audit(c,case_id,self.principal_id,'directory_supplier_reaffirmed',{'directory_id':record_id,'version':row['version'],'supplier_id':previous['supplier_id'],'identity_reviewed':True})
                repo=CaseRepository(self.database,allowed_case_ids={case_id})
                status=repo.current_qualification(dict(native),repo.context_fingerprint(case_id))['qualification_status']
                return {**dict(previous),'directory_version':row['version'],'qualification_status':status}
            repo=CaseRepository(self.database,allowed_case_ids={case_id})
            supplier_id=repo._add_supplier(c,case_id,name=fields['Supplier Name'],website=website,data_label=row['data_label'])
            native=c.execute('SELECT * FROM suppliers WHERE id=?',(supplier_id,)).fetchone()
            if (native['data_label']=='development_fixture')!=(row['data_label']=='development_fixture'):raise ValueError('Existing case supplier data class differs from the directory')
            status=repo.current_qualification(dict(native),repo.context_fingerprint(case_id))['qualification_status']
            c.execute('INSERT INTO directory_case_links VALUES (?,?,?,?,?,?)',(record_id,case_id,supplier_id,self.principal_id,row['version'],utc_now()))
            repo._audit(c,case_id,self.principal_id,'directory_supplier_linked',{'directory_id':record_id,'version':row['version'],'supplier_id':supplier_id,'identity_reviewed':True})
            return {'directory_supplier_id':record_id,'case_id':case_id,'supplier_id':supplier_id,'directory_version':row['version'],'qualification_status':status}

    def _binding(self,record_id,records,refs,seen=None):
        seen=set() if seen is None else seen
        if record_id in seen:return []
        row=records[record_id];parts=[(row['id'],row['version'],row['archived'],row['permission_resolved'])]
        for table,key in (('evidence',row['source_evidence_id']),('quotations',row['source_quotation_id'])):
            if key:
                original=self.database.fetch_one(f'SELECT * FROM {table} WHERE id=?',(key,))
                parts.append((table,key,json_text(original)))
        children=([row['supplier_id']] if row['supplier_id'] else [])+[r['target_id'] for r in refs.get(record_id,[]) if not r['relation'].startswith('Replaces ')]
        for child in sorted(set(children)):parts+=self._binding(child,records,refs,seen|{record_id})
        return parts

    def _replacement_edges(self):
        # A completed replacement is a durable historical event, even if its
        # latest record is archived or its editable reference is later removed.
        return [(r['replacement'],r['target']) for r in self.database.fetch_all("""
            SELECT DISTINCT v.record_id AS replacement,j.value AS target
            FROM directory_versions v,json_each(v.snapshot_json,'$.references') j
            WHERE j.key LIKE 'Replaces %' AND json_array_length(v.snapshot_json,'$.unresolved')=0
              AND json_extract(v.snapshot_json,'$.fields."Access Scope"') IN ('Workspace','Named group','Case only','Restricted')
        """)]

    def _superseded_ids(self):
        return {target for _,target in self._replacement_edges()}

    def _eligible(self,record_id,records,refs,seen=None,retired=None):
        seen=set() if seen is None else seen
        if record_id in seen:return True
        retired=self._superseded_ids() if retired is None else retired
        row=records[record_id];fields=read_json(row['payload_json'])
        if record_id in retired:return False
        if row['archived'] or not row['permission_resolved'] or read_json(row['unresolved_json']):return False
        if fields.get('Relationship Status')=='Inactive':return False
        if fields.get('Review Due Date') and date.fromisoformat(fields['Review Due Date'])<date.today():return False
        if fields.get('Review Status') in {'Disputed','Withdrawn','Superseded'}:return False
        if row['kind']=='Evidence' and not (fields.get('Permission or Reuse Basis') or '').strip():return False
        if fields.get('Valid From') and date.fromisoformat(fields['Valid From'])>date.today():return False
        if fields.get('Valid Until') and date.fromisoformat(fields['Valid Until'])<date.today():return False
        if row['source_evidence_id']:
            source=self.database.fetch_one('SELECT * FROM evidence WHERE id=?',(row['source_evidence_id'],))
            if not source or source['evidence_status'] in {'contradicted','superseded'}:return False
            if fields['Exact Passage or Observation'] not in source['passage']:return False
            if fields.get('Observed or Captured Date') and fields['Observed or Captured Date']!=(source['observed_at'] or '')[:10]:return False
            if source['valid_until']:
                try:deadline=datetime.fromisoformat(source['valid_until'])
                except (ValueError,TypeError):return False
                if deadline.replace(tzinfo=deadline.tzinfo or UTC)<datetime.now(UTC):return False
            native_class=self.database.fetch_one('SELECT data_label FROM suppliers WHERE id=?',(source['supplier_id'],)) if source['supplier_id'] else None
            if native_class and native_class['data_label']=='development_fixture' and row['data_label']!='development_fixture':return False
            if source['supplier_id'] and row['supplier_id']:
                native=self.database.fetch_one('SELECT name,website FROM suppliers WHERE id=?',(source['supplier_id'],))
                company=read_json(records[row['supplier_id']]['payload_json'])
                if not native or normalize_identity(native['name'])!=normalize_identity(company['Supplier Name']) or not supplier_website(company.get('Website')) or supplier_website(native['website'])!=supplier_website(company.get('Website')):return False
        children=([row['supplier_id']] if row['supplier_id'] else [])+[r['target_id'] for r in refs.get(record_id,[]) if not r['relation'].startswith('Replaces ')]
        return all(self._eligible(child,records,refs,seen|{record_id},retired) for child in children)

    def _research_inventory(self,*,case_id=None,data_class='recorded',category=None,area=None,ids=None,meaningful_leads=False):
        records,grants,refs=self._all();allowed=[];retired=self._superseded_ids()
        hints=self._service_hints(category,area) if meaningful_leads else None
        for row in records.values():
            if ids is not None and row['id'] not in ids:continue
            if row['kind'] not in SEARCH_KINDS or (row['data_label']=='development_fixture')!=(data_class=='fixture'):continue
            if not self._readable(row['id'],self.principal_id,records,grants,refs) or not self._eligible(row['id'],records,refs,retired=retired):continue
            if case_id and (case_id not in self._case_ids(self.principal_id) or not self._shareable(row['id'],case_id,records,grants,refs)):continue
            if not self._scope_matches(row,records,category,area):continue
            if hints and not self._has_service_clue(row,records,hints):continue
            allowed.append(row['id'])
        return records,refs,allowed

    def search(self,query,*,case_id=None,data_class='recorded',category=None,area=None,limit=8,meaningful_leads=False,ids=None):
        if not 1<=limit<=100:raise ValueError('Use a bounded search limit')
        terms=list(dict.fromkeys(re.findall(r'[^\W_]{3,}',query.casefold())))[:32]
        scope_terms=set(re.findall(r'[^\W_]{3,}',(area or '').casefold()))
        terms=[t for t in terms if t not in scope_terms and t not in {'supplier','suppliers','find','need','looking','provide','provided','export','not'}]
        if not terms:return []
        with self.database.read_snapshot() as c:
            records,refs,allowed=self._research_inventory(case_id=case_id,data_class=data_class,category=category,area=area,meaningful_leads=meaningful_leads,ids=ids)
            if not allowed:return []
            # Permission/scope eligibility is applied before ranking and limiting.
            match=' OR '.join('"'+t+'"' for t in terms)
            result=c.execute('''WITH candidates AS MATERIALIZED (
                SELECT record_id,locator,passage,bm25(directory_passages) AS rank FROM directory_passages
                WHERE directory_passages MATCH ? AND record_id IN (SELECT value FROM json_each(?)))
                SELECT * FROM (SELECT *,row_number() OVER(PARTITION BY record_id ORDER BY rank,locator) AS n FROM candidates)
                WHERE n=1 ORDER BY rank,record_id LIMIT ?''',(match,json_text(allowed),limit)).fetchall()
            hits=[]
            for hit in result:
                row=records[hit['record_id']];view=self._view(row,refs.get(row['id']));view.update(passage=hit['passage'],locator=hit['locator'],bm25_rank=hit['rank'],
                    binding=json_digest(self._binding(row['id'],records,refs)))
                hits.append(view)
            return hits

    def _service_hints(self,category,area):
        from saqr.storage.supplier_index import SupplierIndex
        _,config=SupplierIndex(self.database).configuration()
        if (category,area)!=(config.category,config.area):return None
        generic={'event','events','corporate','conference','coverage','service','services','supplier','suppliers','find','hire'}
        words=set(re.findall(r'[^\W_]{4,}',(' '.join([config.purchase,*config.automatic_discovery.service_terms])).casefold()))-generic
        # Reviewed vocabulary and ordinary suffix variants, never an inferred supplier fact.
        return {word[:-1] if word.endswith('y') and len(word)>5 else word.rstrip('s') for word in words}

    @staticmethod
    def _has_service_clue(row,records,hints):
        fields=read_json(row['payload_json']);parent=read_json(records[row['supplier_id']]['payload_json']) if row['supplier_id'] else fields
        description=parent.get('Products or Services') or ''
        substantive=bool(description.strip() and description.strip().casefold() not in {'not provided in the erp export.','unknown','unconfirmed','not provided'})
        # Real descriptions remain eligible for semantic matches without requiring identical keywords.
        if substantive:return True
        keys={'Suppliers':['Supplier Name','Legal Name','Primary Category'],
            'Evidence':['Exact Passage or Observation'],
            'Capabilities':['Statement','Service or Product'],
            'Knowledge':['Title','Service or Product','Reusable Content']}
        text=' '.join(str(fields.get(k) or '') for k in keys.get(row['kind'],[]))+' '+str(parent.get('Supplier Name') or '')
        words=re.findall(r'[^\W_]+',text.casefold())
        return any((word.startswith(hint) if len(hint)>4 else word==hint) for word in words for hint in hints)

    @staticmethod
    def _scope_matches(row,records,category,area):
        fields=read_json(row['payload_json']);parent=read_json(records[row['supplier_id']]['payload_json']) if row['supplier_id'] else fields
        cat=fields.get('Category') or fields.get('Primary Category') or parent.get('Primary Category')
        labels={' '.join(v.casefold().split()) for v in re.split(r'[;\n]+',cat or '') if v.strip()}
        requested=' '.join((category or '').casefold().split())
        if requested and labels and requested not in labels:return False
        # Unknown category/area stays a possible lead; actual retrieval must find a meaningful clue.
        # An explicitly different saved service area remains excluded. Office City is not used here.
        location=fields.get('Area or Location') or parent.get('Areas Served')
        if area and location and not re.search(r'(?<!\w)'+re.escape(area.casefold())+r'(?!\w)',location.casefold()):return False
        return True

    def research_sources(self,case_id,query,*,category=None,area=None,limit=8,meaningful_leads=False,ids=None):
        with self.database.read_snapshot():
            return self._research_sources(case_id,query,category=category,area=area,limit=limit,meaningful_leads=meaningful_leads,ids=ids)

    def _research_sources(self,case_id,query,*,category=None,area=None,limit=8,meaningful_leads=False,ids=None):
        case=self.database.fetch_one('SELECT * FROM cases WHERE id=?',(case_id,))
        if not case or case_id not in self._case_ids(self.principal_id):return []
        scope={'category':case['category'] if category is None else category,'area':case['jurisdiction'] if area is None else area}
        hits=self.search(query,case_id=case_id,data_class='fixture' if case['data_label']=='development_fixture' else 'recorded',category=scope['category'],area=scope['area'],limit=limit,meaningful_leads=meaningful_leads,ids=ids)
        return self._sources(hits,case_id,scope,meaningful_leads=meaningful_leads)

    def _sources(self,hits,case_id,scope,*,meaningful_leads=False):
        records,_,_=self._all();sources=[]
        for hit in hits:
            fields=hit['fields'];parent=read_json(records[hit['supplier_id']]['payload_json']) if hit['supplier_id'] else fields if hit['kind']=='Suppliers' else {}
            observed=fields.get('Observed Date') or fields.get('Observed or Captured Date')
            expiry=fields.get('Valid Until')
            if hit.get('source_evidence_id'):
                original=self.database.fetch_one('SELECT observed_at,valid_until FROM evidence WHERE id=?',(hit['source_evidence_id'],))
                observed=original['observed_at'] or None
                if original['valid_until']:expiry=min(filter(None,[expiry,original['valid_until']]))
            text=self._search_text(hit['kind'],fields)
            sources.append({'id':hit['id'],'directory_record_id':hit['id'],'directory_binding':hit['binding'],'directory_actor_id':self.principal_id,
                'directory_case_id':case_id,'directory_kind':hit['kind'],**({'directory_meaningful_lead':True} if meaningful_leads else {}),'bm25_rank':hit.get('bm25_rank'),'directory_scope':scope,'url':'','title':fields.get('Source Title') or fields.get('Title') or parent.get('Supplier Name') or hit['reference'],
                'text':text,'type':'historical_record','extractor':'internal-directory-v1','retrieved_at':observed,'valid_until':expiry,
                'evidence_status':'unresolved','expired':False,'request_conditions_match':False,
                **({'lead_basis':'Saved identity/evidence contains a service clue, or a substantive saved service description; current capability remains unconfirmed.'} if meaningful_leads else {}),
                'supplier_name':parent.get('Supplier Name'),'supplier_website':parent.get('Website'),
                'scope_status':'possible_lead_coverage_unknown' if not (fields.get('Area or Location') or parent.get('Areas Served')) else 'saved_area_requires_review',
                'directory_supplier_id':hit['supplier_id'] or hit['id'],
                'supplier_reference':supplier_browse_values(parent,hit['reference']).get('supplier_number') if parent else None,
                'areas_served':fields.get('Area or Location') or parent.get('Areas Served'),
                'source_family':'supplier','fixture':hit['data_label']=='development_fixture',
                'content_hash':hashlib.sha256(text.encode()).hexdigest(),
                'retrieval_passage':{'text':hit['passage'],'start':int(hit['locator']),'end':int(hit['locator'])+len(hit['passage'])} if hit.get('passage') else None})
        return sources

    def research_inventory(self,*,case_id=None,fixture=False,category=None,area=None,ids=None,meaningful_leads=False):
        from saqr.model_service.embeddings import EncoderUnavailable
        with self.database.read_snapshot():
            records,refs,allowed=self._research_inventory(case_id=case_id,data_class='fixture' if fixture else 'recorded',category=category,area=area,ids=ids,meaningful_leads=meaningful_leads)
            if len(allowed)>5000:raise EncoderUnavailable('Permitted directory inventory exceeds the finite vector source allowance')
            if ids is not None:allowed = set(allowed) & set(ids)
            hits=[]
            for ident in sorted(allowed):
                view=self._view(records[ident],refs.get(ident));view['binding']=json_digest(self._binding(ident,records,refs));hits.append(view)
            sources=self._sources(hits,case_id or '',{'category':category,'area':area},meaningful_leads=meaningful_leads)
            if sum(len(s['text'].encode()) for s in sources)>67108864:
                raise EncoderUnavailable('Permitted directory text exceeds finite vector input allowance')
            return sources

    def source_current(self,source,*,category=None,area=None):
        try:
            with self.database.read_snapshot():
                records,grants,refs=self._all();ident=source['directory_record_id'];row=records.get(ident)
                case=self.database.fetch_one('SELECT category,jurisdiction,data_label FROM cases WHERE id=?',(source['directory_case_id'],))
                if not case:return False
                scope={'category':case['category'] if category is None else category,'area':case['jurisdiction'] if area is None else area}
                return bool(row and row['kind'] in SEARCH_KINDS and source.get('directory_actor_id')==self.principal_id
                    and source.get('type')=='historical_record' and source.get('directory_kind')==row['kind']
                    and bool(source.get('fixture'))==(row['data_label']=='development_fixture')
                    and source.get('directory_scope',{'category':case['category'],'area':case['jurisdiction']})==scope
                    and self._scope_matches(row,records,scope['category'],scope['area'])
                    and (not source.get('directory_meaningful_lead') or not self._service_hints(scope['category'],scope['area']) or self._has_service_clue(row,records,self._service_hints(scope['category'],scope['area'])))
                    and source.get('text')==self._search_text(row['kind'],read_json(row['payload_json']))
                    and self._readable(ident,self.principal_id,records,grants,refs) and self._eligible(ident,records,refs)
                    and source['directory_case_id'] in self._case_ids(self.principal_id)
                    and self._shareable(ident,source['directory_case_id'],records,grants,refs)
                    and json_digest(self._binding(ident,records,refs))==source['directory_binding'])
        except (KeyError,ValueError,PermissionError):return False

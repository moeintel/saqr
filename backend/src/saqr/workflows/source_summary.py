"""Complete, extractive offer/evidence digest. Never invent a commercial fact."""
from hashlib import sha256

from saqr.controls.access import AccessService
from saqr.controls.operations import ACTOR
from saqr.agents.qualification import expired
from saqr.storage.database import json_text,read_json


def source_summary(repository,case_id):
    actor=ACTOR.get()
    access=AccessService(repository.database)
    def permitted():
        case=repository.require_case(case_id)
        if actor and actor.startswith('fixture:') and (actor!='fixture:'+case_id or case['data_label']!='development_fixture'):
            raise PermissionError('Constructed fixture identity cannot read another or recorded case')
        if actor and not actor.startswith('fixture:') and not access.permits(access.get_principal(actor),'case:view',case_id)[0]:
            raise PermissionError('Current case access is required to read this summary')
    permitted()
    with repository.database.read_snapshot(fresh=True):
        case=repository.require_case(case_id)
        evidence=repository.evidence(case_id)
        quotes=repository.quotations(case_id)
        messages=repository.database.fetch_all("SELECT id,supplier_id,subject,body,status,created_at FROM messages WHERE case_id=? AND direction='inbound' ORDER BY created_at,id",(case_id,))
        questions=repository.database.fetch_all("SELECT id,question,supplier_id FROM unresolved_questions WHERE case_id=? AND status='open' ORDER BY id",(case_id,))
        retired={r['supersedes_id'] for r in evidence if r.get('supersedes_id')} | {r['id'] for r in evidence if r['evidence_status']=='superseded'}
        current=[r for r in evidence if r['id'] not in retired]
        sources={r['id']:r for r in current}
        retained={r['id']:r for r in evidence}
        latest={}
        for q in quotes:
            if q['supplier_id'] not in latest or q['revision']>latest[q['supplier_id']]['revision']:latest[q['supplier_id']]=q
        offers=[]
        for q in latest.values():
            source=sources.get(q['source_evidence_id'])
            original=retained.get(q['source_evidence_id'])
            issues=[]
            if not source:issues.append('Current source evidence is missing or superseded')
            elif source['evidence_status'] not in {'supported','supplier_stated'}:issues.append('Source claim needs review: '+source['evidence_status'])
            if not q.get('commercial'):
                issues.append('Field-level source references are not recorded for this manual/legacy offer; review the original quotation')
            elif source:
                from saqr.contracts.commercial import CommercialOffer
                from saqr.language.extraction.commercial import validate_sources
                document=repository.database.fetch_one('SELECT pages_json FROM documents WHERE case_id=? AND id=?',(case_id,source['document_id'])) if source['document_id'] else None
                pages=read_json(document['pages_json'],[]) if document else [{'page':1,'text':source['passage']}]
                try:validate_sources(CommercialOffer.model_validate(q['commercial']),pages)
                except (ValueError,TypeError,KeyError):issues.append('Recorded offer excerpts no longer match complete current source pages; review before use')
            if expired(q['valid_until']) or source and expired(source['valid_until']):issues.append('Validity expired or cannot be checked')
            fields={k:q[k] for k in ('currency','unit_price','quantity','delivery_charge','lead_time_days','minimum_order_quantity','valid_until','terms','commercial') if k in q}
            unknown=[k for k,v in fields.items() if v is None or v=='UNKNOWN']
            offers.append({'id':q['id'],'supplier_id':q['supplier_id'],'supplier_name':q['supplier_name'],'revision':q['revision'],
                'source_evidence_id':original['id'] if original else None,'source_current':bool(source),
                'source_revision':original['version'] if original else None,'fields':fields,'unknown_fields':unknown,'issues':issues,
                'label':'Recorded interpretation; check the exact source. Supplier-stated is not independently verified.'})
        excerpts=[{k:r.get(k) for k in ('id','supplier_id','document_id','source_label','source_uri','passage','page','scope','observed_at','valid_until','version','evidence_status','claim_key','value')}
                  | {'expired':expired(r.get('valid_until'))} for r in current]
        body={'case_id':case_id,'requirement_version':case['active_requirement_version'],'case_stopped':case['status']=='stopped',
              'offers':offers,'sources':excerpts,'incoming_messages':messages,'open_questions':questions,'superseded_source_ids':sorted(retired)}
        digest=sha256(json_text(body).encode()).hexdigest()
        if len(json_text(body).encode())>512*1024:
            result={'case_id':case_id,'status':'too_large','digest':digest,'source_count':len(excerpts),'offer_count':len(offers),
                    'notice':'The complete summary exceeds its display limit. Review original evidence and offers; no partial summary is presented.'}
        else:
            result={**body,'status':'complete','digest':digest,
                    'notice':'Rebuilt from current permitted records. Exact source excerpts and recorded interpretations stay separate. Missing values remain unknown; no qualification, readiness or buyer decision is granted.'}
    permitted()
    return result

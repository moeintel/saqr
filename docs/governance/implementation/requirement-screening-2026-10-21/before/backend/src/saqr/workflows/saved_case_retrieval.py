"""Native case evidence retrieval. Access and reuse gates precede MATCH or vectors."""
import re
from saqr.storage.database import json_text
from saqr.storage.repository import CaseRepository
from saqr.workflows.research_methods import prepare_records
from saqr.model_service.embeddings import EncoderUnavailable
from saqr.workflows.research_retrieval import passages


def inventory(database, actor, case_id, *, category=None, area=None, ids=None, this_case_only=False):
    from saqr.storage.directory import InternalDirectory
    if not actor or case_id not in InternalDirectory(database,actor)._case_ids(actor):
        raise PermissionError('Current case access is required for saved evidence')
    repo=CaseRepository(database,allowed_case_ids=InternalDirectory(database,actor)._case_ids(actor))
    sources,_=prepare_records(repo,case_id,principal_id=actor,scope={'category':category,'area':area},
        include_directory=False,full_inventory=True,this_case_only=this_case_only)
    sources=[s for s in sources if not s.get('expired')]
    if len(sources)>5000 or sum(len(s['text'].encode()) for s in sources)>67108864:
        raise EncoderUnavailable('Permitted saved evidence exceeds the finite inventory allowance')
    return [s for s in sources if ids is None or s['id'] in ids]


def lexical(database, sources, query, *, limit=20):
    terms=list(dict.fromkeys(re.findall(r'[^\W_]{3,}',query.casefold())))[:32]
    if not sources or not terms:return []
    by_id={s['id']:s for s in sources}
    rows=database.fetch_all('''SELECT evidence_id,bm25(case_evidence_fts) AS rank
        FROM case_evidence_fts WHERE case_evidence_fts MATCH ?
        AND evidence_id IN (SELECT value FROM json_each(?)) ORDER BY rank,evidence_id LIMIT ?''',
        (' OR '.join('"'+t+'"' for t in terms),json_text(list(by_id)),limit))
    result=[]
    for row in rows:
        source=by_id[row['evidence_id']]
        a,piece=min(passages(source['text']),key=lambda p:(-len(set(terms)&set(re.findall(r'[^\W_]{3,}',p[1].casefold()))),p[0]))
        result.append({**source,'bm25_rank':row['rank'],'retrieval_passage':{'start':a,'end':a+len(piece),'text':piece}})
    return result


def current(database,actor,case_id,source,**scope):
    rows=inventory(database,actor,case_id,ids=[source.get('case_evidence_id')],**scope)
    return any(s['id']==source.get('case_evidence_id') and s['case_evidence_binding']==source.get('case_evidence_binding')
               and s['text']==source.get('text') for s in rows)

"""Measure the actual distinct-document index query on synthetic retained records."""
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import platform
import statistics
import time
from saqr.storage.database import Database, json_text
from saqr.storage.supplier_index import SupplierIndex


def measure(count=10000, queries=100):
    with TemporaryDirectory(prefix='saqr-query-scale-') as directory:
        database=Database(Path(directory)/'fixture.db');database.migrate()
        index=SupplierIndex(database)
        index.save_profile({'id':'scale','kind':'trusted_hub','label':'Synthetic scale corpus','permission':'permitted',
            'permission_basis':'Author-created offline scale fixture; no real supplier permission asserted','fixture':True,
            'seed_urls':['https://example.com/']},actor='evaluation')
        now=datetime.now(UTC).isoformat()
        with database.transaction() as connection:
            for number in range(count):
                ident=f'document-{number}'
                text=('Event photography Dubai supplier services and conditions.' if number%10==0 else 'Unrelated laboratory microscope calibration equipment.')
                doc={'url':f'https://example.com/{number}','title':'Synthetic record','text':text,'captured_at':now,'checked_at':now,
                    'archived':False,'family':'supplier','extractor':'scale-fixture','supplier_name':'','supplier_website':''}
                connection.execute('INSERT INTO index_documents VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                    (ident,'scale',1,None,doc['url'],ident,json_text(doc),0,1,1,now))
                connection.execute('INSERT INTO index_passages VALUES (?,?,?,?)',(ident,None,'0',text))
        durations=[]
        for _ in range(queries):
            started=time.perf_counter()
            hits=index.search('event photography Dubai',category='Marketing & Media',area='Dubai',fixture=True,limit=8)
            durations.append((time.perf_counter()-started)*1000)
            assert len(hits)==8 and len({hit['id'] for hit in hits})==8
        return {'date':'2026-10-18','data_class':'synthetic offline scale fixture','query_path':'SupplierIndex.search (actual production query)',
            'documents':count,'passages':count,'queries':queries,'distinct_results':8,
            'mean_ms':statistics.mean(durations),'p95_ms':sorted(durations)[int(.95*(queries-1))],
            'hardware':platform.platform(),'sqlite_version':database.fetch_one('SELECT sqlite_version() AS version')['version'],
            'limitation':'Local query latency only; not supplier quality, total sourcing latency or live operating capacity.'}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
    report=measure();Path(args.output).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

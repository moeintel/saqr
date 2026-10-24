"""Explicit finite local cache work. No CaseFlow, mailbox, model service or network."""
import hashlib
from datetime import UTC, datetime, timedelta
from time import monotonic, process_time
from saqr.contracts.retrieval import EmbeddingBuild
from saqr.model_service.embeddings import EncoderUnavailable, LocalEncoder, vector_bytes
from saqr.storage.database import json_text, read_json, utc_now
from saqr.storage.directory import InternalDirectory
from saqr.storage.repository import new_id
from saqr.storage.vector_index import VectorIndex, TABLES, configuration, digest, generation, source_id, source_binding

TERMINAL = {'completed', 'partial', 'stopped', 'failed', 'expired', 'needs_review'}


class EmbeddingBuilds:
    def __init__(self, database, *, encoder=None):
        self.database = database
        self.encoder = encoder

    def _access(self, actor, payload, *, dispatch=True):
        if payload.parent_authorization and dispatch:
            from saqr.workflows.research_authorization import guard
            guard(self.database,payload.case_id,payload.parent_authorization,payload.expected_config_id,payload.pool)
        directory = InternalDirectory(self.database, actor)
        permissions = directory._permissions(actor)
        required = {'retrieval:operate', 'index:read' if payload.pool == 'public_index' else 'case:view' if payload.pool == 'saved_case' else 'directory:read'}
        if not required <= permissions:
            raise PermissionError('Local cache builds need an active Operator and underlying source read rights')
        if payload.pool=='saved_case' and not payload.case_id:raise ValueError('Saved-case builds require a destination case')
        if payload.case_id:
            if payload.case_id not in directory._case_ids(actor, operate=True):
                raise PermissionError('The saved build needs current case operator access')
            case = self.database.fetch_one('SELECT data_label,status FROM cases WHERE id=?', (payload.case_id,))
            if not case or case['status'] == 'stopped' or (case['data_label'] == 'development_fixture') != payload.fixture:
                raise ValueError('Build case state or data class changed')

    def _inventory(self, actor, payload, *, ids=None):
        self._access(actor, payload)
        from saqr.storage.supplier_index import SupplierIndex
        _,scope=SupplierIndex(self.database).configuration()
        if (payload.category,payload.area,payload.language)!=(scope.category,scope.area,scope.language):
            raise ValueError('Build scope must match the reviewed English index pilot')
        if payload.pool == 'saved_case':
            from saqr.workflows.saved_case_retrieval import inventory
            return inventory(self.database,actor,payload.case_id,category=payload.category,area=payload.area,ids=ids,this_case_only=payload.this_case_only)
        if payload.pool == 'internal_directory':
            return InternalDirectory(self.database, actor).research_inventory(case_id=payload.case_id,
                fixture=payload.fixture, category=payload.category, area=payload.area, ids=ids,meaningful_leads=payload.meaningful_leads)
        from saqr.integrations.search.owned_index import SupplierIndexAdapter
        adapter = SupplierIndexAdapter(self.database, fixture=payload.fixture)
        _, control = adapter.index.configuration()
        if (control.category, control.area, control.language) != (payload.category, payload.area, payload.language):
            raise ValueError('Build scope must match the reviewed index scope')
        return adapter.inventory(ids=ids)

    def _native_binding(self):
        return {r['pool']: r['revision'] for r in self.database.fetch_all('SELECT * FROM research_corpus_revisions')}

    def start(self, payload, *, actor):
        from saqr.controls.operations import RuntimeControl
        RuntimeControl(self.database).require_accepting()
        payload = EmbeddingBuild.model_validate(payload)
        with self.database.read_snapshot():
            self._access(actor, payload)
            config_id, control = configuration(self.database)
            if config_id != payload.expected_config_id or not control.manifest:
                raise ValueError('Review the active configuration and local encoder manifest before a build')
            if control.manifest.fixture and not payload.fixture:
                raise ValueError('A fixture encoder cannot build recorded-data vectors')
            existing = self.database.fetch_one('SELECT * FROM embedding_builds WHERE actor_id=? AND request_key=?', (actor, payload.request_key))
            if existing:
                if read_json(existing['input_json']) != payload.model_dump() or existing['config_id'] != config_id:
                    raise ValueError('The build key belongs to different reviewed work')
                return self.get(existing['id'], actor=actor)
            sources = self._inventory(actor, payload)
            native = self._native_binding()
            state = {'selection': [{'id': source_id(s), 'binding': source_binding(s)} for s in sources[:payload.max_sources]],
                     'native_binding': native, 'eligible_sources': len(sources), 'source_cursor': 0, 'window_cursor': 0,
                     'published_sources': 0, 'reused_sources': 0, 'cutoff': len(sources) > payload.max_sources}
        with self.database.transaction() as connection:
            RuntimeControl(self.database).require_accepting(connection)
            self._access(actor, payload)
            if configuration(self.database, connection)[0] != config_id or self._native_binding() != native:
                raise ValueError('Configuration or source access changed during build review')
            # API and recovery may request the same frozen child concurrently.
            replay=connection.execute('SELECT id,input_json,config_id FROM embedding_builds WHERE actor_id=? AND request_key=?',(actor,payload.request_key)).fetchone()
            if replay:
                if read_json(replay['input_json'])!=payload.model_dump() or replay['config_id']!=config_id:raise ValueError('The build key belongs to different reviewed work')
                return self.get(replay['id'],actor=actor)
            VectorIndex(self.database).register(connection, control.manifest)
            VectorIndex(self.database).reserve_storage(connection, control, 0)
            RuntimeControl(self.database).require_pending(actor,connection)
            ident = new_id('embedding_build'); now = utc_now()
            deadline = (datetime.now(UTC) + timedelta(seconds=payload.seconds)).isoformat()
            connection.execute('''INSERT INTO embedding_builds(id,actor_id,request_key,config_id,manifest_id,status,input_json,state_json,usage_json,deadline,created_at,updated_at)
                VALUES (?,?,?,?,?,'queued',?,?,?,?,?,?)''', (ident, actor, payload.request_key, config_id, control.manifest.id,
                json_text(payload.model_dump()), json_text(state), json_text({'encoded_windows': 0, 'reused_windows': 0, 'tokens': 0, 'cpu_seconds': 0.0, 'wall_seconds': 0.0, 'vector_bytes': 0, 'uncertain_windows': 0}), deadline, now, now))
        return self.get(ident, actor=actor)

    def get(self, ident, *, actor, offset=0, limit=50):
        if not 0<=offset<=100000 or not 1<=limit<=100:raise ValueError('Use a bounded receipt page')
        row = self.database.fetch_one('SELECT * FROM embedding_builds WHERE id=? AND actor_id=?', (ident, actor))
        if not row:
            raise PermissionError('This local cache job is not available to this operator')
        self._access(actor, EmbeddingBuild.model_validate(read_json(row['input_json'])),dispatch=False)
        state=read_json(row['state_json'])
        if state['native_binding']!=self._native_binding():
            state={k:v for k,v in state.items() if k not in {'selection','native_binding'}}
            state['selection_withheld']='Native source/access revisions changed; earlier private selections are withheld'
        return {**{k: row[k] for k in ('id','actor_id','config_id','manifest_id','status','deadline','reason','created_at','updated_at')},
                'input': read_json(row['input_json']), 'state': state, 'usage': read_json(row['usage_json']),
                'batches':self.database.fetch_all('SELECT id,requested_windows,encoded_windows,tokens,cpu_seconds,wall_seconds,status,created_at FROM embedding_batches WHERE build_id=? ORDER BY created_at,id LIMIT ? OFFSET ?',(ident,limit,offset)),
                'batch_receipt_total':self.database.fetch_one('SELECT count(*) n FROM embedding_batches WHERE build_id=?',(ident,))['n'],
                'batch_receipt_offset':offset}

    def control(self, ident, action, *, actor):
        with self.database.transaction() as connection:
            job = self.get(ident, actor=actor)
            if job['status'] in TERMINAL:
                raise ValueError('A terminal build needs a new explicitly reviewed job; allowances never reset')
            if action=='resume':self._access(actor,EmbeddingBuild.model_validate(job['input']))
            lease=connection.execute('SELECT lease_until FROM embedding_builds WHERE id=?',(ident,)).fetchone()[0]
            if lease and lease>utc_now():raise ValueError('Wait for the current finite batch before controlling this build')
            status = {'pause': 'paused', 'resume': 'queued', 'stop': 'stopped'}[action]
            if datetime.now(UTC) >= datetime.fromisoformat(job['deadline']):status = 'expired'
            connection.execute('UPDATE embedding_builds SET status=?,reason=?,updated_at=? WHERE id=? AND actor_id=?',
                               (status, 'Original deadline and known usage retained', utc_now(), ident, actor))
        return self.get(ident, actor=actor)

    def next_job(self):
        row = self.database.fetch_one("SELECT id FROM embedding_builds WHERE status IN ('queued','running') AND (lease_until IS NULL OR lease_until<=?) ORDER BY created_at,id LIMIT 1", (utc_now(),))
        return row['id'] if row else None

    def step(self, ident):
        from saqr.controls.operations import RuntimeControl,AdmissionDenied
        row=self.database.fetch_one('SELECT status FROM embedding_builds WHERE id=?',(ident,))
        if not row:raise KeyError('Local cache job not found')
        if row['status'] not in {'queued','running'}:
            saved=self.database.fetch_one('SELECT status,reason FROM embedding_builds WHERE id=?',(ident,))
            return {'id':ident,**saved}
        try:
            with RuntimeControl(self.database).worker_batch('embedding_builds',ident):
                return self._step(ident)
        except AdmissionDenied as exc:
            saved=self.database.fetch_one('SELECT status,reason FROM embedding_builds WHERE id=?',(ident,))
            return {'id':ident,**saved,'busy':True,'admission_reason':str(exc)}
        except PermissionError:
            self.database.execute("UPDATE embedding_builds SET status='needs_review',reason='Saved worker account or source permission needs review' WHERE id=? AND lease_token IS NULL",(ident,))
            return {'id':ident,**self.database.fetch_one('SELECT status,reason FROM embedding_builds WHERE id=?',(ident,))}

    def _step(self, ident):
        from saqr.controls.operations import RuntimeControl
        if RuntimeControl(self.database).control()['state']!='accepting':return {'id':ident,'status':'draining'}
        row = self.database.fetch_one('SELECT * FROM embedding_builds WHERE id=?', (ident,))
        if not row:
            raise KeyError('Local cache job not found')
        if row['status'] not in {'queued', 'running'}:
            return {'id': ident, 'status': row['status'], 'reason': row['reason']}
        payload = EmbeddingBuild.model_validate(read_json(row['input_json'])); actor = row['actor_id']
        token = new_id('embedding_lease'); state = read_json(row['state_json']); usage = read_json(row['usage_json'])
        acquired = False; begin = monotonic(); cpu = process_time(); vectors = []; windows = []; source = None
        try:
            with self.database.transaction() as connection:
                RuntimeControl(self.database).require_accepting(connection)
                current = connection.execute('SELECT * FROM embedding_builds WHERE id=?', (ident,)).fetchone()
                if current['status'] not in {'queued','running'} or current['lease_until'] and current['lease_until'] > utc_now():
                    return {'id': ident, 'status': current['status'], 'reason': 'Another worker owns this batch'}
                state = read_json(current['state_json']); usage = read_json(current['usage_json'])
                if usage.get('uncertain_windows'):
                    raise ValueError('An interrupted encoder reservation has uncertain usage; review a new job')
                self._access(actor, payload)
                config_id, control = configuration(self.database, connection)
                if config_id != row['config_id'] or not control.manifest or control.manifest.id != row['manifest_id'] or self._native_binding() != state['native_binding']:
                    raise ValueError('Source, access or configuration changed; review a new build')
                if datetime.now(UTC) >= datetime.fromisoformat(row['deadline']):
                    raise TimeoutError('Original build deadline exhausted')
                until = (datetime.now(UTC)+timedelta(seconds=60)).isoformat()
                connection.execute("UPDATE embedding_builds SET status='running',lease_token=?,lease_until=? WHERE id=?", (token, until, ident))
                acquired = True
            with self.database.read_snapshot():
                selected_ids=[state['selection'][state['source_cursor']]['id']] if state['source_cursor']<len(state['selection']) else []
                sources = {source_id(s): s for s in self._inventory(actor, payload, ids=selected_ids)}
                if self._native_binding() != state['native_binding']:
                    raise ValueError('Source access changed during build')
                if state['source_cursor'] < len(state['selection']):
                    selected = state['selection'][state['source_cursor']]; source = sources.get(selected['id'])
                    if not source or source_binding(source) != selected['binding']:
                        raise ValueError('Selected native source is no longer current and permitted')
            if source:
                if self.encoder is None:self.encoder=LocalEncoder(control.manifest)
                encoder = self.encoder
                if encoder.manifest.digest != control.manifest.digest or encoder.manifest.fixture and not payload.fixture:
                    raise EncoderUnavailable('Encoder does not match the reviewed build/data class')
                windows = encoder.windows(source['text'], limit=payload.max_windows)
                if not windows:
                    raise EncoderUnavailable('Source has no encodable text; job remains partial')
                table, key = TABLES[payload.pool]; gen = generation(control.manifest, source)
                cached = self.database.fetch_all(f'SELECT * FROM {table} WHERE manifest_id=? AND {key}=? AND generation=? ORDER BY char_start', (control.manifest.id, source_id(source), gen))
                source_hash=digest(source['text'])
                expected={w['hash']:w for w in windows};valid={}
                import struct
                for saved in cached:
                    w=expected.get(saved['window_key'])
                    if not w or saved['source_hash']!=source_hash or saved['chunk_count']!=len(windows):continue
                    if (saved['char_start'],saved['char_end'],saved['token_count'])!=(w['start'],w['end'],w['tokens']):continue
                    if saved.get('vector_digest')!=hashlib.sha256(saved['vector']).hexdigest():continue
                    try:vector_bytes(struct.unpack('<384f',saved['vector']))
                    except (EncoderUnavailable,struct.error):continue
                    valid[w['hash']]=saved
                end = min(len(windows), state['window_cursor'] + payload.batch_size)
                remaining=payload.max_windows-usage['encoded_windows']-usage['reused_windows']
                if remaining<=0:raise EncoderUnavailable('Original finite processed-window allowance exhausted')
                end=min(end,state['window_cursor']+remaining)
                batch = windows[state['window_cursor']:end]
                missing = []
                for w in batch:
                    saved = valid.get(w['hash'])
                    if saved:
                        usage['reused_windows'] += 1
                    else: missing.append(w)
                if usage['encoded_windows'] + usage['reused_windows'] + len(missing) > payload.max_windows:
                    raise EncoderUnavailable('Original finite window allowance exhausted')
                if missing:
                    # A process death leaves a conservative, inspectable reservation; no silent retry/reset.
                    usage['uncertain_windows'] = len(missing)
                    with self.database.transaction() as connection:
                        RuntimeControl(self.database).require_accepting(connection)
                        self._access(actor,payload)
                        admitted=connection.execute('SELECT status,lease_token,lease_until,deadline FROM embedding_builds WHERE id=?',(ident,)).fetchone()
                        if (admitted['status']!='running' or admitted['lease_token']!=token
                            or configuration(self.database,connection)[0]!=row['config_id'] or self._native_binding()!=state['native_binding']):
                            usage['uncertain_windows']=0
                            raise ValueError('Source, access or build lease changed before encoder dispatch')
                        if datetime.now(UTC)>=datetime.fromisoformat(admitted['deadline']) or admitted['lease_until']<utc_now():
                            usage['uncertain_windows']=0
                            raise TimeoutError('Original local build deadline exhausted before encoder dispatch')
                        changed = connection.execute('UPDATE embedding_builds SET usage_json=? WHERE id=? AND lease_token=?', (json_text(usage), ident, token)).rowcount
                        if changed != 1:raise ValueError('Build lease changed before encoding')
                        connection.execute("INSERT INTO embedding_batches(id,build_id,lease_token,requested_windows,tokens,status,created_at) VALUES (?,?,?,?,?,'reserved',?)",
                            (new_id('embedding_batch'),ident,token,len(missing),sum(w['tokens'] for w in missing),utc_now()))
                vectors = encoder.embed(missing) if missing else []
                if len(vectors)!=len(missing):raise EncoderUnavailable('Incomplete local encoder response; reservation remains uncertain')
                if missing:
                    # Receipt survives a late response, revoked permission or lost publication lease.
                    self.database.execute("UPDATE embedding_batches SET encoded_windows=?,cpu_seconds=?,wall_seconds=?,status='known' WHERE build_id=? AND lease_token=?",
                        (len(vectors),process_time()-cpu,monotonic()-begin,ident,token))
                usage['encoded_windows'] += len(vectors); usage['tokens'] += sum(w['tokens'] for w in missing)
                usage['vector_bytes'] += len(vectors)*1536
                usage['uncertain_windows'] = 0
            usage['cpu_seconds'] += round(process_time()-cpu, 6)
            usage['wall_seconds'] += round(monotonic()-begin, 6)
            with self.database.transaction() as connection:
                RuntimeControl(self.database).guard_worker_batch()
                current = connection.execute('SELECT * FROM embedding_builds WHERE id=?', (ident,)).fetchone()
                if current['lease_token'] != token or current['status'] != 'running':
                    # A late worker records its known work but cannot publish over a newer owner.
                    connection.execute("UPDATE embedding_builds SET status='needs_review',reason='Late worker; publication fenced',updated_at=? WHERE id=?", (utc_now(), ident))
                    raise ValueError('Local build lease changed')
                self._access(actor, payload)
                if configuration(self.database, connection)[0] != row['config_id'] or self._native_binding() != state['native_binding']:
                    raise ValueError('Source, access or configuration changed before publication')
                if datetime.now(UTC) >= datetime.fromisoformat(current['deadline']) or current['lease_until'] < utc_now():
                    raise TimeoutError('Late local encoding; original deadline retained, publication fenced')
                if source:
                    # Date-based eligibility can change without a write/revision.
                    fresh = {source_id(s): s for s in self._inventory(actor, payload, ids=[source_id(source)])}.get(source_id(source))
                    if not fresh or source_binding(fresh) != source_binding(source):
                        raise ValueError('Native source eligibility changed before publication')
                    # Only derived rows for this currently permitted native source are disposable.
                    connection.execute(f'DELETE FROM {table} WHERE manifest_id=? AND {key}=? AND generation<>?',(control.manifest.id,source_id(source),gen))
                    extras=set(r['window_key'] for r in cached)-set(expected)
                    for extra in extras:
                        connection.execute(f'DELETE FROM {table} WHERE manifest_id=? AND {key}=? AND generation=? AND window_key=?',(control.manifest.id,source_id(source),gen,extra))
                    for w in missing:
                        connection.execute(f'DELETE FROM {table} WHERE manifest_id=? AND {key}=? AND generation=? AND window_key=?',(control.manifest.id,source_id(source),gen,w['hash']))
                    VectorIndex(self.database).reserve_storage(connection, control, len(vectors)*1536)
                    for w, vector in zip(missing, vectors, strict=True):
                        connection.execute(f'''INSERT OR REPLACE INTO {table}
                            (manifest_id,{key},generation,source_hash,window_key,char_start,char_end,token_count,chunk_count,vector,build_id,published,vector_digest)
                            VALUES (?,?,?,?,?,?,?,?,?,?,?,0,?)''', (control.manifest.id, source_id(source), gen, digest(source['text']),
                            w['hash'], w['start'], w['end'], w['tokens'], len(windows), vector_bytes(vector), ident, hashlib.sha256(vector_bytes(vector)).hexdigest()))
                    state['window_cursor'] = end
                    if end == len(windows):
                        count = connection.execute(f'SELECT count(*) FROM {table} WHERE manifest_id=? AND {key}=? AND generation=?', (control.manifest.id, source_id(source), gen)).fetchone()[0]
                        if count != len(windows):
                            raise EncoderUnavailable('Incomplete source windows cannot be published')
                        connection.execute(f'DELETE FROM {table} WHERE manifest_id=? AND {key}=? AND generation<>?', (control.manifest.id, source_id(source), gen))
                        VectorIndex(self.database).publish(connection,payload.pool,source,control.manifest,windows)
                        state['published_sources'] += 1; state['source_cursor'] += 1; state['window_cursor'] = 0
                done = state['source_cursor'] == len(state['selection'])
                status = ('partial' if state['cutoff'] else 'completed') if done else 'queued'
                reason = 'Every admitted source inspected; scope cutoff remains explicit' if done else 'Finite batch saved; original deadline retained'
                connection.execute('UPDATE embedding_builds SET status=?,state_json=?,usage_json=?,reason=?,lease_token=NULL,lease_until=NULL,updated_at=? WHERE id=? AND lease_token=?',
                    (status, json_text(state), json_text(usage), reason, utc_now(), ident, token))
        except (ValueError, PermissionError, TimeoutError, OSError) as exc:
            status = 'expired' if isinstance(exc, TimeoutError) else 'partial' if isinstance(exc, EncoderUnavailable) else 'needs_review'
            if acquired:
                self.database.execute('UPDATE embedding_builds SET status=?,usage_json=?,reason=?,lease_token=NULL,lease_until=NULL,updated_at=? WHERE id=? AND lease_token=?',
                    (status, json_text(usage), str(exc), utc_now(), ident, token))
            else:
                self.database.execute('UPDATE embedding_builds SET status=?,reason=?,updated_at=? WHERE id=? AND (lease_until IS NULL OR lease_until<=?)', (status, str(exc), utc_now(), ident, utc_now()))
        return {'id': ident, 'status': self.database.fetch_one('SELECT status FROM embedding_builds WHERE id=?', (ident,))['status']}


def snapshot(database, actor):
    _, control = configuration(database)
    allowed = 'retrieval:operate' in InternalDirectory(database, actor)._permissions(actor)
    jobs = []
    if allowed:
        for row in database.fetch_all('SELECT id FROM embedding_builds WHERE actor_id=? ORDER BY created_at DESC LIMIT 12', (actor,)):
            try:
                job = EmbeddingBuilds(database).get(row['id'], actor=actor)
                # Settings summary exposes counts, not native private IDs/text.
                job['state'] = {k:v for k,v in job['state'].items() if k not in {'selection','native_binding'}}
                job.pop('batches',None)
                jobs.append(job)
            except (ValueError, PermissionError): pass
    return {'mode': control.mode, 'manifest_id': control.manifest.id if control.manifest else None,
            'recorded_data_active':bool(control.recorded_data_approval),
            'offline_only': True, 'reranking': {'mode':control.reranking.mode,'manifest_id':control.reranking.manifest.id if control.reranking.manifest else None,'recorded_data_active':bool(control.reranking.recorded_data_approval),'promoted':False}, 'can_build': allowed, 'jobs': jobs,
            'notice': 'Hybrid is activated for recorded data by explicit user approval. Independent quality improvement remains unproven; a missing or incomplete cache falls back to BM25.' if control.recorded_data_approval else 'BM25 remains the default. Hybrid is an offline experiment; a missing or incomplete cache falls back to BM25.'}

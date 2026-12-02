"""Native product identities and documentary price history.

This ledger never supplies an offer, a payment authorization, TCO or savings.
Its strict comparisons help a buyer find historical sources to reconsider.
"""
from datetime import date, timedelta
from pathlib import Path
from time import monotonic
import re

from saqr.contracts.pricing import ProductInput, PriceInput, ReuseInput
from saqr.contracts.money import identity, source_amount
from saqr.controls.access import AccessService
from saqr.domain.validity import clock, expired, VALIDITY_CLAUSE, clause_expiry
from saqr.contracts.commercial import material_source_conditions
from saqr.language.extraction.commercial import stated_currencies
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import new_id
from saqr.storage.working_brief import BriefConflict

MAX_RECORDS = 1000
MAX_SOURCE_BYTES = 64 * 1024 * 1024
LOOKUP_SECONDS = 5
NOTICE = ('Buyer-reviewed documentary history. Matching recorded conditions does not '
          'authorize financial use, establish a current offer, payment or savings. '
          'Recheck the complete source for this purchase.')


class PricingLimit(RuntimeError):
    """An incomplete lookup is a failed bound, never a zero-result answer."""


class PricingHistory:
    def __init__(self, repository, actor):
        self.repo, self.db, self.actor = repository, repository.database, actor
        self.deadline = monotonic() + LOOKUP_SECONDS
        self.source_bytes = 0
        # Request-local only. Native rights, metadata and original-file stamps
        # precede every reuse, followed by a fresh publication guard.
        self.sources, self.destinations = {}, set()
        self.product_versions, self.observation_ids, self.review_expiries = {}, set(), []
        self.source_expiries = set()
        self.feed_sources_cache = {}
        self.feed_contexts = {}

    def _budget(self):
        if monotonic() > self.deadline:
            raise PricingLimit('The five-second pricing read window ended; no result was published')

    def _authorize(self, case_id, *, write=False):
        # A scoped repository alone is never current operational permission.
        self.repo.require_case(case_id)
        access = AccessService(self.db)
        principal = access.get_principal(self.actor)
        if not access.permits(principal, 'case:control' if write else 'case:view', case_id)[0]:
            raise PermissionError('Current buyer/case permission is required for pricing history')
        return principal

    def _destination_cases(self, target):
        """All current destination viewers must also have native source-case access."""
        self._authorize(target)
        return AccessService(self.db).reusable_case_ids(self.actor, target)

    def _shareable(self, source, target):
        if source not in self._destination_cases(target):
            raise PermissionError('Source access is required for every destination viewer')
        a, b = self.repo.require_case(source), self.repo.require_case(target)
        if ((a['data_label'] == 'development_fixture') != (b['data_label'] == 'development_fixture')
                or a['category'] != b['category'] or a['jurisdiction'] != b['jurisdiction']):
            raise ValueError('Historical source data class, category and jurisdiction must match')

    def _source(self, case_id, evidence_id, *, target=None):
        self._budget()
        self._authorize(case_id)
        if target is not None:
            self._shareable(case_id, target)
        evidence = self.db.fetch_one('SELECT * FROM evidence WHERE id=? AND case_id=?', (evidence_id, case_id))
        if (not evidence or not evidence['supplier_id'] or not evidence['document_id']
                or evidence['evidence_status'] not in {'supported', 'supplier_stated'}
                or expired(evidence['valid_until'])
                or target is not None and target != case_id and evidence['confidentiality'] != 'reusable'):
            raise ValueError('Use current, supported native supplier-document evidence with reuse permission')
        document = self.db.fetch_one('SELECT * FROM documents WHERE id=? AND case_id=?', (evidence['document_id'], case_id))
        if not document:
            raise ValueError('Retain the complete original supplier document')
        if (document['extraction_status'] != 'extracted' or not isinstance(document['extracted_text'], str)
                or not isinstance(document['pages_json'], str)):
            raise ValueError('Retain a complete readable original and all extracted pages')
        try:
            path = Path(document['storage_path'])
            if path.is_symlink():
                raise ValueError('An original source cannot be a symbolic link')
            stat = path.stat()
            stamp = (stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)
        except OSError as exc:
            raise ValueError('The retained original source is unavailable') from exc
        case = self.repo.require_case(case_id)
        from saqr.storage.market_feeds import feed_document_context
        feed_context = feed_document_context(self.repo, evidence['document_id'], cache=self.feed_sources_cache)
        self.feed_contexts[evidence['document_id']] = feed_context
        feed_seal = feed_context['seal'] if feed_context else None
        native_values = {'document': document, 'evidence': evidence,
            'scope': [case['category'], case['jurisdiction'], case['data_label'], case['active_requirement_version']],
            'supplier_name': self.repo.require_supplier(case_id, evidence['supplier_id'])['name']}
        if feed_seal is not None:
            native_values['market_feed'] = feed_seal
        native_seal = json_digest(native_values)
        key = (case_id, evidence_id)
        previous = self.sources.get(key)
        self.destinations.add((case_id, evidence_id, target or case_id))
        if previous and previous['native_seal'] == native_seal and previous['file_stamp'] == stamp:
            return previous
        self.source_bytes += stat.st_size + len(document['extracted_text'].encode()) + len(document['pages_json'].encode())
        if self.source_bytes > MAX_SOURCE_BYTES:
            raise PricingLimit('Complete pricing sources exceed the 64 MiB request allowance; narrow the lookup')
        # Reuse the commercial verifier: original hash-bound bytes, all pages,
        # both retained representations, source identity and fresh native rights.
        origin = self.repo.financial_source_contexts(case_id, document_id=evidence['document_id']).get(evidence['document_id'])
        if not origin or origin['supplier_id'] != evidence['supplier_id']:
            raise ValueError('The complete original document is unavailable or changed')
        passage = evidence['passage']
        if not passage or (origin['text'].count(passage) != 1 and origin['text'].split() != passage.split()):
            raise ValueError('Evidence must quote the retained source exactly')
        digest = json_digest({'origin': origin, 'evidence': evidence, 'native_seal': native_seal})
        try:
            after = path.stat()
        except OSError as exc:
            raise ValueError('The retained source disappeared during inspection') from exc
        if stamp != (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise BriefConflict('The original source changed during inspection')
        self._budget()
        result = {'digest': digest, 'evidence': evidence, 'origin': origin,
                  'native_seal': native_seal, 'file_stamp': stamp}
        self.sources[key] = result
        return result

    def _guard(self):
        """Fresh native authority after expensive source reading, before output."""
        self._budget()
        with self.db.read_snapshot(fresh=True):
            for case_id, evidence_id, target in sorted(self.destinations):
                previous = self.sources.get((case_id, evidence_id))
                if previous is None:
                    continue  # Unverified sources are never current results.
                current = self._source(case_id, evidence_id, target=target)
                if current['digest'] != previous['digest'] or current['native_seal'] != previous['native_seal']:
                    raise BriefConflict('A source changed before pricing publication; inspect it again')
            for ident, version in self.product_versions.items():
                current = self.db.fetch_one('SELECT MAX(version) AS version FROM product_revisions WHERE id=?', (ident,))
                if current['version'] != version:
                    raise BriefConflict('The product revision changed before publication')
            for ident in self.observation_ids:
                if self.db.fetch_one('SELECT 1 FROM price_observations WHERE replaces_id=?', (ident,)):
                    raise BriefConflict('An observation was replaced before publication')
            # Time-only changes are checked after all native/file work.
            if any(expired(value) for value in self.review_expiries) or any(
                    expired(source['evidence']['valid_until']) for source in self.sources.values()):
                raise BriefConflict('Source or review validity ended before pricing publication')
            as_of = clock()
            if any(as_of >= boundary if exclusive else as_of > boundary for boundary,exclusive in self.source_expiries):
                raise BriefConflict('Source validity ended before pricing publication')
        self._budget()

    def source(self, case_id, evidence_id):
        first = self._source(case_id, evidence_id)
        self._guard()
        result = {'evidence_id': evidence_id, 'source_digest': first['digest'],
                  'pages': first['origin']['pages'], 'text': first['origin']['text'], 'notice': NOTICE}
        context = self.feed_contexts.get(first['evidence']['document_id'])
        if context:
            result['market_feed'] = {'record':context['record'], 'stage_excerpt':context['stage_excerpt']}
        return result

    def _review(self, case_id, review, *, target=None):
        source = self._source(case_id, review['evidence_id'], target=target)
        if review['source_digest'] != source['digest']:
            raise BriefConflict('The reviewed source changed; inspect it again')
        if expired(review['reviewed_until']):
            raise ValueError('The buyer source review has expired')
        if source['origin']['text'].count(review['excerpt']) != 1:
            raise ValueError('Quote one exact, unique supporting excerpt; review every original page')
        self.review_expiries.append(review['reviewed_until'])
        return source

    def _product(self, product_id, version=None, *, target):
        # Resolve source-case metadata and rights before reading the private body.
        owner = self.db.fetch_one('SELECT case_id FROM product_revisions WHERE id=? LIMIT 1', (product_id,))
        if not owner:
            raise KeyError('Product identity was not found')
        self._shareable(owner['case_id'], target)
        row = self.db.fetch_one('SELECT * FROM product_revisions WHERE id=? ORDER BY version DESC LIMIT 1', (product_id,))
        if version is not None and row['version'] != version:
            raise BriefConflict('The product revision changed; review its current specifications')
        body = self._body(row)
        self._review(row['case_id'], body['source'], target=target)
        self.product_versions[row['id']] = row['version']
        return row, body

    def _append(self, table, case_id, body, save, *, expected_id=None):
        """One writer for authority, optimistic state, idempotency and audit."""
        digest = json_digest(body)
        with self.db.transaction() as con, self.db.bind_reads(con):
            self._authorize(case_id, write=True)
            self.repo.require_result_publication(case_id, con)
            old = con.execute(f'SELECT * FROM {table} WHERE case_id=? AND reviewed_by=? AND request_key=?',
                              (case_id, self.actor, body['request_key'])).fetchone()
            if old:
                if old['payload_digest'] != digest:
                    raise BriefConflict('This request key belongs to a different review')
                if expected_id is not None and old['id'] != expected_id:
                    raise BriefConflict('This request key belongs to a different product identity')
                # Idempotency preserves the record, never bypasses current source guards.
                self._review(case_id, body['source'])
                self._guard()
                return dict(old)
            result = save(con, digest)
            self._authorize(case_id, write=True)
            self.repo.require_result_publication(case_id, con)
            self.repo._audit(con, case_id, self.actor, table + '_recorded',
                             {'id': result['id'], 'payload_digest': digest})
            self._guard()
        self._authorize(case_id)
        return result

    def save_product(self, case_id, payload, product_id=None):
        body = ProductInput.model_validate(payload).model_dump(mode='json')
        if not product_id and body['expected_version'] != 0:
            raise BriefConflict('A new identity starts at version zero')
        if product_id and body['expected_version'] == 0:
            raise BriefConflict('A revision requires the current existing version')

        def save(con, digest):
            source = self._review(case_id, body['source'])
            values = [body['identity'], body['name'], body['unit'], *body['specifications'].values()]
            if any(value not in body['source']['excerpt'] for value in values):
                raise ValueError('Quote the exact identity, name, unit and each specification value')
            version, ident = 1, product_id or new_id('product')
            if product_id:
                prior = self.db.fetch_one('SELECT * FROM product_revisions WHERE id=? AND case_id=? ORDER BY version DESC LIMIT 1',
                                         (product_id, case_id))
                if not prior:
                    raise KeyError('Case product identity was not found')
                if prior['version'] != body['expected_version']:
                    raise BriefConflict('Product changed; reload before revising')
                previous = read_json(prior['body_json'])
                if any(body[key] != previous[key] for key in ('identity', 'kind')):
                    raise ValueError('Product identity and kind are immutable; create a separate identity')
                version = prior['version'] + 1
            elif body['expected_version'] != 0:
                raise BriefConflict('A new identity starts at version zero')
            elif self.db.fetch_one("""SELECT 1 FROM product_revisions WHERE case_id=?
                    AND json_extract(body_json,'$.identity')=?""", (case_id, body['identity'])):
                raise BriefConflict('This exact case identity already exists; revise it explicitly')
            con.execute('INSERT INTO product_revisions VALUES (?,?,?,?,?,?,?,?,?)',
                        (ident, version, case_id, json_text(body), source['digest'], self.actor,
                         body['request_key'], digest, utc_now()))
            return dict(self.db.fetch_one('SELECT * FROM product_revisions WHERE id=? AND version=?', (ident, version)))

        row = self._append('product_revisions', case_id, body, save, expected_id=product_id)
        return self._view(row)

    def save_price(self, case_id, payload):
        body = PriceInput.model_validate(payload).model_dump(mode='json')

        def save(con, digest):
            product, product_body = self._product(body['product_id'], body['product_version'], target=case_id)
            source = self._review(case_id, body['source'])
            feed = self.feed_contexts.get(source['evidence']['document_id'])
            if feed:
                from saqr.storage.market_feeds import record_terms
                record = feed['record']
                # The reviewed feed schema binds an explicit per-unit column,
                # currency, unit and every condition to the exact original row.
                # No total-to-rate division or inferred basis is admitted.
                proof = record['price_excerpt'] or source['origin']['text']
                if (body['stage'] != 'benchmark' or body['stage_excerpt'] != feed['stage_excerpt']
                        or any(body[key] != record[key] for key in ('source_date','quantity','unit','currency','unit_price'))
                        or body['price_excerpt'] != proof
                        or body['terms'] != record_terms(record)
                        or product_body['identity'] != record['product_identity']
                        or product_body['name'] != record['product_name']
                        or product_body['unit'] != record['unit']
                        or product_body['specifications'] != record['specifications']):
                    raise ValueError('Retain the exact feed product, price, stage and every condition/source note; no inferred equivalence or stage promotion')
            if source['evidence']['supplier_id'] != body['supplier_id']:
                raise ValueError('The price source must belong to this native supplier')
            if body['stage'] != 'quoted' and self.db.fetch_one("""SELECT 1 FROM quotations q
                    JOIN evidence e ON e.id=q.source_evidence_id AND e.case_id=q.case_id
                    JOIN documents d ON d.id=e.document_id
                    WHERE q.case_id=? AND d.sha256=(SELECT sha256 FROM documents WHERE id=?)""",
                    (case_id, source['evidence']['document_id'])):
                raise ValueError('A retained quotation cannot prove another price stage; retain separate stage evidence')
            excerpt, text = body['source']['excerpt'], source['origin']['text']
            if text.count(body['stage_excerpt']) != 1 or body['stage_excerpt'] not in excerpt:
                raise ValueError('Retain the complete exact stage proof inside the reviewed excerpt')
            # Stage is an explicit buyer classification of documentary proof,
            # not a claim that Saqr executed or independently verified a transaction.
            if body['unit'] is not None and body['unit'] != product_body['unit']:
                raise ValueError('Use the exact product unit; no implicit unit conversion')
            values = [*product_body['specifications'].values(), product_body['identity'],
                      *[v for v in body['terms'].values() if v is not None]]
            if body['source_date']:
                values.append(body['source_date'])
            if any(v not in excerpt for v in values):
                raise ValueError('Quote the exact product specifications, terms and source date; unknowns stay null')
            if body['quantity'] is not None and not re.search(r'(?<![\w.,])' + re.escape(body['quantity']) + r'(?![\w.,])', excerpt):
                raise ValueError('The exact quantity must occur in the reviewed source')
            if body['unit_price'] is not None and not feed and not source_amount(body['unit_price'], body['currency'], body['unit'],
                    body['price_excerpt'], source=body['price_excerpt'], buyer=False):
                raise ValueError('Use a complete supported exact currency/price/unit expression')
            if body['unit_price'] is not None and (text.count(body['price_excerpt']) != 1 or body['price_excerpt'] not in excerpt):
                raise ValueError('The complete price expression must occur once in the reviewed source')
            if body['replaces_id']:
                prior = self.db.fetch_one('SELECT * FROM price_observations WHERE id=? AND case_id=?', (body['replaces_id'], case_id))
                if not prior or any(prior[k] != body[k] for k in ('product_id', 'product_version', 'stage')):
                    raise ValueError('A correction must retain the same product revision and stage')
                old_body = read_json(prior['body_json'])
                if old_body['supplier_id'] != body['supplier_id']:
                    raise ValueError('A correction cannot change supplier identity')
                if self.db.fetch_one('SELECT 1 FROM price_observations WHERE replaces_id=?', (prior['id'],)):
                    raise BriefConflict('Another correction already replaced this observation')
            ident = new_id('price')
            con.execute('INSERT INTO price_observations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',
                        (ident, case_id, body['product_id'], body['product_version'], body['stage'],
                         body['replaces_id'], json_text(body), source['digest'], self.actor,
                         body['request_key'], digest, utc_now()))
            return self.db.fetch_one('SELECT * FROM price_observations WHERE id=?', (ident,))

        return self._view(self._append('price_observations', case_id, body, save))

    @staticmethod
    def _body(row):
        body = read_json(row['body_json'])
        if (json_digest(body) != row['payload_digest']
                or body['source']['source_digest'] != row['source_digest']
                or 'stage' in row and any(body[key] != row[key] for key in ('product_id', 'product_version', 'stage'))):
            raise ValueError('Stored pricing history failed its integrity check')
        return body

    @staticmethod
    def _view(row):
        return {key: value for key, value in row.items() if key not in {'body_json', 'payload_digest'}} | {
            'record': PricingHistory._body(row), 'notice': NOTICE, 'financial_use_authorized': False}

    def catalogue(self, case_id):
        allowed = sorted(self._destination_cases(case_id))
        target = self.repo.require_case(case_id)
        rows = self.db.fetch_all(f"""SELECT p.id,p.version FROM product_revisions p
            JOIN cases c ON c.id=p.case_id
            JOIN evidence e ON e.id=json_extract(p.body_json,'$.source.evidence_id') AND e.case_id=p.case_id
            WHERE p.case_id IN ({','.join('?' for _ in allowed)})
            AND c.category=? AND c.jurisdiction=? AND (c.data_label='development_fixture')=?
            AND e.evidence_status IN ('supported','supplier_stated')
            AND (p.case_id=? OR e.confidentiality='reusable')
            AND NOT EXISTS (SELECT 1 FROM product_revisions newer WHERE newer.id=p.id AND newer.version>p.version)
            ORDER BY p.id LIMIT ?""", (*allowed, target['category'], target['jurisdiction'],
                                       int(target['data_label']=='development_fixture'), case_id, MAX_RECORDS+1))
        if len(rows) > MAX_RECORDS:
            raise ValueError('Permitted product catalogue exceeds the 1,000-record inspection bound')
        result = []
        for row in rows:
            try:
                product, _ = self._product(row['id'], row['version'], target=case_id)
            except ValueError:
                continue
            result.append(self._view(product))
        self._guard()
        self._authorize(case_id)
        return {'products': result, 'notice': NOTICE}

    def history(self, case_id):
        self._authorize(case_id)
        products, observations = [], []
        for table, rows in (('product_revisions', products), ('price_observations', observations)):
            native = self.db.fetch_all(f'SELECT * FROM {table} WHERE case_id=? ORDER BY rowid LIMIT ?', (case_id, MAX_RECORDS + 1))
            if len(native) > MAX_RECORDS:
                raise ValueError('History exceeds the 1,000-record inspection bound; narrow the case')
            for row in native:
                view = self._view(row)
                try:
                    self._review(case_id, view['record']['source'])
                    if table == 'price_observations':
                        self._product(row['product_id'], row['product_version'], target=case_id)
                    view['source_status'] = 'current_review'
                except (ValueError, KeyError):
                    view['source_status'] = 'recheck_required'
                rows.append(view)
        latest = {row['id']: row['version'] for row in products}
        replaced = {row['record']['replaces_id'] for row in observations}
        for row in products:
            row['superseded'] = row['version'] != latest[row['id']]
        for row in observations:
            row['superseded'] = row['id'] in replaced
        self._guard()
        self._authorize(case_id)
        access = AccessService(self.db)
        can_record = (access.permits(access.get_principal(self.actor), 'case:control', case_id)[0]
                      and self.repo.require_case(case_id)['status'] != 'stopped')
        return {'products': products, 'observations': observations, 'notice': NOTICE, 'can_record': can_record}

    def reuse(self, case_id, payload):
        return self._reuse(case_id, payload)

    def analysis(self, case_id, payload):
        """Analyse the complete eligible series, never a truncated search page."""
        from saqr.agents.pricing_intelligence import analyse_history
        query = ReuseInput.model_validate(payload).model_dump(mode='json')
        result = self._reuse(case_id, query, complete=True)
        analysis = analyse_history(result['candidates'], query)
        self._guard()
        if any(date.fromisoformat(r['record']['source_date']) < clock().date() - timedelta(days=query['max_age_days'])
               for r in result['candidates']):
            raise BriefConflict('The historical age window expired during analysis; repeat it')
        self._authorize(case_id)
        return {**analysis, 'held_sources': result['held_sources'],
                'status': 'incomplete_sources' if result['held_sources'] else analysis['status'],
                'financial_use_authorized': False, 'notice': NOTICE}

    def _reuse(self, case_id, payload, *, complete=False):
        query = ReuseInput.model_validate(payload).model_dump(mode='json')
        self._authorize(case_id)
        product, product_body = self._product(query['product_id'], query['product_version'], target=case_id)
        if query['unit'] != product_body['unit']:
            raise ValueError('The comparison unit must match the product revision exactly')
        allowed = sorted(self._destination_cases(case_id))
        target = self.repo.require_case(case_id)
        # Native case/viewer and evidence scope gates precede bodies and limits.
        placeholders = ','.join('?' for _ in allowed)
        rows = self.db.fetch_all(f"""SELECT p.* FROM price_observations p
            JOIN cases c ON c.id=p.case_id
            JOIN evidence e ON e.id=json_extract(p.body_json,'$.source.evidence_id') AND e.case_id=p.case_id
            WHERE p.case_id IN ({placeholders}) AND p.product_id=? AND p.product_version=? AND p.stage=?
            AND c.category=? AND c.jurisdiction=? AND (c.data_label='development_fixture')=?
            AND e.evidence_status IN ('supported','supplier_stated')
            AND (p.case_id=? OR e.confidentiality='reusable')
            AND NOT EXISTS (SELECT 1 FROM price_observations replacement WHERE replacement.replaces_id=p.id)
            ORDER BY p.id LIMIT ?""", (*allowed, query['product_id'], query['product_version'], query['stage'],
                                  target['category'], target['jurisdiction'], int(target['data_label']=='development_fixture'), case_id, MAX_RECORDS+1))
        if len(rows) > MAX_RECORDS:
            raise ValueError('Permitted history exceeds the 1,000-record review bound; narrow the product/stage')
        candidates, inspected, held = [], [], 0
        for row in rows:
            body = self._body(row)
            try:
                source = self._review(row['case_id'], body['source'], target=case_id)
            except ValueError:
                held += 1
                continue  # Unavailable evidence is not a reusable result.
            if not source['evidence']['valid_until']:
                continue  # Unknown source validity never becomes fresh by creation time.
            validity_hold = False
            validity_boundaries = []
            for clause in VALIDITY_CLAUSE.findall(source['origin']['text']):
                try:
                    boundary, exclusive = clause_expiry(clause)
                    validity_boundaries.append((boundary,exclusive))
                    validity_hold |= clock() >= boundary if exclusive else clock() > boundary
                except (ValueError,TypeError,OverflowError):
                    validity_hold = True
            inspected.append(row)
            self.observation_ids.add(row['id'])
            if len(inspected) > MAX_RECORDS:
                raise ValueError('Eligible history exceeds the 1,000-source review bound; narrow the product/stage')
            if (not body['source_date'] or body['unit_price'] is None
                    or date.fromisoformat(body['source_date']) < clock().date() - timedelta(days=query['max_age_days'])
                    or body['currency'] != query['currency'] or body['unit'] != query['unit']
                    or body['quantity'] is None or identity(body['quantity']) != identity(query['quantity'])
                    or body['terms'] != query['terms']
                    or stated_currencies(source['origin']['text']) != {query['currency']}
                    or validity_hold
                    or material_source_conditions(source['origin']['text'])):
                continue
            self.source_expiries.update(validity_boundaries)
            candidates.append(self._view(row) | {'match': 'exact_recorded_conditions', 'current_claim': False})
        candidates.sort(key=lambda r: (r['record']['source_date'], r['id']), reverse=True)
        result = candidates if complete else candidates[:query['limit']]
        # Fresh snapshots fence permission, source, supersession, case-scope,
        # product-revision and time-only changes immediately before publication.
        self._guard()
        for row in result:
            if date.fromisoformat(row['record']['source_date']) < clock().date() - timedelta(days=query['max_age_days']):
                raise BriefConflict('The historical age window expired during lookup; repeat it')
        self._authorize(case_id)
        return {'status': ('candidates_with_holds' if held else 'candidates') if result else ('recheck_required' if held else 'no_eligible_history'),
                'candidates': result, 'held_sources': held,
                'eligible_matches': len(candidates), 'returned': len(result), 'limit': query['limit'],
                'financial_use_authorized': False, 'notice': NOTICE}

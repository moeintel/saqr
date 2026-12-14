"""Owner-private chat history. Linking a case creates no sourcing authority."""
from saqr.controls.access import AccessService
from saqr.storage.database import utc_now, json_text, read_json
from saqr.storage.repository import new_id
from saqr.storage.working_brief import BriefConflict


def can_store_chat(access, principal):
    return access.permits(principal, 'cases:create')[0] or access.permits(principal, 'data:approve')[0]


class SpecialistConversations:
    def __init__(self, repository):
        self.repository = repository
        self.database = repository.database

    def owned(self, actor, ident, *, capability=None, connection=None):
        access = AccessService(self.database)
        try:
            principal = access.get_principal(actor)
        except KeyError as error:
            raise PermissionError('Current conversation ownership is required.') from error
        if not can_store_chat(access, principal):
            raise PermissionError('Current buyer or data-owner access is required for your conversation.')
        query = 'SELECT * FROM specialist_conversations WHERE id=? AND owner_id=?'
        row = (connection.execute(query, (ident, actor)).fetchone() if connection else
               self.database.fetch_one(query, (ident, actor)))
        if row is None or (capability is not None and row['capability'] != capability):
            raise PermissionError('This conversation is unavailable to this account.')
        if row['case_id'] and not access.permits(principal, 'case:view', row['case_id'])[0]:
            raise PermissionError('Current access to the attached case is required.')
        return dict(row)

    def create(self, connection, actor, capability):
        ident, now = new_id('conversation'), utc_now()
        connection.execute('INSERT INTO specialist_conversations VALUES (?,?,?,?,?,?)',
                           (ident, actor, capability, None, now, now))
        return ident

    def project(self, actor, ident, *, before=None):
        with self.database.read_snapshot():
            thread = self.owned(actor, ident)
            marker = None
            if before:
                row = self.database.fetch_one('SELECT rowid position FROM specialist_chat_turns WHERE id=? AND conversation_id=?',
                                             (before, ident))
                if not row:
                    raise ValueError('The earlier-message cursor does not belong to this conversation.')
                marker = row['position']
            rows = self.database.fetch_all('''SELECT id,case_context_id,message,reply,intent,status,model_call_id,error,created_at,shareable,reply_content_json
                FROM specialist_chat_turns WHERE conversation_id=? AND (? IS NULL OR rowid<?)
                ORDER BY rowid DESC LIMIT 51''', (ident, marker, marker))
            more = len(rows) > 50
            turns = list(reversed(rows[:50]))
            for turn in turns:
                content = read_json(turn.pop('reply_content_json'))
                turn['shareable'] = bool(turn['shareable'])
                if content:
                    turn['content'] = content
            result = {**thread, 'turns': turns, 'earlier_before': turns[0]['id'] if more else None}
        with self.database.read_snapshot(fresh=True):
            current = self.owned(actor, ident)
            if current['case_id'] != thread['case_id']:
                raise BriefConflict('The conversation attached to a case while it was loading. Reopen it.')
        return result

    def for_case(self, actor, case_id):
        access = AccessService(self.database)
        principal = access.get_principal(actor)
        if not access.permits(principal, 'case:view', case_id)[0]:
            raise PermissionError('Current case access is required.')
        if not can_store_chat(access, principal):
            return {}
        rows = self.database.fetch_all('SELECT id,capability FROM specialist_conversations WHERE case_id=? AND owner_id=?',
                                       (case_id, actor))
        return {row['capability']: self.project(actor, row['id']) for row in rows}

    def recent(self, actor, capability, before=None):
        access = AccessService(self.database)
        if not can_store_chat(access, access.get_principal(actor)):
            raise PermissionError('Current conversation access is required.')
        marker = None
        if before:
            row = self.database.fetch_one('SELECT rowid position FROM specialist_conversations WHERE id=? AND owner_id=? AND capability=?',
                                          (before, actor, capability))
            if not row:
                raise ValueError('The conversation cursor is unavailable to this account.')
            marker = row['position']
        # Drafts have no case-list entry. Keep them discoverable after New task or a lost response.
        rows = self.database.fetch_all('''SELECT id,updated_at FROM specialist_conversations
            WHERE owner_id=? AND capability=? AND case_id IS NULL AND (? IS NULL OR rowid<?)
            ORDER BY rowid DESC LIMIT 51''', (actor, capability, marker, marker))
        items = [{'id': row['id'], 'updated_at': row['updated_at'],
                  'title': (self.database.fetch_one('SELECT message FROM specialist_chat_turns WHERE conversation_id=? ORDER BY rowid LIMIT 1',
                                                   (row['id'],)) or {}).get('message', 'New conversation')[:160]}
                 for row in rows[:50]]
        with self.database.read_snapshot(fresh=True):
            if not can_store_chat(access, access.get_principal(actor)):
                raise PermissionError('Current conversation access is required.')
        return {'conversations':items, 'next_before':items[-1]['id'] if len(rows)>50 else None}

    def history(self, actor, ident):
        self.owned(actor, ident)
        rows = self.database.fetch_all('''SELECT message,reply,shareable FROM specialist_chat_turns
            WHERE conversation_id=? AND status IN ('succeeded','local') ORDER BY rowid DESC LIMIT 2''', (ident,))
        recent = [item for row in reversed(rows) for item in
                ([{'role': 'user', 'text': row['message']}] +
                 ([{'role': 'assistant', 'text': row['reply']}] if row['reply'] and row['shareable'] else []))][-4:]
        goal = self.database.fetch_one("""SELECT message FROM specialist_chat_turns
            WHERE conversation_id=? AND intent='sourcing' AND reply IS NULL ORDER BY rowid LIMIT 1""", (ident,))
        if goal and not any(item['role']=='user' and item['text']==goal['message'] for item in recent):
            recent = [{'role': 'user', 'text': goal['message']}, *recent[-3:]]
        return recent

    def attach(self, connection, actor, ident, case_id, capability):
        thread = self.owned(actor, ident, capability=capability, connection=connection)
        if thread['case_id'] not in {None, case_id}:
            raise BriefConflict('Continue this conversation in its existing case, or start a new conversation.')
        if connection.execute("SELECT 1 FROM specialist_chat_turns WHERE conversation_id=? AND status='pending'", (ident,)).fetchone():
            raise BriefConflict('Wait for the current reply before attaching this conversation to a case.')
        connection.execute('UPDATE specialist_conversations SET case_id=?,updated_at=? WHERE id=?',
                           (case_id, utc_now(), ident))

    def begin(self, actor, capability, message, request_key, ident=None, case_id=None):
        with self.database.transaction() as con, self.database.bind_reads(con):
            access = AccessService(self.database)
            if not can_store_chat(access, access.get_principal(actor)):
                raise PermissionError('Current buyer or data-owner access is required to save a conversation.')
            if ident:
                thread = self.owned(actor, ident, capability=capability, connection=con)
                if case_id and thread['case_id'] != case_id:
                    raise BriefConflict('This conversation belongs to a different case.')
            else:
                existing = None
                if case_id:
                    if not access.permits(access.get_principal(actor), 'case:view', case_id)[0]:
                        raise PermissionError('Current case access is required.')
                    existing = con.execute('SELECT id FROM specialist_conversations WHERE owner_id=? AND case_id=? AND capability=?',
                                           (actor, case_id, capability)).fetchone()
                ident = existing['id'] if existing else self.create(con, actor, capability)
                if case_id and not existing:
                    self.attach(con, actor, ident, case_id, capability)
                thread = self.owned(actor, ident, capability=capability, connection=con)
            if thread['case_id'] and not access.permits(access.get_principal(actor), 'case:operate', thread['case_id'])[0]:
                raise PermissionError('Current case operating access is required to continue this conversation.')
            if con.execute('SELECT 1 FROM specialist_chat_turns WHERE conversation_id=? AND request_key=?',
                           (ident, request_key)).fetchone():
                raise BriefConflict('This message is already saved. Reopen the conversation instead of sending it again.')
            if con.execute("SELECT 1 FROM specialist_chat_turns WHERE conversation_id=? AND status='pending'", (ident,)).fetchone():
                raise BriefConflict('Wait for the current reply. No second request was sent.')
            history = self.history(actor, ident)
            turn_id = new_id('chat_turn')
            con.execute('''INSERT INTO specialist_chat_turns
                (id,conversation_id,case_context_id,request_key,message,status,created_at) VALUES (?,?,?,?,?,?,?)''',
                (turn_id, ident, thread['case_id'], request_key, message, 'pending', utc_now()))
        return ident, turn_id, history

    def finish(self, actor, ident, turn_id, result, *, local=False, publish_check=None):
        with self.database.transaction() as con, self.database.bind_reads(con):
            thread = self.owned(actor, ident, connection=con)
            access = AccessService(self.database)
            if thread['case_id'] and not access.permits(access.get_principal(actor), 'case:operate', thread['case_id'])[0]:
                raise PermissionError('Current case operating access is required to publish this reply.')
            if not local and not access.permits(access.get_principal(actor), 'data:approve')[0]:
                raise PermissionError('Current data-processing permission is required to publish an AI reply.')
            if not local and thread['case_id']:
                from saqr.controls.operations import acting_as
                with acting_as(actor):
                    self.repository.require_result_publication(thread['case_id'], con)
            if publish_check is not None:
                publish_check()
            content = result.get('content') or {}
            if content and (not local or result.get('shareable', True)
                            or thread['capability'] != 'research'
                            or content.get('case_id') != thread['case_id']
                            or content.get('type') not in {'research_evidence', 'research_note'}
                            or content.get('version') != 1):
                raise ValueError('Structured Research evidence must remain local in its exact case.')
            if len(json_text(content).encode()) > 524288:
                raise ValueError('The saved evidence reply exceeds its local content bound. Inspect the native sources.')
            changed = con.execute('''UPDATE specialist_chat_turns
                SET reply=?,intent=?,status=?,model_call_id=?,shareable=?,reply_content_json=?
                WHERE id=? AND conversation_id=? AND status='pending' ''',
                (result['reply'], result['intent'], 'local' if local else 'succeeded',
                 result.get('model_call_id'), int(result.get('shareable', True)), json_text(content), turn_id, ident)).rowcount
            if changed != 1:
                raise BriefConflict('This reply no longer matches its saved pending message.')
            if result.get('search_subject') is not None:
                from saqr.storage.database import json_digest
                from saqr.workflows.research_subject import EVENT, validate_subject, validate_items
                if thread['capability'] != 'research' or result['intent'] != 'sourcing' or local:
                    raise ValueError('A public search subject requires a successful Research language turn.')
                message = con.execute('SELECT message FROM specialist_chat_turns WHERE id=?', (turn_id,)).fetchone()['message']
                subject = validate_subject(message, result['search_subject'])
                items = validate_items(message, subject, result.get('search_items', []))
                self.repository._audit(con, thread['case_id'], actor, EVENT,
                    {'turn_id': turn_id, 'message_digest': json_digest(message), 'subject': subject, 'items': items,
                     'item_kinds': result.get('item_kinds', []), 'spelling': result.get('spelling', [])})
            con.execute('UPDATE specialist_conversations SET updated_at=? WHERE id=?', (utc_now(), ident))

    def fail(self, ident, turn_id, error):
        self.database.execute("""UPDATE specialist_chat_turns SET status='failed',error=?
            WHERE id=? AND conversation_id=? AND status='pending'""", (str(error)[:1000], turn_id, ident))

"""Private local workspace selection and retained buyer ownership checks."""
import os
from pathlib import Path
import re
import shlex
import stat
from contextlib import contextmanager

SELECTION = 'SAQR_LOCAL_BUYER_WORKSPACE'
ACTOR = 'principal_development_owner'
TASKS = frozenset({'intake', 'agent_conversation', 'lead_decision', 'lead_review',
                   'research_intake', 'research_plan', 'research_review',
                   'commercial_extraction', 'commercial_review'})
READ_WRITE = {
    'PATCH': {'working-brief'},
    'POST': {'working-brief/prepare', 'working-brief/statements', 'working-brief/decisions',
             'working-brief/confirm', 'working-brief/control', 'working-brief/research-scope',
             'working-brief/delegate', 'working-brief/close-delegation',
             'working-brief/inputs/finalize',
             'agents/lead/conversation', 'agents/supplier_intelligence/conversation',
             'agents/commercial_intelligence/conversation', 'agents/supplier_engagement/conversation',
             'documents', 'evidence', 'agents/commercial_intelligence/analyses', 'quote-condition-reviews',
             'pricing/products', 'pricing/observations', 'pricing/reuse',
             'qualify', 'compare', 'suppliers', 'agents/research/prepare', 'agents/research/start',
             'agents/research/chat/reply', 'agents/research/chat/start', 'agents/research/chat/online',
             'agents/research/chat/online/review', 'agents/research/chat/refine',
             'agents/research/chat/lead', 'agents/research/control', 'agents/research/candidates',
             'provider-data', 'stop'},
    'PUT': {'authority'},
}
CASE_ROUTE = re.compile(r'/api/cases/(case_[a-f0-9]{16})/(.+)')


def private_text(path: Path, *, limit: int = 65536) -> str:
    """Read an existing owner-only regular file; never echo its content on error."""
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(descriptor, 'r') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or info.st_size > limit):
            raise ValueError('The local workspace requires owner-only regular configuration files.')
        value = stream.read(limit + 1)
        if len(value) > limit:
            raise ValueError('The local workspace configuration exceeds its bound.')
        return value


def credential_from_env(path: Path, name: str) -> str:
    if not re.fullmatch(r'[A-Z][A-Z0-9_]*', name):
        raise ValueError('Invalid local credential variable name.')
    assignments = []
    for line in private_text(path).splitlines():
        match = re.fullmatch(r'\s*(?:export\s+)?' + re.escape(name) + r'\s*=\s*(.*)', line)
        if match:
            values = shlex.split(match[1], comments=True, posix=True)
            if len(values) != 1 or not values[0]:
                raise ValueError('The existing local credential needs one nonempty assignment.')
            assignments.append(values[0])
    if len(assignments) != 1:
        raise ValueError('The existing local credential must be configured exactly once.')
    return assignments[0]


@contextmanager
def local_api_session(directory):
    """Own one selected API; recover only to paused, never settle or resume work."""
    import fcntl
    from saqr.controls.operations import RuntimeControl
    from saqr.model_service.lifecycle import execution_owner
    from saqr.storage.database import Database
    directory = Path(directory).resolve(strict=True)
    path = directory / 'case.db'
    if not path.is_file():
        raise ValueError('The selected workspace database is missing; refusing an empty replacement.')
    lock_path = directory / 'api-owner.lock'
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError('The workspace API lock must be an owner-only regular file.')
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError('Another API still owns this workspace. Stop it before restarting.') from None
        current = lock_path.stat(follow_symlinks=False)
        if (info.st_dev, info.st_ino) != (current.st_dev, current.st_ino):
            raise RuntimeError('Workspace API ownership changed during startup.')
        database = Database(path)
        runtime = RuntimeControl(database)
        owner = execution_owner(path)
        runtime.request_shutdown(owner, require_exited_owners=True)
        try:
            yield
        finally:
            if runtime.control()['state'] != 'draining':
                runtime.request_shutdown(owner)
    finally:
        os.close(fd)


def buyer_case(database, case_id):
    return bool(database.fetch_one("""SELECT 1 FROM sourcing_create_requests request
        JOIN cases c ON c.id=request.case_id
        WHERE request.case_id=? AND request.actor_id=? AND c.data_label='user_supplied'""",
        (case_id, ACTOR)))


def buyer_write(database, method, path):
    match = CASE_ROUTE.fullmatch(path)
    if not match:
        return False
    case_id, suffix = match.groups()
    if method == 'POST' and suffix == 'working-brief/document-coverage':
        # Permit only the native, version-bound review of the new two-source
        # comparison workflows. The endpoint still checks every segment and right.
        if not buyer_case(database, case_id):
            return False
        return bool(database.fetch_one("""
            SELECT 1 FROM working_briefs b JOIN sourcing_create_requests r ON r.case_id=b.case_id
            JOIN agent_analyses a ON a.case_id=b.case_id
            WHERE b.case_id=? AND r.actor_id=? AND b.confirmed_requirement_version=2 AND a.status='proposed'
              AND (SELECT count(*) FROM documents d WHERE d.case_id=b.case_id)=2
              AND ((r.request_key GLOB 'pair-*-r6-case'
                    AND json_extract(a.body_json,'$.rate_review.arithmetic_agrees')=1
                    AND json_extract(a.body_json,'$.offer.currency')='AED'
                    AND json_extract(a.body_json,'$.classroom_pair')=1
                    AND json_extract(a.model_json,'$.fact_method')='quoted_rates_v1')
                OR (r.request_key GLOB 'pair-*-pdf-case'
                    AND json_extract(a.body_json,'$.pdf_pair')=1
                    AND json_array_length(a.body_json,'$.pdf_review.blockers')=0
                    AND json_array_length(a.body_json,'$.pdf_review.items')>0
                    AND json_extract(a.model_json,'$.fact_method')='explicit_table'))
            GROUP BY b.case_id HAVING count(DISTINCT a.document_id)=2 AND count(DISTINCT a.supplier_id)=2
              AND count(DISTINCT json_extract(a.body_json,'$.offer.currency'))=1
        """, (case_id, ACTOR)))
    admitted = suffix in READ_WRITE.get(method, ())
    if method == 'POST' and re.fullmatch(r'working-brief/questions/[^/]+/answer', suffix):
        admitted = True
    if method == 'POST' and re.fullmatch(r'pricing/products/product_[a-f0-9]{16}/revisions', suffix):
        admitted = True
    if method == 'POST' and re.fullmatch(r'provider-data/processing_[a-f0-9]{32}/revoke', suffix):
        admitted = True
    if method=='POST' and (re.fullmatch(r'messages/message_[a-f0-9]{16}/(?:offer-review|review)',suffix)
            or re.fullmatch(r'agent-analyses/analysis_[a-f0-9]{16}/record',suffix)):
        admitted = True
    return admitted and buyer_case(database, case_id)

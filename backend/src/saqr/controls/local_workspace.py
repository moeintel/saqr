"""Private local workspace selection and retained buyer ownership checks."""
import os
from pathlib import Path
import re
import shlex
import stat

SELECTION = 'SAQR_LOCAL_BUYER_WORKSPACE'
ACTOR = 'principal_development_owner'
TASKS = frozenset({'intake', 'agent_conversation', 'lead_decision', 'lead_review',
                   'research_intake', 'research_plan', 'research_review'})
READ_WRITE = {
    'PATCH': {'working-brief'},
    'POST': {'working-brief/prepare', 'working-brief/statements', 'working-brief/decisions',
             'working-brief/confirm', 'working-brief/control', 'working-brief/research-scope',
             'working-brief/delegate', 'working-brief/close-delegation',
             'agents/lead/conversation', 'agents/supplier_intelligence/conversation',
             'agents/commercial_intelligence/conversation', 'agents/supplier_engagement/conversation',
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
    admitted = suffix in READ_WRITE.get(method, ())
    if method == 'POST' and re.fullmatch(r'working-brief/questions/[^/]+/answer', suffix):
        admitted = True
    return admitted and buyer_case(database, case_id)

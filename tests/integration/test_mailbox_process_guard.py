"""A separate real process rechecks native permission without touching a network."""
import base64
import json
import selectors
import fcntl
import os
import resource
import pytest
import subprocess
import sys

from test_mailbox_controls import seed
from saqr.controls.operations import acting_as
from saqr.integrations.mailbox.smtp_imap import outgoing
from saqr.model_service.service import ReplayModelService
from saqr.storage.database import read_json
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.engagement import EngagementRuns


@pytest.mark.parametrize("high_descriptor",[False,True],ids=["ordinary_pipe","pipe_above_select_limit"])
def test_real_process_fresh_read_only_guard_observes_revocation_before_transport(client,high_descriptor):
    soft_limit=resource.getrlimit(resource.RLIMIT_NOFILE)[0]
    if high_descriptor and soft_limit!=resource.RLIM_INFINITY and soft_limit<=1100:
        pytest.skip("This host cannot allocate a descriptor above select FD_SETSIZE")
    control,repo,actor,cid,sid,run,_,permit,_=seed(client)
    flow=CaseFlow(repo,model=ReplayModelService({'clarification':{'decision':'send','position_id':'ask','source_slots':[]}}),mailbox=client.app.state.mailbox)
    with acting_as(actor):
        assert EngagementRuns(flow).step(cid,sid,run)['status']=='waiting'
        box=repo.database.fetch_one('SELECT id FROM outbox WHERE case_id=?',(cid,))
        operation,profile=control.begin(run,'send',outbox_id=box['id'])
    original=read_json(operation['request_json'])
    request={'operation':'send','profile':profile.model_dump(mode='json'),
        'native_operation':{'database':str(repo.database.path.resolve()),'operation_id':operation['id'],'binding':operation['profile_digest'],'purpose':'send'},
        'payload':{'wire':base64.b64encode(outgoing(profile,operation['profile_digest'],original['intent_key'],original)).decode(),'recipient':original['payload']['to']}}
    code='''import json,sys
from saqr.contracts.mailbox import MailboxProfile
from saqr.integrations.mailbox.smtp_imap import native_process_guard
r=json.loads(sys.stdin.readline())
g=native_process_guard(r['native_operation'],MailboxProfile.model_validate(r['profile']),r['operation'],r['payload'])
g()
print('ready',flush=True)
sys.stdin.readline()
try:g()
except PermissionError:print('revoked',flush=True)
else:raise AssertionError('A stale process retained source permission')
'''
    child=subprocess.Popen([sys.executable,'-c',code],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    duplicated_fd=None
    try:
        child.stdin.write(json.dumps(request)+'\n');child.stdin.flush()
        descriptor=child.stdout.fileno()
        if high_descriptor:
            duplicated_fd=fcntl.fcntl(descriptor,fcntl.F_DUPFD,1100)
            descriptor=duplicated_fd
            assert descriptor>=1100
        # select() rejects descriptors >=FD_SETSIZE even when the pipe is ready.
        # The scalable selector keeps the same finite wait and actual child check.
        with selectors.DefaultSelector() as ready:
            ready.register(descriptor,selectors.EVENT_READ)
            assert ready.select(5),'Native guard did not finish its bounded local read'
        assert child.stdout.readline().strip()=='ready'
        control.revoke(permit['id'],actor,case_id=cid)
        output,error=child.communicate('continue\n',timeout=5)
        assert child.returncode==0,error
        assert output.strip()=='revoked'
    finally:
        if duplicated_fd is not None:os.close(duplicated_fd)
        if child.poll() is None:child.kill();child.communicate()
    # The actual child entry point must reject the same revoked operation before
    # entering the network implementation, not merely discard a late result.
    code='''import json,sys
import saqr.integrations.mailbox.smtp_imap as module
def forbidden(*args,**kwargs):raise AssertionError('Transport entered before current native permission')
module.SMTPIMAPMailbox._network=forbidden
try:module.execute_child(json.load(sys.stdin))
except PermissionError:print('blocked_before_network')
else:raise AssertionError('Revoked child operation was accepted')
'''
    checked=subprocess.run([sys.executable,'-c',code],input=json.dumps(request),text=True,capture_output=True,timeout=5)
    assert checked.returncode==0,checked.stderr
    assert checked.stdout.strip()=='blocked_before_network'
    assert repo.database.fetch_one('SELECT status FROM mailbox_operations WHERE id=?',(operation['id'],))['status']=='running'

import pytest


@pytest.mark.parametrize('status_kind',['no_rss','missing_file'])
def test_linux_collection_child_exit_race_preserves_completed_output(monkeypatch,status_kind):
    import io,subprocess
    import saqr.integrations.search.reader as reader
    class Process:
        pid=123;killed=False;exited=False;calls=0;waits=[]
        def communicate(self,*args,**kwargs):
            self.calls+=1
            if self.calls==1:raise subprocess.TimeoutExpired('fixture',.25)
            return b'{"documents":[]}',b''
        def poll(self):return 0 if self.exited else None
        def wait(self,*,timeout):self.waits.append(timeout);self.exited=True;return 0
        def kill(self):self.killed=True
    process=Process()
    def status(*args,**kwargs):
        if status_kind=='missing_file':raise FileNotFoundError('child exiting')
        return io.StringIO('Name:\tpython\nState:\tR (running)\n')
    monkeypatch.setattr(reader.sys,'platform','linux');monkeypatch.setattr(reader,'open',status,raising=False)
    assert reader._communicate_collection(process,b'{}')==(b'{"documents":[]}',b'')
    assert not process.killed and process.calls==2 and len(process.waits)==1 and 0<process.waits[0]<=.25


@pytest.mark.parametrize('status_kind',['no_rss','missing_file'])
def test_live_linux_collection_child_with_unavailable_rss_is_stopped(monkeypatch,status_kind):
    import io,subprocess
    import saqr.integrations.search.reader as reader
    class Process:
        pid=123;killed=False;waits=[]
        def communicate(self,*args,**kwargs):
            if self.killed:return b'',b''
            raise subprocess.TimeoutExpired('fixture',.25)
        def poll(self):return None
        def wait(self,*,timeout):self.waits.append(timeout);raise subprocess.TimeoutExpired('fixture',timeout)
        def kill(self):self.killed=True
    process=Process()
    def status(*args,**kwargs):
        if status_kind=='missing_file':raise FileNotFoundError('missing proc status')
        return io.StringIO('State:\tR (running)\n')
    monkeypatch.setattr(reader.sys,'platform','linux');monkeypatch.setattr(reader,'open',status,raising=False)
    with pytest.raises(ValueError,match='child stopped'):reader._communicate_collection(process,b'{}')
    assert process.killed and all(0<=timeout<=.25 for timeout in process.waits)


def test_linux_collection_exit_wait_preserves_original_total_deadline(monkeypatch):
    import io,subprocess
    import saqr.integrations.search.reader as reader
    clock=[0.0]
    class Process:
        pid=123;killed=False;waits=[]
        def communicate(self,*args,**kwargs):
            if self.killed:return b'',b''
            clock[0]=19.8;raise subprocess.TimeoutExpired('fixture',.25)
        def poll(self):return None
        def wait(self,*,timeout):self.waits.append(timeout);clock[0]=20.01;return 0
        def kill(self):self.killed=True
    process=Process();monkeypatch.setattr(reader.sys,'platform','linux');monkeypatch.setattr(reader,'monotonic',lambda:clock[0]);monkeypatch.setattr(reader,'open',lambda *a,**k:io.StringIO('State:\tR (running)\n'),raising=False)
    with pytest.raises(ValueError,match='exceeded total time'):reader._communicate_collection(process,b'{}')
    assert process.killed and process.waits==pytest.approx([.2])


def test_linux_collection_observed_memory_overrun_still_stops_child(monkeypatch):
    import io,subprocess
    import saqr.integrations.search.reader as reader
    class Process:
        pid=123;killed=False
        def communicate(self,*args,**kwargs):
            if self.killed:return b'',b''
            raise subprocess.TimeoutExpired('fixture',.25)
        def kill(self):self.killed=True
    process=Process();monkeypatch.setattr(reader.sys,'platform','linux');monkeypatch.setattr(reader,'open',lambda *a,**k:io.StringIO('VmRSS:\t600000 kB\n'),raising=False)
    with pytest.raises(ValueError,match='512 MiB'):reader._communicate_collection(process,b'{}')
    assert process.killed


@pytest.mark.parametrize('status_kind',['permission_denied','invalid_rss'])
def test_other_linux_collection_monitor_failures_still_stop_immediately(monkeypatch,status_kind):
    import io,subprocess
    import saqr.integrations.search.reader as reader
    class Process:
        pid=123;killed=False
        def communicate(self,*args,**kwargs):
            if self.killed:return b'',b''
            raise subprocess.TimeoutExpired('fixture',.25)
        def wait(self,**kwargs):pytest.fail('A malformed or inaccessible monitor cannot wait for exit')
        def kill(self):self.killed=True
    process=Process()
    def status(*args,**kwargs):
        if status_kind=='permission_denied':raise PermissionError('proc status denied')
        return io.StringIO('VmRSS:\tinvalid kB\n')
    monkeypatch.setattr(reader.sys,'platform','linux');monkeypatch.setattr(reader,'open',status,raising=False)
    with pytest.raises(ValueError,match='child stopped'):reader._communicate_collection(process,b'{}')
    assert process.killed

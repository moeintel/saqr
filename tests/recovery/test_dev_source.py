"""Real disposable Git remotes: never serve an old or unpublished main."""
import importlib.util
from pathlib import Path
import subprocess

import pytest

spec=importlib.util.spec_from_file_location('dev_source',Path(__file__).parents[2]/'scripts/dev_source.py')
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)


def git(root,*args):
    return subprocess.check_output(['git','-C',str(root),*args],text=True,stderr=subprocess.PIPE).strip()


def commit(root,text):
    (root/'version.txt').write_text(text)
    git(root,'add','version.txt');git(root,'commit','-qm',text)


@pytest.fixture
def repositories(tmp_path):
    remote=tmp_path/'remote.git';seed=tmp_path/'seed';local=tmp_path/'local'
    subprocess.run(['git','init','--bare','--initial-branch=main',str(remote)],check=True,capture_output=True)
    subprocess.run(['git','clone',str(remote),str(seed)],check=True,capture_output=True)
    for repo in [seed]:
        git(repo,'config','user.name','Offline test');git(repo,'config','user.email','offline@example.invalid')
    commit(seed,'original');git(seed,'push','origin','main')
    subprocess.run(['git','clone',str(remote),str(local)],check=True,capture_output=True)
    git(local,'config','user.name','Offline test');git(local,'config','user.email','offline@example.invalid')
    return seed,local


def test_clean_main_fast_forwards_and_preserves_untracked_private_runtime(repositories):
    seed,local=repositories
    private=local/'.env';private.write_text('synthetic local selection')
    commit(seed,'new published main');git(seed,'push','origin','main')
    source.prepare(local)
    assert (local/'version.txt').read_text()=='new published main'
    assert private.read_text()=='synthetic local selection'
    assert git(local,'rev-parse','HEAD')==git(seed,'rev-parse','HEAD')


@pytest.mark.parametrize('mode',['dirty','branch','ahead','diverged','offline'])
def test_unverifiable_source_is_refused_without_overwriting_work(repositories,mode):
    seed,local=repositories
    if mode=='dirty':(local/'version.txt').write_text('unsaved work')
    if mode=='branch':git(local,'switch','-c','codex/unmerged')
    if mode in {'ahead','diverged'}:commit(local,'local work')
    if mode=='diverged':commit(seed,'remote work');git(seed,'push','origin','main')
    if mode=='offline':git(local,'remote','set-url','origin',str(local/'absent.git'))
    head=git(local,'rev-parse','HEAD');body=(local/'version.txt').read_text()
    with pytest.raises(RuntimeError):source.prepare(local)
    assert git(local,'rev-parse','HEAD')==head
    assert (local/'version.txt').read_text()==body

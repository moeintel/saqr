"""Start normal local development only from verified, clean, published main."""
from pathlib import Path
import subprocess
import sys


def git(root, *args):
    try:
        result = subprocess.run(['git', '-C', str(root), *args], text=True, capture_output=True, timeout=30)
    except subprocess.TimeoutExpired as error:
        raise RuntimeError('Git verification timed out. No development service was started.') from error
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or 'Git could not verify the development source.')
    return result.stdout.strip()


def prepare(root):
    if git(root, 'branch', '--show-current') != 'main':
        raise RuntimeError('just dev uses published main. Save and merge this branch before starting.')
    if git(root, 'status', '--porcelain', '--untracked-files=no'):
        raise RuntimeError('Main has local edits. Save and merge them before starting; nothing was overwritten.')
    git(root, 'fetch', '--no-tags', 'origin', 'refs/heads/main:refs/remotes/origin/main')
    git(root, 'merge', '--ff-only', 'origin/main')
    if git(root, 'rev-parse', 'HEAD') != git(root, 'rev-parse', 'origin/main'):
        raise RuntimeError('Main includes unpublished commits. Push and merge them before starting.')


if __name__ == '__main__':
    try:
        prepare(Path(__file__).resolve().parents[1])
    except RuntimeError as error:
        sys.exit('Saqr source check stopped startup: ' + str(error))

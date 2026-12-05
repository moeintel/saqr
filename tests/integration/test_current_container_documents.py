"""Default-deny image context admits exact current published originals."""
from hashlib import sha256
from pathlib import Path
import shutil

from saqr.api.documentation import PUBLISHED_FILES, _published_file

ROOT = Path(__file__).parents[2]
CURRENT_ROOTS = (
    'docs/reference/fall-2026-successor-v0.10/',
    'docs/history/governance/fall-2026-successor-v0.10/',
    'docs/exports/fall-2026-successor-v0.10/',
    'docs/exports/fall-2026-architecture-r1/',
    'docs/exports/fall-2026-status-2026-12-05/',
    'docs/exports/fall-2026-status-2026-12-06/',
    'docs/exports/fall-2026-status-2026-12-06-v2/',
    'docs/history/reviews/2026-12-06-ocr-citation-prerequisites/',
    'docs/reference/fall-2026-software-status-',
)


def test_current_published_originals_have_exact_context_admissions_and_resolve(tmp_path):
    patterns = (ROOT / '.dockerignore').read_text().splitlines()
    assert patterns[0] == '*'
    current = {name: target for name, target in PUBLISHED_FILES.items() if target.startswith(CURRENT_ROOTS)}
    assert len(current) >= 20
    for target in set(current.values()):
        assert '!' + target in patterns, target
        assert not any(char in target for char in '*?[')
        for parent in Path(target).parents:
            if str(parent) != '.': assert '!' + parent.as_posix() + '/' in patterns
        destination = tmp_path / target
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / target, destination)
    for name, target in current.items():
        assert sha256(_published_file(tmp_path, name).read_bytes()).digest() == sha256((ROOT / target).read_bytes()).digest()
    for private in ('!var/', '!var/**', '!.env', '!docs/history/**'):
        assert private not in patterns
    assert {'**/.env', '**/*.db', 'var'} <= set(patterns)

"""Version labels shared by the Mini App and the startup log."""

from functools import lru_cache
from hashlib import sha256
from pathlib import Path


PRODUCTION_VERSION = 'v1.0'
STAGING_VERSION = 'v2.0'


def version(staging=False):
    return STAGING_VERSION if staging else PRODUCTION_VERSION


def label(staging=False):
    return 'Тестовая версия' if staging else 'Релизная версия'


@lru_cache(maxsize=1)
def build_id():
    """Identify the installed source, even when the host omits .git."""
    root = Path(__file__).resolve().parent
    sources = [*root.glob('*.py'), *root.glob('*.html'),
               *root.glob('config/*.json'),
               *(path for path in (root / 'assets').rglob('*') if path.is_file())]
    digest = sha256()
    for path in sorted(sources):
        digest.update(path.relative_to(root).as_posix().encode('utf-8'))
        digest.update(b'\0')
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()[:12]


def startup_line(staging=False):
    return f'RoleDuel | {label(staging)} {version(staging)} | сборка {build_id()}'

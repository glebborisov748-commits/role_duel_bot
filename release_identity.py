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


_VERSION_BAR_CSS = '''
<style>
.rd-version-bar {display:flex;align-items:center;justify-content:center;flex:none;position:relative;z-index:6;
  height:24px;box-sizing:border-box;font:600 11px/1 system-ui,sans-serif;letter-spacing:.04em;
  color:#e2d8f1;background:#16121f;border-bottom:1px solid #ad92cb36}
.rd-version-bar[data-environment="staging"] {color:#ffe776;border-bottom:0;
  background:repeating-linear-gradient(135deg,#f9cc3d 0 8px,#18150e 8px 16px)}
.rd-version-bar[data-environment="staging"] span {display:flex;align-items:center;height:100%;
  padding:0 16px;background:#18150e;white-space:nowrap}
#full {top:calc(var(--chrome-top,0px) + 24px)}
</style>
'''


def add_version_bar(html, *, staging=False, mock_ai=False):
    if not staging:
        return html
    environment = 'staging'
    caption = f'{label(staging)} {version(staging)}'
    if mock_ai:
        caption += ' · пробные ответы'
    bar = (f'<div class="rd-version-bar" data-environment="{environment}">'
           f'<span>{caption}</span></div>')
    html = html.replace('</head>', _VERSION_BAR_CSS + '</head>', 1)
    return html.replace('<div id="root">', '<div id="root">' + bar, 1)

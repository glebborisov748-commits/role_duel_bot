"""Request publication of the exact build running in the test Mini App."""

import os
import re
import subprocess
from pathlib import Path

import httpx

REPOSITORY = 'glebborisov748-commits/role_duel_bot'
WORKFLOW_URL = f'https://github.com/{REPOSITORY}/actions/workflows/promote-staging.yml'
DISPATCH_URL = f'https://api.github.com/repos/{REPOSITORY}/actions/workflows/promote-staging.yml/dispatches'


def build_revision():
    try:
        value = subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=Path(__file__).parent,
            text=True, stderr=subprocess.DEVNULL, timeout=2,
        ).strip()
    except (OSError, subprocess.SubprocessError):
        value = ''
    # git archive substitutes the exact commit via .gitattributes.
    for candidate in (value, '$Format:%H$', os.getenv('RD_BUILD_SHA', ''), os.getenv('SOURCE_COMMIT', '')):
        if re.fullmatch(r'[0-9a-f]{40}', candidate.strip()):
            return candidate.strip()
    return None


async def request_release(*, staging, actor, chief, revision):
    if not staging or actor != chief:
        raise PermissionError('Публикация доступна главному администратору в тестовом боте.')
    token = os.getenv('RD_RELEASE_TOKEN', '').strip()
    if not token or not revision or not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('Хостинг ещё не настроен для публикации.')
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            response = await client.post(
                DISPATCH_URL,
                headers={'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json'},
                json={'ref': 'main', 'inputs': {'revision': revision}},
            )
        except httpx.RequestError as exc:
            raise ValueError('GitHub не ответил. Проверь журнал публикаций перед повтором.') from exc
    if response.status_code != 204:
        raise ValueError(f'GitHub не принял публикацию ({response.status_code}). Проверь настройки хостинга.')

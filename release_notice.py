"""Deliver a private deployment notice without coupling startup to Telegram."""

import asyncio
import fcntl
import logging
from contextvars import ContextVar
from pathlib import Path

from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter

import release_identity

_log = logging.getLogger(__name__)
_authorized_message = ContextVar('deployment_notice_message', default=None)


def allows_write(chat_id, text):
    """Scope the shared test bot's only write exception to this exact call."""
    return _authorized_message.get() == (chat_id, text)


async def _send(bot, chief, text):
    authorization = _authorized_message.set((chief, text))
    try:
        for attempt in range(3):
            try:
                await bot.send_message(chief, text, request_timeout=8)
                return True
            except (TelegramBadRequest, TelegramForbiddenError) as exc:
                _log.warning('Telegram rejected deployment notice (%s)', type(exc).__name__)
                return False
            except Exception as exc:
                _log.warning('Deployment notice attempt %s failed (%s)', attempt + 1, type(exc).__name__)
                if attempt < 2:
                    wait = max(1, exc.retry_after) if isinstance(exc, TelegramRetryAfter) else (3, 10)[attempt]
                    if wait > 15:
                        return False
                    await asyncio.sleep(wait)
        return False
    finally:
        _authorized_message.reset(authorization)


async def notify(bot, *, chief, staging, revision, data_dir):
    """Send once per new running build, including the first deploy with this hook."""
    branch = 'staging' if staging else 'main'
    build = revision or release_identity.build_id()
    key = ('git:' if revision else 'build:') + build
    stamp = Path(data_dir) / f'.release-notice-{bot.id}-{branch}.txt'
    lock_path = stamp.with_suffix('.lock')
    text = (
        f'✅ Бот обновлён\n'
        f'{release_identity.label(staging)} {release_identity.version(staging)}\n'
        f'Ветка {branch}\n'
        f'{"Коммит" if revision else "Сборка"} {build[:12]}'
    )

    try:
        stamp.parent.mkdir(parents=True, exist_ok=True)
        with lock_path.open('a') as lock:
            deadline = asyncio.get_running_loop().time() + 60
            while True:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if asyncio.get_running_loop().time() >= deadline:
                        _log.warning('Timed out waiting for the %s deployment notice lock', branch)
                        return False
                    await asyncio.sleep(.25)

            try:
                if stamp.read_text(encoding='utf-8').strip() == key:
                    return False
            except FileNotFoundError:
                pass

            if not await _send(bot, chief, text):
                return False

            temporary = stamp.with_suffix('.tmp')
            temporary.write_text(key + '\n', encoding='utf-8')
            temporary.replace(stamp)
            _log.info('Deployment notice delivered for %s %s', branch, build[:12])
            return True
    except (OSError, UnicodeError) as exc:
        _log.warning('Could not update deployment notice marker for %s (%s)', branch, type(exc).__name__)
        return False

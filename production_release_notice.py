"""Deliver a private deployment notice without coupling startup to Telegram."""

import asyncio
import fcntl
import logging
from pathlib import Path

from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter

import release_identity

_log = logging.getLogger(__name__)


async def _send(bot, recipient, text):
    for attempt in range(3):
        try:
            await bot.send_message(recipient, text, request_timeout=8)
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


def recipients(settings, chief):
    """Use only the chief and privately assigned developer roles."""
    developers = set()
    for uid, entry in settings.get('staff_roles', {}).items():
        if isinstance(entry, dict) and entry.get('role') == 'developer' and uid.isascii() and uid.isdecimal():
            user_id = int(uid)
            if 0 < user_id < 10**14:
                developers.add(user_id)
    return (chief, *sorted(developers - {chief}))


async def notify(bot, *, chief, settings, data_dir):
    """Send the production notice once per recipient and build."""
    build = release_identity.build_id()
    text = (
        f'✅ Бот обновлён\n'
        f'{release_identity.label()} {release_identity.version()}\n'
        f'Ветка main\n'
        f'Сборка {build}'
    )
    for recipient in recipients(settings, chief):
        stamp = Path(data_dir) / f'.release-notice-{bot.id}-main-{recipient}.txt'
        await _notify_recipient(bot, recipient, text, build, stamp)


async def _notify_recipient(bot, recipient, text, build, stamp):
    lock_path = stamp.with_suffix('.lock')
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
                        _log.warning('Timed out waiting for the production deployment notice lock')
                        return False
                    await asyncio.sleep(.25)

            try:
                if stamp.read_text(encoding='utf-8').strip() == build:
                    return False
            except FileNotFoundError:
                pass

            if not await _send(bot, recipient, text):
                return False

            temporary = stamp.with_suffix('.tmp')
            temporary.write_text(build + '\n', encoding='utf-8')
            temporary.replace(stamp)
            _log.info('Deployment notice delivered for main %s', build)
            return True
    except (OSError, UnicodeError) as exc:
        _log.warning('Could not update deployment notice marker for main (%s)', type(exc).__name__)
        return False

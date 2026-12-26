import asyncio
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import production_release_notice as notice


class ProductionReleaseNoticeTests(unittest.IsolatedAsyncioTestCase):
    async def test_notifies_chief_and_developers_once_per_build(self):
        bot = SimpleNamespace(id=1, send_message=AsyncMock())
        settings = {'staff_roles': {
            '42': {'role': 'developer'},
            '43': {'role': 'developer'},
            '44': {'role': 'tester'},
            '45': {'role': 'support'},
            '46': {'role': None},
        }}
        with tempfile.TemporaryDirectory() as data_dir:
            kwargs = dict(chief=42, settings=settings, data_dir=data_dir)
            with patch.object(notice.release_identity, 'build_id', return_value='firstbuild01'):
                await asyncio.gather(notice.notify(bot, **kwargs), notice.notify(bot, **kwargs))
                self.assertEqual([call.args[0] for call in bot.send_message.await_args_list], [42, 43])
                self.assertEqual(bot.send_message.await_args.args[1], (
                    '✅ Бот обновлён\nРелизная версия v1.0\nВетка main\nСборка firstbuild01'
                ))
            with patch.object(notice.release_identity, 'build_id', return_value='secondbuild1'):
                await notice.notify(bot, **kwargs)
                self.assertEqual([call.args[0] for call in bot.send_message.await_args_list], [42, 43, 42, 43])

    async def test_retries_only_the_recipient_who_missed_the_build(self):
        bot = SimpleNamespace(id=1)
        send = AsyncMock(side_effect=[True, False, True])
        with tempfile.TemporaryDirectory() as data_dir, patch.object(notice, '_send', send):
            kwargs = dict(chief=42, settings={'staff_roles': {'43': {'role': 'developer'}}}, data_dir=data_dir)
            await notice.notify(bot, **kwargs)
            await notice.notify(bot, **kwargs)
        self.assertEqual([call.args[1] for call in send.await_args_list], [42, 43, 43])

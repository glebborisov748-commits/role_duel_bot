import asyncio
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from test_core import load_functions

import release_notice


class ReleaseNoticeTests(unittest.IsolatedAsyncioTestCase):
    async def test_privately_announces_new_builds_with_separate_branch_markers(self):
        send = AsyncMock()
        bot = SimpleNamespace(id=123, send_message=send)
        with tempfile.TemporaryDirectory() as data:
            async def run(revision, staging):
                return await release_notice.notify(bot, chief=42, staging=staging, revision=revision, data_dir=data)

            results = await asyncio.gather(run('a'*40, True), run('a'*40, True))
            self.assertEqual(sorted(results), [False, True])
            self.assertTrue(await run('b'*40, True))
            self.assertTrue(await run('b'*40, False))
            self.assertFalse(await run('b'*40, False))
            messages = [(call.args[0], call.args[1]) for call in send.await_args_list]
            self.assertEqual([recipient for recipient, _ in messages], [42, 42, 42])
            self.assertIn('Ветка staging', messages[0][1])
            self.assertIn('Коммит ' + 'b'*12, messages[1][1])
            self.assertIn('Ветка main', messages[2][1])

    async def test_failed_delivery_retries_and_does_not_mark_the_build(self):
        send = AsyncMock(side_effect=TimeoutError())
        bot = SimpleNamespace(id=123, send_message=send)
        with tempfile.TemporaryDirectory() as data, patch.object(release_notice.asyncio, 'sleep', AsyncMock()):
            args = dict(chief=42, staging=True, revision='a'*40, data_dir=data)
            self.assertFalse(await release_notice.notify(bot, **args))
            self.assertEqual(send.await_count, 3)
            send.side_effect = None
            self.assertTrue(await release_notice.notify(bot, **args))

    async def test_shared_test_bot_exception_is_scoped_to_the_notice(self):
        ns = {'MAIN_ADMIN_ID': 42, 'release_notice': release_notice}
        load_functions({'shared_bot_preview_guard'}, ns)
        guard = ns['shared_bot_preview_guard']
        make_request = AsyncMock()

        async def send(chat_id, text, **kwargs):
            await guard(make_request, None, SimpleNamespace(__api_method__='sendMessage', chat_id=chat_id, text=text))
            with self.assertRaises(RuntimeError):
                await guard(make_request, None, SimpleNamespace(__api_method__='sendMessage',chat_id=9,text=text))

        bot = SimpleNamespace(id=123, send_message=send)
        with tempfile.TemporaryDirectory() as data:
            self.assertTrue(await release_notice.notify(bot, chief=42, staging=True, revision=None, data_dir=data))
        delivered = make_request.await_args.args[1]
        self.assertIn('Сборка ', delivered.text)
        with self.assertRaises(RuntimeError):
            await guard(make_request, None, delivered)
        make_request.assert_awaited_once()

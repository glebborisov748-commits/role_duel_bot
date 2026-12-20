import os
import unittest
from unittest.mock import AsyncMock, patch

import httpx

import release_control


class ReleaseControlTests(unittest.IsolatedAsyncioTestCase):
    async def test_only_chief_on_staging_can_dispatch(self):
        with patch.object(release_control.httpx, 'AsyncClient') as client:
            for staging, actor in ((False, 1), (True, 2)):
                with self.assertRaises(PermissionError):
                    await release_control.request_release(staging=staging, actor=actor, chief=1, revision='a'*40)
            client.assert_not_called()

    async def test_dispatch_pins_the_running_revision(self):
        post = AsyncMock(return_value=httpx.Response(204))
        with patch.dict(os.environ, {'RD_RELEASE_TOKEN': 'test-only'}), patch.object(release_control.httpx, 'AsyncClient') as client:
            client.return_value.__aenter__.return_value.post = post
            await release_control.request_release(staging=True, actor=1, chief=1, revision='b'*40)
            self.assertEqual(post.await_args.kwargs['json'], {'ref': 'main', 'inputs': {'revision': 'b'*40}})
            with self.assertRaises(ValueError):
                await release_control.request_release(staging=True, actor=1, chief=1, revision='staging')
            self.assertEqual(post.await_count, 1)

    async def test_unconfigured_release_never_uses_network(self):
        with patch.dict(os.environ, {'RD_RELEASE_TOKEN': ''}), patch.object(release_control.httpx, 'AsyncClient') as client:
            with self.assertRaises(ValueError):
                await release_control.request_release(staging=True, actor=1, chief=1, revision='c'*40)
            client.assert_not_called()

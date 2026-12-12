"""Owners and admins count as subscribers, including verified admin-list fallback."""
import os
import re
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from urllib.parse import urlparse
from aiogram.exceptions import TelegramBadRequest
from test_core import load_functions


class ChannelMembershipTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.bot = SimpleNamespace(get_chat_member=AsyncMock(), get_chat_administrators=AsyncMock())
        self.ns = dict(os=os, re=re, urlparse=urlparse, CHANNEL_URL='https://t.me/duel_dev_channel',
                       bot=self.bot, TelegramBadRequest=TelegramBadRequest)
        load_functions({'channel_chat_id', 'channel_membership'}, self.ns)

    def test_channel_formats(self):
        for value, expected in [('-1001234567890', -1001234567890), ('@example_channel', '@example_channel'),
                                ('https://t.me/example_channel', '@example_channel'),
                                ('', '@duel_dev_channel')]:
            with patch.dict(os.environ, CHANNEL_CHAT_ID=value):
                self.assertEqual(self.ns['channel_chat_id'](), expected)
        with patch.dict(os.environ, CHANNEL_CHAT_ID='https://t.me/+private_invitation'):
            with self.assertRaises(ValueError):
                self.ns['channel_chat_id']()

    async def test_supported_members_and_nonmembers(self):
        for status, is_member, expected in [('creator', False, True), ('administrator', False, True),
                                             ('member', False, True), ('restricted', True, True),
                                             ('restricted', False, False), ('left', False, False),
                                             ('kicked', False, False)]:
            self.bot.get_chat_member.return_value = SimpleNamespace(status=status, is_member=is_member)
            self.assertEqual(await self.ns['channel_membership']('@example_channel', 7), expected)

    async def test_bad_lookup_can_confirm_only_an_actual_admin(self):
        self.bot.get_chat_member.side_effect = TelegramBadRequest(method='getChatMember', message='user not found')
        self.bot.get_chat_administrators.return_value = [SimpleNamespace(user=SimpleNamespace(id=7))]
        self.bot.get_chat = AsyncMock(return_value=SimpleNamespace(id=-100123))
        self.assertTrue(await self.ns['channel_membership']('@example_channel', 7))
        with self.assertRaises(TelegramBadRequest):
            await self.ns['channel_membership']('@example_channel', 8)

    async def test_network_failure_is_not_membership(self):
        self.bot.get_chat_member.side_effect = RuntimeError('network')
        with self.assertRaises(RuntimeError):
            await self.ns['channel_membership']('@example_channel', 7)
        self.bot.get_chat_administrators.assert_not_awaited()

import unittest
import staff_access
from types import SimpleNamespace
from unittest.mock import AsyncMock
from test_core import load_functions


class StaffAccessTests(unittest.TestCase):
    def test_only_chief_can_grant_or_escalate(self):
        settings = {}
        staff_access.assign(settings, 1, 1, 22, 'tester')
        self.assertTrue(staff_access.can(settings, 22, 1, 'preview'))
        self.assertTrue(staff_access.can(settings, 22, 1, 'dev_chat'))
        self.assertTrue(staff_access.can(settings, 1, 1, 'dev_chat'))
        self.assertFalse(staff_access.can(settings, 22, 1, 'manage'))
        with self.assertRaises(PermissionError):
            staff_access.assign(settings, 22, 1, 22, 'developer')
        with self.assertRaises(ValueError):
            staff_access.assign(settings, 1, 1, 1, 'none')
        staff_access.assign(settings, 1, 1, 22, 'none')
        self.assertFalse(staff_access.can(settings, 22, 1, 'preview'))
        self.assertFalse(staff_access.can(settings, 22, 1, 'dev_chat'))

    def test_partial_maintenance_is_section_scoped(self):
        settings = {}
        staff_access.configure(settings, 1, 1, 'partial', ['work', 'games', 'wardrobe'], 'Обновление')
        self.assertTrue(staff_access.section_open(settings, 2, 1, 'chat'))
        self.assertTrue(staff_access.section_open(settings, 2, 1, 'profile'))
        self.assertFalse(staff_access.section_open(settings, 2, 1, 'games'))
        staff_access.assign(settings, 1, 1, 2, 'tester')
        self.assertTrue(staff_access.section_open(settings, 2, 1, 'games'))
        self.assertFalse(settings['maintenance_mode'])
        with self.assertRaises(PermissionError):
            staff_access.configure(settings, 2, 1, 'off', [])
        staff_access.configure(settings, 1, 1, 'full', [], 'Проверка')
        self.assertTrue(settings['maintenance_mode'])
        staff_access.configure(settings, 1, 1, 'off', [])
        self.assertEqual(staff_access.service(settings)['mode'], 'off')

    def test_support_cannot_change_release_and_revoke_is_immediate(self):
        settings = {}
        staff_access.assign(settings, 1, 1, 3, 'support')
        self.assertTrue(staff_access.can(settings, 3, 1, 'support'))
        self.assertFalse(staff_access.can(settings, 3, 1, 'preview'))
        self.assertFalse(staff_access.can(settings, 3, 1, 'dev_chat'))
        staff_access.assign(settings, 1, 1, 3, 'none')
        self.assertFalse(staff_access.can(settings, 3, 1, 'support'))


class BotMaintenanceTests(unittest.IsolatedAsyncioTestCase):
    async def test_full_blocks_messages_and_callbacks_except_chief_and_paid_receipts(self):
        ns = dict(MAIN_ADMIN_ID=1, maintenance_mode=True, user_data={'__settings__':{}})
        load_functions({'service_access_middleware'}, ns)
        handler = AsyncMock()
        message = SimpleNamespace(from_user=SimpleNamespace(id=2), text='/start', successful_payment=None, answer=AsyncMock())
        event = SimpleNamespace(message=message, callback_query=None)
        await ns['service_access_middleware'](handler,event,{})
        handler.assert_not_awaited()
        message.answer.assert_awaited_once()
        message.from_user.id=1
        await ns['service_access_middleware'](handler,event,{})
        handler.assert_awaited_once()
        handler.reset_mock();message.from_user.id=2;message.successful_payment=object()
        await ns['service_access_middleware'](handler,event,{})
        handler.assert_awaited_once()

    async def test_partial_keeps_chat_and_testers_but_blocks_regular_game_commands(self):
        ns=dict(MAIN_ADMIN_ID=1,maintenance_mode=False,user_data={'__settings__':{'maintenance_sections':['games']}})
        load_functions({'service_access_middleware'},ns)
        handler=AsyncMock()
        message=SimpleNamespace(from_user=SimpleNamespace(id=2),text='/games',successful_payment=None,answer=AsyncMock())
        event=SimpleNamespace(message=message,callback_query=None)
        await ns['service_access_middleware'](handler,event,{})
        handler.assert_not_awaited()
        message.text='Привет'
        await ns['service_access_middleware'](handler,event,{})
        handler.assert_awaited_once()
        handler.reset_mock();message.text='/games'
        staff_access.assign(ns['user_data']['__settings__'],1,1,2,'tester')
        await ns['service_access_middleware'](handler,event,{})
        handler.assert_awaited_once()


class StagingMembershipTests(unittest.TestCase):
    def test_staging_requires_an_owner_assigned_developer_or_moderator(self):
        settings = {'staff_roles': {'7': {'role': 'developer', 'assigned_by': 8}}}
        self.assertTrue(staff_access.staging_member(settings, 1, 1))
        for uid, role in enumerate(staff_access.ROLES, 2):
            staff_access.assign(settings, 1, 1, uid, role)
            self.assertEqual(staff_access.staging_member(settings, uid, 1),
                             role in ('developer', 'moderator'))
        self.assertFalse(staff_access.staging_member(settings, 7, 1))
        staff_access.assign(settings, 1, 1, 3, 'none')
        self.assertFalse(staff_access.staging_member(settings, 3, 1))

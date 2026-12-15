"""Exercise destructive operations only against disposable, in-memory accounts."""
import json
import os
import tempfile
import time
import unittest
from datetime import datetime
from pathlib import Path

from test_core import load_functions


class StaffProgress(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.users = {str(uid): dict(personality_ready=True, history=['test'], bucks=10,
                                     subscription=dict(active=True)) for uid in (1, 2, 3)}
        self.users['__settings__'] = dict(staff_roles={'2': dict(role='developer')})
        scope = dict(DATA_DIR=directory.name, user_data=self.users, MAIN_ADMIN_ID=1,
                     ENERGY_MAX=150, LEVEL_XP_THRESHOLD={5: 450}, os=os, json=json,
                     time=time, datetime=datetime)
        self.action = load_functions(['staff_account_action', 'clear_staff_character',
                                      'staff_backup', 'staff_busy'], scope)['staff_account_action']

    def test_developer_can_only_sleep_own_character(self):
        for uid, target, op in [(2, '3', 'sleep'), (3, 'self', 'sleep'), (2, 'self', 'level'),
                                (2, 'self', 'all_characters')]:
            with self.assertRaises(PermissionError):
                self.action(uid, dict(operation=op, target=target, amount=5))
        self.action(2, dict(operation='sleep', target='self'))
        self.assertTrue(self.users['2']['sleep_until'])

    def test_one_account(self):
        self.action(1, dict(operation='level', target='3', amount=5))
        self.assertEqual(self.users['3']['xp'], 450)
        with self.assertRaises(ValueError):
            self.action(1, dict(operation='account', target='3', confirmation='account:2'))
        self.action(1, dict(operation='subscription', target='3', confirmation='subscription:3'))
        self.assertFalse(self.users['3']['subscription']['active'])
        self.assertTrue(self.users['2']['subscription']['active'])
        self.assertEqual(self.users['3']['history'], ['test'])

    def test_bulk_requires_confirmation_and_idle_accounts(self):
        body = dict(operation='all_characters')
        with self.assertRaises(ValueError):
            self.action(1, body)
        body['confirmation'] = 'СБРОСИТЬ ВСЕХ ПЕРСОНАЖЕЙ'
        self.users['3']['app_pending'] = 'busy'
        with self.assertRaises(ValueError):
            self.action(1, body)
        self.assertTrue(self.users['1']['personality_ready'])
        del self.users['3']['app_pending']
        self.action(1, body)
        backup, = self.root.glob('before_reset_*.json')
        self.assertFalse(backup.stat().st_mode & 0o077)
        self.assertEqual(json.loads(backup.read_text())['2']['history'], ['test'])
        for uid in ('1', '2', '3'):
            self.assertEqual(self.users[uid]['history'], [])
            self.assertTrue(self.users[uid]['subscription']['active'])
            self.assertEqual(self.users[uid]['bucks'], 10)

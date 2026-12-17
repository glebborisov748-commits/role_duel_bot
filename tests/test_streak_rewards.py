from datetime import date, timedelta
import asyncio
import unittest
from types import SimpleNamespace
import winter_event
from test_core import load_functions


class TestStreakRewards(unittest.TestCase):
    def setUp(self):
        self.day = date(2026, 12, 16)
        self.user = {}
        self.scope = load_functions(
            ['update_chat_streak', 'streak_snapshot', 'streak_bucks', 'streak_reward'],
            dict(local_today=lambda: self.day, timedelta=timedelta)
        )

    def test_calendar_matches_automatic_awards(self):
        send = self.scope['update_chat_streak']
        for day in range(1, 41):
            before = self.user.get('bucks', 0)
            self.assertTrue(send(self.user))
            self.assertFalse(send(self.user))
            state = self.scope['streak_snapshot'](self.user)
            self.assertEqual(state['current'], day)
            today = next((m for m in state['milestones'] if m['day'] == day), None)
            if day == 1 or day % 5 == 0:
                self.assertTrue(today['claimed'])
                self.assertEqual(self.user['bucks'] - before, today['bucks'])
            else:
                self.assertEqual(self.user['bucks'], before)
            self.day += timedelta(days=1)

    def test_gap_resets_days_but_does_not_repeat_rewards(self):
        send = self.scope['update_chat_streak']
        send(self.user)
        self.day += timedelta(days=2)
        self.assertEqual(self.scope['streak_snapshot'](self.user)['current'], 0)
        send(self.user)
        self.assertEqual(self.user['chat_streak_current'], 1)
        self.assertEqual(self.user['bucks'], 50)

    def test_day_25_matches_receipt_and_cannot_be_farmed(self):
        send = self.scope['update_chat_streak']
        for _ in range(24):
            send(self.user)
            self.day += timedelta(days=1)
        before = self.user.copy()
        send(self.user)
        reward = self.user['chat_streak_receipts']['25']
        self.assertEqual(reward, dict(bucks=1000, photos=1, energizers=1))
        for field in ('photo_credits', 'energizers', 'defib_stock', 'bucks'):
            key = 'photos' if field == 'photo_credits' else field
            self.assertEqual(self.user.get(field,0)-before.get(field,0), reward.get(key,0))
        self.assertNotIn('intim_scenes', self.user)
        self.day += timedelta(days=3)
        balances = [self.user.get(k,0) for k in ('photo_credits','energizers','defib_stock','bucks')]
        for _ in range(25):
            send(self.user)
            self.day += timedelta(days=1)
        self.assertEqual([self.user.get(k,0) for k in ('photo_credits','energizers','defib_stock','bucks')], balances)

    def test_historical_claim_does_not_show_new_bonus(self):
        self.user['chat_streak_milestones'] = {'25':'2026-10-25'}
        items = self.scope['streak_snapshot'](self.user)['milestones']
        self.assertEqual(next(m for m in items if m['day']==25), dict(day=25, claimed=True, bucks=1000))

    def test_receipt_shows_ticket_replacement(self):
        self.user['travel_tickets'] = {'cinema': 1}
        async def request(_):
            return 1, self.user, {'day': 7}, None
        scope = load_functions(['api_app_winter_handler'], dict(
            _app_request=request, _app_reply=lambda user, ok, error: {'ok':ok},
            winter_event=winter_event, local_today=lambda: date(2026, 12, 19),
            serialize_app_state=lambda user: {}, save_data=lambda data: None,
            web=SimpleNamespace(json_response=lambda data: data)
        ))
        claim = scope['api_app_winter_handler']
        result = asyncio.run(claim(None))
        self.assertEqual(result['delivered'], [('bucks', self.user['bucks'])])
        self.assertFalse(asyncio.run(claim(None))['ok'])

    def test_returning_user_can_see_next_unclaimed_reward(self):
        self.user['chat_streak_milestones'] = {str(d): '2026-10-01' for d in [1, *range(5, 41, 5)]}
        rewards = self.scope['streak_snapshot'](self.user)['milestones']
        self.assertEqual(next(r['day'] for r in rewards if not r['claimed']), 45)

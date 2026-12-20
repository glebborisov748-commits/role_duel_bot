from datetime import date, timedelta
from unittest import TestCase
import plan_economy
import photo_wallet
import model_routing
import photo_generation
from test_core import load_functions, literal


class Rewards(TestCase):
    def test_skip_complete_twice(self):
        scope = {k: literal(k) for k in ('TOUR_REWARD','TOUR_CHECKPOINTS')}
        load_functions({'tutorial_progress'}, scope)
        advance = scope['tutorial_progress']
        user = {'bucks':15}
        for event in ('complete','start','activities','skip','gifts','profile','complete'):
            self.assertEqual(advance(user,event),0)
        self.assertEqual(user['bucks'],15)
        for event in scope['TOUR_CHECKPOINTS']:
            advance(user,event)
        self.assertEqual(user['bucks'],15)
        self.assertTrue(user['tour_reward_claimed'])
        for event in ('complete', *scope['TOUR_CHECKPOINTS']):
            self.assertEqual(advance(user,event),0)
        self.assertEqual(user['bucks'],15)

    def test_daily_drinks_upgrade_and_reactivation(self):
        today = date(2026,12,16)
        scope = dict(local_today=lambda:today, get_subscription_level=lambda u:u['tier'],
                     _maybe_escalate_illness=lambda u:None,
                     FREE_INTIM_FIELD={'elite':'e','pro':'p'}, FREE_INTIM_SCENES={'elite':0,'pro':0},
                     ENERGIZERS_DAILY_STIPEND=literal('ENERGIZERS_DAILY_STIPEND'))
        load_functions({'_reset_daily_quota_if_needed'},scope)
        grant = scope['_reset_daily_quota_if_needed']
        user={'tier':'pro','energizers':352}
        grant(user)
        self.assertEqual(user['energizers'],354)
        for tier in ('pro','elite','elite'):
            user.update(last_daily_reset=None,tier=tier)
            grant(user)
        self.assertEqual(user['energizers'],357)
        today += timedelta(days=1)
        grant(user)
        grant(user)
        self.assertEqual(user['energizers'],362)

    def test_photo_conversion_and_reservation(self):
        user={'photo_wallet_version':1,'photo_credits':4}
        self.assertEqual(photo_wallet.snapshot(user)['credits'],8)
        photo_wallet.reserve(user,'portrait')
        self.assertEqual(photo_wallet.snapshot(user)['credits'],6)
        for tier in (None,'standard','pro','super_pro','elite'):
            for world in ('realism','anime'):
                payload = photo_generation.image_payload('winter jacket',world=world,level=tier)
                self.assertEqual((payload['imageCount'],payload['resolution']),(1,'1K'))

    def test_model_budget(self):
        user={}
        self.assertEqual(model_routing.tier_model({},'elite'),'grok-4.5')
        self.assertEqual(model_routing.tier_model({},'standard'),model_routing.tier_model({},None))
        self.assertEqual([plan_economy.reserve_premium_turn(user,'super_pro','day') for _ in range(9)],
                         [True]*8+[False])
        self.assertEqual([plan_economy.reserve_premium_turn(user,'elite','day') for _ in range(3)],
                         [True, True, False])
        self.assertFalse(plan_economy.reserve_premium_turn(user,'super_pro','day'))
        self.assertTrue(plan_economy.reserve_premium_turn(user,'super_pro','tomorrow'))
        elite={}
        self.assertEqual([plan_economy.reserve_premium_turn(elite,'elite','day') for _ in range(11)],
                         [True]*10+[False])

    def test_tier_routes_with_legacy_main(self):
        settings={model_routing.KEY: {'ai':'deepseek-v4-pro'}}
        for tier, chat, real, anime in [
            ('standard','deepseek-v4.1-flash','image-gpt-v3-generate','animake-v1.1'),
            ('pro','deepseek-v4.1-flash','nano-banana-2-generate','nano-banana-2-generate'),
            ('super_pro','grok-4.5','openai-gpt-image-2-generate','nano-banana-2-generate'),
            ('elite','grok-4.5','openai-gpt-image-2-generate','openai-gpt-image-2-generate')]:
            self.assertEqual(model_routing.tier_model(settings,tier),chat)
            for world, expected in [('realism',real),('anime',anime)]:
                payload=photo_generation.image_payload('shirt',world=world,level=tier)
                self.assertEqual(payload['modelId'], expected)
        settings[model_routing.KEY]['free']='same'
        self.assertEqual(model_routing.tier_model(settings,None),'deepseek-v4-pro')

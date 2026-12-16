from datetime import datetime, timedelta
from unittest import TestCase

import compliance_guard
import photo_generation
import photo_wallet
import scene_photos


def account(world):
    return {'world':world, 'photo_wallet_version':1, 'photo_trial_granted':True, 'photo_credits':1}


class PhotoCredits(TestCase):
    def test_credit_charge_on_delivery_and_no_charge_on_retry(self):
        for world, cost in [('anime',1),('realism',2)]:
            user=account(world)
            self.assertEqual(photo_wallet.snapshot(user)['credits'],2)
            self.assertTrue(photo_wallet.hold(user,'chat'))
            self.assertFalse(photo_wallet.hold(user,'chat'))
            self.assertEqual(photo_wallet.snapshot(user)['credits'],2)
            self.assertEqual(photo_wallet.available(user),2-cost)
            self.assertTrue(photo_wallet.finish(user,'chat',refund=True))
            self.assertEqual(photo_wallet.available(user),2)
            self.assertTrue(photo_wallet.hold(user,'chat'))
            self.assertTrue(photo_wallet.finish(user,'chat'))
            self.assertFalse(photo_wallet.finish(user,'chat'))
            self.assertEqual(photo_wallet.available(user),2-cost)

    def test_consumes_expiring_credits_first(self):
        user=account('anime')
        expiry=(datetime.now()+timedelta(days=1)).isoformat()
        photo_wallet.grant(user,1,expiry)
        self.assertTrue(photo_wallet.hold(user,'chat'))
        photo_wallet.finish(user,'chat')
        self.assertEqual(user['photo_credits'],1)
        self.assertEqual(user['photo_grants'][0]['remaining'],0.5)

    def test_negative_prompt_and_json_choices(self):
        chosen=compliance_guard.image_exclusions('текст, размытость, текст')
        payload=photo_generation.image_payload('an adult in a shirt', exclusions=chosen+['untrusted'])
        self.assertEqual(payload['resolution'],'1K')
        self.assertIn('overlaid text, blurry image',payload['prompt'])
        self.assertNotIn('untrusted',payload['prompt'])
        self.assertTrue(compliance_guard.valid_choices({'outfit':'casual'},scene_photos.PLAN_FIELDS))
        self.assertFalse(compliance_guard.valid_choices({'outfit':'nude'},scene_photos.PLAN_FIELDS))
        self.assertFalse(compliance_guard.valid_choices({'pose':[]},scene_photos.PLAN_FIELDS))
        plan=scene_photos.plan('{"outfit":"dress","stage":"3","style":"real"}',level=1,world='anime',gender='male')
        self.assertEqual([plan[key] for key in ('outfit','stage','style','gender')],['casual','0','anime','male'])

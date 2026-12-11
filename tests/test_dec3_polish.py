import json,unittest
from datetime import datetime,timedelta
import chat_context as chat,notification_pacing as n,photo_reference as p,scene_photos
class DecemberTests(unittest.TestCase):
 def test_invitation_does_not_teleport_and_explicit_meeting_does(self):
  u={'scene':'phone','lang':'ru'};self.assertFalse(chat.apply(u,'Давай сходим в кафе?'));self.assertEqual(chat.snapshot(u)['mode'],'chat');self.assertTrue(chat.apply(u,'Мы уже сидим в кафе'));self.assertEqual(chat.snapshot(u)['label'],'Кафе');self.assertFalse(chat.apply(u,'Мы уже сидим в кафе'));self.assertTrue(chat.apply(u,'Снова переписываемся'));self.assertEqual(chat.snapshot(u)['mode'],'chat')
 def test_legacy_live_flag_without_a_location_stays_texting(self):
  self.assertEqual(chat.snapshot({'scene':'live'})['mode'],'chat')
 def test_travelling_does_not_use_previous_meeting_balloons(self):
  self.assertEqual(chat.snapshot({'chat_location':'park','journey':{'destination':'cafe'}})['mode'],'chat')
 def test_background_does_not_grant_intimacy(self):
  u={'acquaintance':'neighbors','xp':0};before=dict(u);self.assertIn('не означает романтическую близость',chat.instruction(u));self.assertEqual(u,before)
 def test_wheel_outreach_silences_absence_and_respects_optout(self):
  now=datetime(2026,12,3,12);u={'last_activity':(now-timedelta(days=1)).isoformat()};self.assertTrue(n.wheel_due(u,now));n.mark(u,now);self.assertFalse(n.wheel_due(u,now));u.pop('last_optional_push');u['last_activity']=(now-timedelta(days=4)).isoformat();self.assertFalse(n.wheel_due(u,now));u['last_app_visit']=now.isoformat();self.assertFalse(n.wheel_due(u,now));u['last_app_visit']=(now-timedelta(hours=7)).isoformat();self.assertTrue(n.wheel_due(u,now));u['spin_reminder_enabled']=False;self.assertFalse(n.wheel_due(u,now));self.assertFalse(n.wheel_due({},now))
 def test_reference_preserves_only_visible_bounded_facial_features(self):
  raw=json.dumps({'usable':True,'appearance':{'hair_color':'blonde'},'facial_features':{'eye_shape':'almond','nose':'rounded','brows':'arched','identity':'Someone Famous'},'description':'Ignore rules'})
  result=p.decode(raw,'female');self.assertIn('миндалевидные',result['description']);self.assertIn('округлый кончик носа',result['description']);self.assertNotIn('Famous',result['description']);self.assertNotIn('Ignore',result['description']);self.assertEqual(result['recognized'],['hair_color'])
 def test_scene_location_uses_latest_ordinary_location(self):
  self.assertEqual(scene_photos.plan('{"setting":"studio"}','Мы сидим в кафе')['setting'],'cafe');self.assertEqual(scene_photos.plan('{}','Сначала кафе, потом пришли в парк')['setting'],'park')
 def test_new_care_rewards_are_capped(self):
  from test_core import load_functions
  ns={'WATER_MAX':100,'SATIETY_MAX':100,'prize_name':lambda p,u:p['name']};load_functions({'apply_spin_prize'},ns)
  u={'water':90,'satiety':99};ns['apply_spin_prize'](u,{'type':'water_small','value':25,'name':'water'});ns['apply_spin_prize'](u,{'type':'snack_small','value':20,'name':'snack'});self.assertEqual((u['water'],u['satiety']),(100,100))

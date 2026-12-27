import copy,json,time,unittest
from datetime import datetime,timedelta
from unittest.mock import patch
import journeys as j,chat_context,companion_initiative as c

def user(text='Пойдём в кафе?'):
 return {'lang':'ru','scene':'phone','bucks':100,'photo_credits':2,'history':[{'id':'a1','role':'assistant','content':text}]}
class JourneyTests(unittest.TestCase):
 def test_no_proposal_from_description_or_negative_invitation(self):
  for text in ('Мы были в кафе вчера.','Не поедем в Париж.','Хорошего дня!','Он сказал «доброе утро» и «доброй ночи».'):
   self.assertIsNone(j.actions(user(text)))
 def test_cost_and_duration_visible_without_starting(self):
  u=user('Давай встретимся: в музее или в парке?');before=copy.deepcopy(u);offer=j.actions(u);self.assertEqual({d['key'] for d in offer['destinations']},{'museum','park'});self.assertTrue(all(d['seconds']>0 for d in offer['destinations']));self.assertEqual(u,before)
 def test_generic_question_has_four_dynamic_options(self):
  offer=j.actions(user('Что предпочитаешь: чай, кофе, сок или какао?'));self.assertEqual(offer['choices'],['чай','кофе','сок','какао'])
 def test_trip_is_durable_and_arrives_once_without_spending(self):
  u=user();offer=j.actions(u);j.choose(u,offer['id'],'now','cafe',now=1000);self.assertFalse(j.advance(u,1059));self.assertNotIn('chat_location',u);u=json.loads(json.dumps(u));self.assertTrue(j.advance(u,1060));self.assertEqual(u['chat_location'],'cafe');self.assertFalse(j.advance(u,1061));self.assertEqual(len(u['app_notices']),1);self.assertEqual((u['bucks'],u['photo_credits']),(100,2))
 def test_later_and_resume_survive_a_changed_conversation(self):
  u=user();offer=j.actions(u);j.choose(u,offer['id'],'later','cafe',1000);self.assertIsNone(j.actions(u));self.assertIsNone(j.snapshot(u,1000)['active']);u['history'].append({'role':'user','content':'Обсудим другое'});j.choose(u,offer['id'],'resume',now=2000);trip=u['journey'];self.assertEqual(trip['ends_at'],2060)
  j.choose(u,trip['id'],'cancel',now=2001);self.assertNotIn('journey',u);self.assertEqual(u['journey_deferred']['destination'],'cafe')
 def test_replay_stale_offer_and_injected_destination_rejected(self):
  u=user();offer=j.actions(u)
  with self.assertRaises(ValueError):j.choose(u,offer['id'],'now','paris',1000)
  self.assertNotIn('journey',u);u['history'].append({'id':'a2','role':'assistant','content':'Пойдём в музей?'})
  with self.assertRaises(ValueError):j.choose(u,offer['id'],'now','cafe',1000)
  u['bucks']=j.TICKET_PRICES['museum']+20;j.buy_ticket(u,'museum');current=j.actions(u);j.choose(u,current['id'],'now','museum',1000)
  with self.assertRaises(ValueError):j.choose(u,current['id'],'now','museum',1001)
 def test_text_cannot_teleport_during_trip(self):
  u=user();j.choose(u,j.actions(u)['id'],'now','cafe',1000)
  with patch('journeys.time.time',return_value=1001):self.assertFalse(chat_context.apply(u,'Мы уже сидим в кафе'))
  self.assertNotIn('chat_location',u)
 def test_background_catalog_complete_and_paris_takes_longer(self):
  from pathlib import Path
  self.assertGreater(j.DESTINATIONS['paris'][1],j.DESTINATIONS['cafe'][1])
  assets = Path(__file__).resolve().parents[1] / 'assets'
  for place in j.destination_catalog(user()):
   self.assertTrue((assets / Path(place['background']).name).is_file(), place['key'])

 def test_new_places_are_bookable_without_changing_existing_ticket_prices(self):
  for key in j.EXTRA_PLACES.keys() - j.RETIRED_PLACES:
   with self.subTest(key=key):
    u = user()
    ticket_price = {'zoo':650, 'aquarium':750}.get(key, 0)
    if ticket_price:
     u['bucks'] = ticket_price + 25
    starting_balance = u['bucks']
    if ticket_price:
     with self.assertRaisesRegex(ValueError, 'купи билет'):
      j.choose(u,'catalog','catalog',key,1000)
     j.buy_ticket(u,key)
    self.assertEqual(j.choose(u,'catalog','catalog',key,1000),'started')
    arrival = 1000 + j.DESTINATIONS[key][1]
    self.assertTrue(j.advance(u,arrival))
    self.assertEqual(chat_context.snapshot(u)['location'],key)
    self.assertEqual(chat_context.snapshot(u)['background'],j.background(key))
    self.assertEqual(chat_context.generation_scene(u)['privacy'],j.privacy(key))
    self.assertEqual(u['bucks'],starting_balance-ticket_price)
    if ticket_price:
     self.assertFalse(u['travel_tickets'])
    self.assertTrue(j.advance(u,u['meeting_until']))
    self.assertEqual(u['journey']['destination'],'home')
 def test_retired_place_finishes_an_existing_trip(self):
  u = user()
  self.assertNotIn('pier', {place['key'] for place in j.destination_catalog(u)})
  with self.assertRaises(ValueError):
   j.choose(u,'catalog','catalog','pier',1000)
  u['journey'] = {'id':'old-trip','destination':'pier','ends_at':1200}
  self.assertTrue(j.advance(u,1200))
  self.assertEqual(u['chat_location'],'pier')

 def test_featured_visits_add_twice_the_mood_once_per_place_per_day(self):
  u = user()
  when = 1000000
  featured = j.featured_place(j.place_day(when))
  j.boost_visit_mood(u,featured,when)
  self.assertEqual(u['mood'],2)
  j.boost_visit_mood(u,featured,when+60)
  self.assertEqual(u['mood'],2)
  j.boost_visit_mood(u,'street',when)
  self.assertEqual(u['mood'],3)
  j.boost_visit_mood(u,'street',when+86400)
  self.assertEqual(u['mood'],4)

 def test_catalog_paris_uses_exactly_one_ticket_and_cancellation_returns_it(self):
  u=user('Париж пока только мечта.');u['bucks']=j.TICKET_PRICES['paris']+800
  with self.assertRaises(ValueError):j.choose(u,'catalog','catalog','paris',1000)
  self.assertFalse(chat_context.apply(u,'Мы уже приехали в Париж'))
  j.buy_ticket(u,'paris')
  self.assertEqual(u['bucks'],800)
  with self.assertRaises(ValueError):j.buy_ticket(u,'paris')
  j.choose(u,'catalog','catalog','paris',1000)
  self.assertFalse(j.location(u,'paris')['has_ticket'])
  self.assertEqual(u['journey']['ends_at'],1900)
  with self.assertRaises(ValueError):j.buy_ticket(u,'paris')
  j.choose(u,u['journey']['id'],'cancel',now=1100)
  self.assertTrue(j.location(u,'paris')['has_ticket'])
  j.choose(u,u['journey_deferred']['id'],'resume',now=1200)
  self.assertTrue(j.advance(u,2100))
  self.assertEqual(u['chat_location'],'paris')
  self.assertFalse(j.location(u,'paris')['has_ticket'])
  self.assertEqual(u['bucks'],800)
class InitiativeTests(unittest.TestCase):
 def make(self):return {'history':[{'role':'user','content':'Завтра иду в музей'}],'last_activity':(datetime.now()-timedelta(hours=7)).isoformat()}
 def test_success_only_marks_one_daily_send(self):
  u=self.make();local=datetime.now().replace(hour=12);self.assertTrue(c.due(u,local));token,sig=c.begin(u);self.assertFalse(c.due(u,local));self.assertTrue(c.current(u,token,sig));c.finish(u,token,sig,sent=True);self.assertFalse(c.due(u,local));self.assertEqual(u['initiative_count'],1)
 def test_skip_not_success_and_new_reply_invalidates_old_generation(self):
  u=self.make();token,sig=c.begin(u);c.finish(u,token,sig,skip=True);self.assertNotIn('initiative_sent_at',u);self.assertFalse(c.due(u,datetime.now().replace(hour=12)));token,sig=c.begin(u);u['history'].append({'role':'user','content':'Я уже вернулся'});self.assertFalse(c.current(u,token,sig))
 def test_metadata_does_not_change_context_signature_and_optout_wins(self):
  u=self.make();before=c.signature(u);u['history'][0]['id']='generated-id';self.assertEqual(before,c.signature(u));u['initiative_enabled']=False;self.assertFalse(c.due(u,datetime.now().replace(hour=12)))

 def test_beach_and_theater_require_ticket_and_restore_it_on_cancel(self):
  for destination in ('beach','theater'):
   with self.subTest(destination=destination):
    u=user();u['bucks']=j.TICKET_PRICES[destination]+100
    with self.assertRaises(ValueError):j.choose(u,'catalog','catalog',destination,now=1000)
    j.buy_ticket(u,destination);self.assertEqual(u['bucks'],100)
    j.choose(u,'catalog','catalog',destination,now=1000)
    self.assertFalse(j.advance(u,1001));self.assertNotIn('chat_location',u)
    j.choose(u,u['journey']['id'],'cancel',now=1001)
    self.assertEqual(u['travel_tickets'][destination],1);self.assertEqual(u['bucks'],100)
    j.choose(u,u['journey_deferred']['id'],'resume',now=1002)
    self.assertTrue(j.advance(u,1002+j.DESTINATIONS[destination][1]))
    self.assertEqual(u['chat_location'],destination);self.assertFalse(j.location(u,destination)['has_ticket'])

class TravelContextTests(unittest.TestCase):
 def test_transport_and_route_are_consistent(self):
  for destination, transport, wording in [('restaurant','street','по улице'),('museum','car','в машине'),('paris','plane','в самолёте')]:
   with self.subTest(destination=destination):
    u=user()
    u['travel_tickets']={destination:1}
    j.choose(u,'catalog','catalog',destination,1000)
    self.assertEqual(j.snapshot(u,1001)['active']['transport'],transport)
    self.assertIn(wording,j.instruction(u,1001))
    self.assertIn(j.TRAVEL_TO[destination][0],j.instruction(u,1001))
 def test_existing_meeting_gets_one_stable_deadline(self):
  u=dict(user(),chat_location='cafe')
  self.assertTrue(j.advance(u,100))
  end=100+j.STAY_SECONDS['cafe']
  self.assertEqual(u['meeting_until'],end)
  self.assertFalse(j.advance(u,end-1))
  self.assertTrue(j.advance(u,end))
  self.assertEqual(u['journey']['destination'],'home')
 def test_text_meeting_cannot_inherit_previous_deadline(self):
  u=dict(user(),chat_location='park',meeting_until=101)
  with patch('journeys.time.time',return_value=100):
   self.assertTrue(chat_context.apply(u,'Мы уже сидим в кафе'))
   self.assertEqual(u['meeting_until'],100+j.STAY_SECONDS['cafe'])

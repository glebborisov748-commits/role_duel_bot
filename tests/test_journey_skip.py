import unittest
import journeys


class JourneySkipTests(unittest.TestCase):
    def trip(self, destination='park'):
        return {'lang':'ru', 'energy':40, 'journey':{
            'id':'current', 'destination':destination, 'offer_id':'offer',
            'started_at':100, 'ends_at':300, 'ticket':destination=='cinema'}}

    def test_only_upper_tiers_can_skip(self):
        for tier in (None, 'standard', 'pro'):
            user=self.trip()
            with self.assertRaises(ValueError):
                journeys.skip(user,'current',tier,150)
            self.assertEqual(user['journey']['ends_at'],300)
        for tier in ('super_pro','elite'):
            user=self.trip('cinema')
            journeys.skip(user,'current',tier,150)
            self.assertEqual(user['chat_location'],'cinema')
            self.assertEqual(user['meeting_until'],150+journeys.STAY_SECONDS['cinema'])
            self.assertFalse(user.get('travel_tickets'))

    def test_retry_and_stale_ids_cannot_repeat_arrival(self):
        user=self.trip()
        with self.assertRaises(ValueError):journeys.skip(user,'old','elite',150)
        self.assertIn('journey',user)
        journeys.skip(user,'current','elite',150)
        with self.assertRaises(ValueError):journeys.skip(user,'current','elite',151)
        self.assertEqual(len(user['app_notices']),1)

    def test_return_home_keeps_fatigue_and_rest(self):
        user=self.trip('home')
        journeys.skip(user,'current','super_pro',150)
        self.assertEqual(user['energy'],36)
        self.assertEqual(user['meeting_rest_until'],150+journeys.REST_COOLDOWN_SECONDS)
        self.assertEqual(user['scene'],'phone')

    def test_ill_companion_cannot_skip_into_meeting(self):
        user=self.trip();user['illness']='cold'
        with self.assertRaises(ValueError):journeys.skip(user,'current','elite',150)
        self.assertNotIn('chat_location',user)

import re
import unittest

import chat_context
import dialogue_polish
import journeys
import scene_weather
from test_core import load_functions


class DialoguePolishTests(unittest.TestCase):
    def test_texting_allows_one_emoji_only_after_two_plain_replies(self):
        clean = dialogue_polish.limit_emoji
        self.assertEqual(clean('Привет 👋✨', [], False), 'Привет 👋')
        replies = [{'role': 'assistant', 'content': 'Рада тебя видеть 👋'},
                   {'role': 'assistant', 'content': 'Как дела?'}]
        self.assertEqual(clean('У меня всё хорошо 🙂', replies, False), 'У меня всё хорошо')
        replies.append({'role': 'assistant', 'content': 'У меня тоже.'})
        self.assertEqual(clean('Пойдём? 🙂', replies, False), 'Пойдём? 🙂')

    def test_meeting_strips_joined_emoji_and_excess_ellipses(self):
        ns = {"re": re}
        load_functions({'clean_chat_reply'}, ns)
        answer = ns['clean_chat_reply']('А... эм... привет... что... нового? 👩🏽‍🤝‍👩🏻', {'chat_location': 'park'})
        self.assertEqual(answer, 'Привет, что нового?')

    def test_weather_only_in_outdoor_meetings_and_stable_in_a_period(self):
        self.assertIsNone(scene_weather.current({}, True, 900))
        self.assertIsNone(scene_weather.current({'chat_location': 'visit'}, True, 900))
        user = {'chat_location': 'park', '_telegram_id': 123}
        self.assertEqual(scene_weather.current(user, True, 900), scene_weather.current(user, True, 1079))
        user['journey'] = {'destination': 'cafe'}
        self.assertIsNone(scene_weather.current(user, True, 900))

    def test_illness_moves_existing_meeting_home_and_returns_ticket(self):
        user = {'illness': 'cold', 'scene': 'live', 'chat_location': 'park',
                'journey': {'destination': 'cinema', 'ticket': True}}
        self.assertTrue(journeys.advance(user, 1000))
        self.assertEqual(user['travel_tickets'], {'cinema': 1})
        self.assertEqual(chat_context.snapshot(user)['mode'], 'chat')
        self.assertIsNone(scene_weather.current(user, True, 1000))
        self.assertFalse(chat_context.apply(user, 'Мы уже встретились в кафе'))
        with self.assertRaises(ValueError):
            journeys.choose(user, 'catalog', 'catalog', 'park', now=1000)
        self.assertIn('болеешь у себя дома', chat_context.instruction(user))

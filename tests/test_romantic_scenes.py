"""Romance restoration: safe catalogue, legacy isolation and credit boundaries."""
import copy
import random
import unittest
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import romantic_scenes as romance
from test_core import load_functions


class RomanticSceneTests(unittest.TestCase):
    def test_all_stories_places_languages_and_parts_are_reviewed(self):
        for lang in ('ru', 'en', 'de'):
            for kind in romance.SCENES:
                for place in romance.locations(kind):
                    for initiator in romance.INITIATORS:
                        user = dict(lang=lang, history=[{'content': 'UNTRUSTED_CHAT'}],
                                    custom_character='UNTRUSTED_CHARACTER')
                        scene = romance.create(user, kind, place, initiator, rng=random.Random(2))
                        for part in range(1, 4):
                            self.assertTrue(romance.is_current(scene))
                            self.assertEqual(scene['parts'], part)
                            self.assertNotIn('UNTRUSTED', scene['text'])
                            self.assertNotEqual(scene['location'], 'any')
                            self.assertEqual(romance.can_continue(scene), part < 3)
                            user['last_hot_scene'] = scene
                            if part < 3:
                                scene = romance.create(user, kind, continuing=True)
                        with self.assertRaises(ValueError):
                            romance.create(user, kind, continuing=True)

    def test_removed_types_and_incompatible_locations_reject(self):
        for kind in ('bed', 'oral', 'bdsm', 'striptease', 'undress', [], None):
            with self.assertRaises(ValueError):
                romance.create({}, kind)
        with self.assertRaises(ValueError):
            romance.create({}, 'movie', 'park')
        with self.assertRaises(ValueError):
            romance.create({}, 'walk', 'park', 'UNTRUSTED')

    def test_legacy_or_modified_text_cannot_appear_or_continue(self):
        legacy = dict(text='LEGACY_PRIVATE_TEXT', scene_type='kiss', location='home', dominant='any')
        self.assertFalse(romance.is_current(legacy))
        with self.assertRaises(ValueError):
            romance.create({'last_hot_scene': legacy}, 'kiss', continuing=True)
        scene = romance.create({'lang': 'en'}, 'kiss', 'home')
        scene['text'] = 'UNREVIEWED_TEXT'
        self.assertFalse(romance.is_current(scene))
        self.assertFalse(romance.can_continue(scene))

    def test_invalid_saved_values_fail_closed(self):
        valid = romance.create({'lang': 'en'}, 'date', 'cafe')
        for key in ('scene_type', 'location', 'dominant', 'parts', 'variant', 'lang', 'romance_version'):
            for value in (None, [], {}, -1, True, 'UNTRUSTED'):
                scene = dict(valid, **{key: value})
                self.assertFalse(romance.is_current(scene), (key, value))

    def test_localized_labels_and_receipts_keep_format_contract(self):
        for lang in ('ru', 'en', 'de'):
            self.assertNotIn('18+', romance.APP_TEXTS[lang]['hot_title'])
            self.assertNotIn('18+', romance.BOT_TEXTS[lang]['intim_menu_title'])
            self.assertIn('2', romance.BOT_TEXTS[lang]['spin_win_intim'].format(value=2))
            self.assertEqual(romance.APP_TEXTS[lang]['hot_btn'], romance.BOT_TEXTS[lang]['hot_btn'])


class RomanticIntegrationTests(unittest.IsolatedAsyncioTestCase):
    def namespace(self, user=None, body=None):
        user = user if user is not None else {'lang': 'en', 'verified': True, 'agreement_accepted': True}
        body = body if body is not None else {}
        async def request(_):
            return 1, user, body, None
        def text(account, key, **values):
            return romance.BOT_TEXTS[account.get('lang', 'en')][key].format(**values)
        tasks = []
        def spawn(coroutine):
            tasks.append(True)
            coroutine.close()
        namespace = dict(datetime=datetime, user_data={}, save_data=Mock(),
            INTIM_SCENES=romance.SCENES, INTIM_LOCATIONS=romance.LOCATIONS, INTIM_DOMINANTS=romance.INITIATORS,
            intim_compatible_locations=romance.locations, get_text=text,
            intim_option_label=lambda mapping, key, account: mapping[key][account.get('lang', 'en')],
            intim_scenes_available=lambda account: 4, product_stars=lambda *args: 15,
            photo_generation=SimpleNamespace(token=lambda: None), photo_wallet=SimpleNamespace(balance=lambda account: 1),
            _play_request=request, consume_intim_scene=Mock(return_value='paid'), at=lambda *args: 'wait',
            serialize_app_state=lambda account: {'ok': True},
            asyncio=SimpleNamespace(create_task=spawn), app_hot_generate=AsyncMock(),
            call_ai=Mock(side_effect=AssertionError('Scene text must not request an unconstrained model')),
            web=SimpleNamespace(json_response=lambda data: data))
        load_functions({'serialize_hot', 'intim_scene_core', 'api_app_hot_start_handler'}, namespace)
        return namespace, user, body, tasks

    async def test_old_scene_hidden_without_mutating_saved_record(self):
        legacy = dict(text='LEGACY_PRIVATE_TEXT', scene_type='kiss', location='home', dominant='any')
        ns, user, _, _ = self.namespace(dict(last_hot_scene=legacy, lang='en'))
        before = copy.deepcopy(user)
        self.assertIsNone(ns['serialize_hot'](user)['last'])
        self.assertEqual(user, before)

    async def test_core_composes_reviewed_scene_without_model_or_chat_mutation(self):
        ns, user, _, _ = self.namespace(dict(lang='en', history=[{'content': 'UNTRUSTED'}], energy=50))
        scene = await ns['intim_scene_core'](user, 'date', 'cafe')
        self.assertTrue(romance.is_current(scene))
        self.assertIs(user['last_hot_scene'], scene)
        self.assertEqual(user['energy'], 50)
        self.assertEqual(user['history'], [{'content': 'UNTRUSTED'}])
        ns['call_ai'].assert_not_called()
        scene = await ns['intim_scene_core'](user, 'date', continue_text=scene['text'])
        self.assertEqual(scene['parts'], 2)

    async def test_api_rejects_removed_types_and_legacy_continuation_before_credit(self):
        for body in ({'type': 'bed'}, {'type': []}, {'type': 'movie', 'location': 'park'}, {'continue': True}):
            ns, user, _, tasks = self.namespace(dict(lang='en', last_hot_scene={'text': 'LEGACY_PRIVATE_TEXT'}), body)
            self.assertFalse((await ns['api_app_hot_start_handler'](None))['ok'])
            ns['consume_intim_scene'].assert_not_called()
            self.assertFalse(tasks)

    async def test_completed_story_cannot_consume_another_credit(self):
        user = {'lang': 'en'}
        for part in range(3):
            user['last_hot_scene'] = romance.create(user, 'date', 'cafe', continuing=part > 0)
        ns, _, _, tasks = self.namespace(user, {'continue': True})
        self.assertFalse((await ns['api_app_hot_start_handler'](None))['ok'])
        ns['consume_intim_scene'].assert_not_called()
        self.assertFalse(tasks)

    async def test_current_scene_snapshot_exposes_safe_continuation(self):
        scene = romance.create({'lang': 'en'}, 'date', 'cafe')
        ns, user, _, _ = self.namespace(dict(last_hot_scene=scene, lang='en'))
        state = ns['serialize_hot'](user)
        self.assertEqual(state['last']['text'], scene['text'])
        self.assertTrue(state['last']['can_continue'])
        self.assertEqual({value['key'] for value in state['types']}, set(romance.SCENES))

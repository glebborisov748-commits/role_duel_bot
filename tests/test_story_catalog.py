import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import story_catalog
import winter_event


class StoryCatalogTests(unittest.TestCase):
    def setUp(self):
        self.config = story_catalog.load()
        self.story_id = next(iter(self.config['scenes']))
        self.story = self.config['scenes'][self.story_id]
        self.location = self.story['locations'][0]
        self.context = dict(location=self.location, meeting_until=123456)

    def test_missing_and_empty_catalog_have_no_scenes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'scenes.json'
            with patch.object(story_catalog,'PATH',path):
                for contents in (None,'','{}','{"scenes":{}}'):
                    if contents is not None:
                        path.write_text(contents)
                    data = story_catalog.load()
                    self.assertEqual(story_catalog.catalog(data,10,'elite')['types'],[])
                    self.assertEqual(story_catalog.scene_price(data),{})
                    self.assertEqual(story_catalog.edit('scenes_list',''),'Пока нет сцен')

    def test_admin_can_bootstrap_add_edit_and_delete(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'scenes.json'
            with patch.object(story_catalog,'PATH',path):
                place = self.config['locations'][self.location]
                story_catalog.edit('scene_add',f'locations {self.location} '+json.dumps(place))
                scene = {**self.story,'locations':[self.location]}
                story_catalog.edit('scene_add',f'scenes {self.story_id} '+json.dumps(scene))
                story_catalog.edit('scene_set',f'scenes {self.story_id} {{"min_level": 7}}')
                self.assertEqual(story_catalog.load()['scenes'][self.story_id]['min_level'],7)
                self.assertIn(scene['title'],story_catalog.edit('scenes_list',''))
                with self.assertRaises(ValueError):
                    story_catalog.edit('scene_del',f'locations {self.location}')
                with self.assertRaises(ValueError):
                    story_catalog.edit('scene_set',f'scenes {self.story_id} {{"initiators":[]}}')
                self.assertEqual(story_catalog.load()['scenes'][self.story_id]['initiators'],scene['initiators'])
                story_catalog.edit('scene_del',f'scenes {self.story_id}')
                self.assertEqual(story_catalog.load()['scenes'],{})

    def test_long_note_and_choice_keep_the_location_caption(self):
        self.story['initiators'] = ['user']
        note = 'Д' * 3000
        body = dict(type=self.story_id, location=self.location, dominant='character', note=note)
        with self.assertRaises(ValueError):
            story_catalog.next_part(self.config,None,body,10,'elite',self.context)
        body['dominant']='user'
        first = story_catalog.next_part(self.config,None,body,10,'elite',self.context)
        self.assertIn('🎬 '+self.story['title']+' / 📍 ',first['footer'])
        self.assertEqual(first['meeting_until'],123456)
        self.assertEqual(first['entries'][0]['note'],note)
        second = story_catalog.next_part(self.config,first,{'continue':True,'choice':0,'note':note},10,'elite',self.context)
        self.assertEqual(second['entries'][-1]['text'],self.story['choices'][0]['text'])
        self.story['choices'].reverse()
        with self.assertRaises(ValueError):
            story_catalog.next_part(self.config,first,{'continue':True,'choice':0},10,'elite',self.context)

    def test_winter_eligibility_and_shared_and_per_scene_subscription_limits(self):
        self.story['winter_enabled']=False
        self.config['subscription_limits']={'pro':2}
        self.story['subscription_limits']={'pro':1}
        user={'story_winter_credits':2}
        day='2026-12-31'
        self.assertFalse(story_catalog.spend(user,self.config,'pro',day,self.story_id,2))
        self.assertEqual(user,{'story_winter_credits':2})
        self.assertTrue(story_catalog.spend(user,self.config,'pro',day,self.story_id,1))
        self.assertFalse(story_catalog.spend(user,self.config,'pro',day,self.story_id,1))
        self.story['winter_enabled']=True
        self.assertTrue(story_catalog.spend(user,self.config,'pro',day,self.story_id,2))
        self.assertEqual(user['story_winter_credits'],0)
        self.assertTrue(story_catalog.spend(user,self.config,'pro','2027-01-01',self.story_id,1))

    def test_winter_reward_and_price_follow_config(self):
        day = self.config['winter_reward']['day']
        self.config['winter_reward']['credits']=3
        self.config['purchase']={'stars':20,'rub':25}
        self.assertEqual(story_catalog.scene_price(self.config),{'stars':20,'rub':25})
        self.assertIn(('story_winter_credits',3),winter_event.rewards_for(day,self.config))
        for scene in self.config['scenes'].values():
            scene['winter_enabled']=False
        self.assertNotIn(('story_winter_credits',3),winter_event.rewards_for(day,self.config))


class StoryAdminTests(unittest.IsolatedAsyncioTestCase):
    async def test_commands_only_write_for_owner_in_their_private_chat(self):
        from types import SimpleNamespace
        from unittest.mock import AsyncMock
        from test_core import load_functions

        ns = dict(types=SimpleNamespace(Message=object), MAIN_ADMIN_ID=42, story_catalog=story_catalog)
        load_functions({'_prompt_owner','story_admin'},ns)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'scenes.json'
            command = '/scene_add locations park {"title":"Парк","description":"Прогулка","privacy":"public","min_level":1}'
            with patch.object(story_catalog,'PATH',path):
                for uid, chat_id, mode in ((1,1,'private'),(42,1,'private'),(42,42,'group')):
                    reply = AsyncMock()
                    await ns['story_admin'](SimpleNamespace(from_user=SimpleNamespace(id=uid),
                        chat=SimpleNamespace(id=chat_id,type=mode),text=command,answer=reply))
                    self.assertFalse(path.exists())
                    reply.assert_not_awaited()
                reply = AsyncMock()
                await ns['story_admin'](SimpleNamespace(from_user=SimpleNamespace(id=42),
                    chat=SimpleNamespace(id=42,type='private'),text=command,answer=reply))
                self.assertIn('park',story_catalog.load()['locations'])
                reply.assert_awaited_once()

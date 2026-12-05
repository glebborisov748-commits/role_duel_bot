import asyncio
import copy
import types
import unittest
from test_core import load_functions

class ReactionOrderTests(unittest.IsolatedAsyncioTestCase):
    async def test_reaction_persists_before_answer(self):
        user={'app_pending':'now','history':[{'role':'user','content':'Hello'}]}
        snapshots=[]
        async def thread(*args,**kw):
            return types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content='Hi (радость)'))])
        async def delay(seconds):
            self.assertGreaterEqual(seconds,1.5)
            self.assertEqual(user['history'][-1]['role'],'user')
            self.assertEqual(user['history'][-1]['reaction'],'😊')
        ns=dict(asyncio=types.SimpleNamespace(to_thread=thread,sleep=delay),build_prompt=lambda u:'prompt',
                clean_chat_reply=lambda text,user:text,call_ai=None,AI_MODEL='test',extract_reaction_from_answer=lambda t:('😊','Hi'),
                random=types.SimpleNamespace(random=lambda:0),save_data=lambda d:snapshots.append(copy.deepcopy(user)),
                user_data={},get_history_limit=lambda u:20,datetime=__import__('datetime').datetime,
                apply_activity_stat_cost=lambda *a:None,ENERGY_COST_MESSAGE=1,SATIETY_COST_MESSAGE=1,WATER_COST_MESSAGE=1)
        load_functions({'ai_chat_answer'},ns)
        await ns['ai_chat_answer'](user)
        self.assertEqual(len(snapshots[0]['history']),1)
        self.assertEqual(snapshots[-1]['history'][-1]['content'],'Hi')

    async def test_old_model_completion_cannot_finish_a_new_turn(self):
        from unittest.mock import Mock
        user = {'history': [{'role': 'user', 'content': 'Hello'}], 'app_pending': 'first'}
        async def thread(*args, **kwargs):
            user.update(app_pending='second', history=[{'role':'user','content':'New question'}])
            return types.SimpleNamespace(choices=[])
        save = Mock()
        charge = Mock()
        ns = dict(asyncio=types.SimpleNamespace(to_thread=thread), call_ai=None, AI_MODEL='test',
                  is_photo_request=lambda text:False, build_prompt=lambda u:'prompt',
                  save_data=save, apply_activity_stat_cost=charge)
        load_functions({'app_generate','ai_chat_answer'}, ns)
        await ns['app_generate'](1, user)
        self.assertEqual(user['app_pending'], 'second')
        self.assertEqual(user['history'], [{'role':'user','content':'New question'}])
        save.assert_not_called()
        charge.assert_not_called()

    async def test_failed_reroll_keeps_original_message(self):
        from unittest.mock import AsyncMock, Mock
        history = [dict(role='user', content='Hello'), dict(role='assistant', content='Hi', id='answer')]
        user = dict(history=copy.deepcopy(history), app_pending='retry')
        thread = AsyncMock(side_effect=RuntimeError('test provider unavailable'))
        charge = Mock()
        ns = dict(asyncio=types.SimpleNamespace(to_thread=thread), call_ai=None, AI_MODEL='test',
                  build_prompt=lambda u:'prompt', save_data=Mock(), user_data={},
                  logging=__import__('logging'), at=lambda u,k:k, apply_activity_stat_cost=charge)
        load_functions({'app_generate','ai_chat_answer'}, ns)
        await ns['app_generate'](1,user,replace_answer='answer')
        self.assertIsNone(user['app_pending'])
        self.assertEqual(user['history'],history)
        self.assertEqual(thread.await_args.kwargs['messages'][-1],history[0])
        charge.assert_not_called()

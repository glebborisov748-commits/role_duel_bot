import copy
import time
import unittest
import online_games
from test_core import load_functions,literal

class OnlineAPITests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.users={'1':{'bucks':1000,'lang':'ru'},'2':{'bucks':1000,'lang':'ru'},'3':{'bucks':1000,'lang':'ru'}}
        self.users['__settings__']={'games_pool':'all'}
        self.store={};self.uid='1';self.body={};self.saved=0
        async def request(r):return int(self.uid),self.users[self.uid],self.body,None
        def save(d):self.saved+=1
        self.ns=dict(ONLINE_SKINS=literal("ONLINE_SKINS"),copy=copy,re=__import__('re'),online_games=online_games,time=time,
            datetime=__import__('datetime').datetime,user_data=self.users,online_store=lambda:self.store,
            online_adult_allowed=lambda u:bool(u.get('adult')),logging=__import__('logging'),
            save_data=save,_play_request=request,_BOT_USERNAME={'v':'testbot'},
            web=type('Web',(),{'json_response':staticmethod(lambda b:b)}))
        load_functions({'api_online_handler'},self.ns)
    async def call(self,uid,**body):
        self.uid=uid;self.body=body;return await self.ns['api_online_handler'](None)
    async def test_private_room_accepts_only_free_matches(self):
        denied = await self.call('1',action='start',game='connect4',kind='friend',bet=100)
        self.assertFalse(denied['ok'])
        result = await self.call('1',action='start',game='connect4',kind='friend',bet=0)
        code = result['state']['room']['id']
        self.assertTrue((await self.call('2',action='join',code=code,bet=0))['ok'])
        bad = await self.call('3',action='move',room=code,seq=0,move={'column':0})
        self.assertEqual(bad['error'],'not_member')
        self.assertEqual(self.users['3']['bucks'],1000)

    async def test_switch_requires_explicit_exit_and_preserves_clock(self):
        start = await self.call('1', action='start', game='chess', kind='bot')
        room = start['state']['room']
        self.assertAlmostEqual(room['deadline'] - time.time(), 300, delta=2)
        blocked = await self.call('1', action='start', game='connect4', kind='bot')
        self.assertEqual(blocked['error'], 'already_playing')
        self.assertEqual(blocked['state']['room']['deadline'], room['deadline'])
        await self.call('1', action='leave', room=room['id'])
        new = await self.call('1', action='start', game='connect4', kind='bot')
        self.assertEqual(new['state']['room']['game'], 'connect4')

    async def test_connect4_bot_has_a_separate_turn(self):
        result = await self.call('1',action='start',game='connect4',kind='bot',difficulty='easy')
        code = result['state']['room']['id']
        turn = await self.call('1',action='move',room=code,seq=0,move={'column':3})
        self.assertEqual(turn['state']['room']['seq'],1)
        self.assertEqual(turn['state']['room']['turn'],1)
        duplicate = await self.call('1',action='move',room=code,seq=1,move={'column':4})
        self.assertFalse(duplicate['ok'])
        self.store[code]['board_bot_ready_at'] = time.time()-1
        result = await self.call('1',action='state')
        self.assertEqual(result['state']['room']['seq'],2)
        self.assertEqual(result['state']['room']['turn'],0)
        repeated = await self.call('1',action='state')
        self.assertEqual(repeated['state']['room']['seq'],2)
        self.assertEqual(self.users['1']['bucks'],1000)

    async def test_retired_games_cannot_start(self):
        for game in ('dice','rps','rps18'):
            bad = await self.call('1',action='start',game=game,kind='friend',bet=0)
            self.assertFalse(bad['ok'])
        self.assertFalse(self.store)

    async def test_random_search_cannot_be_joined_by_code(self):
        pending = await self.call('1',action='start',game='chess',kind='random',bet=0)
        code = pending['state']['room']['id']
        self.assertFalse((await self.call('2',action='join',code=code,bet=0))['ok'])
        match = await self.call('2',action='start',game='chess',kind='random',bet=0)
        self.assertTrue(match['ok'])
        self.assertEqual(match['state']['room']['id'],code)
        self.assertEqual(match['state']['room']['status'],'playing')

    async def test_failed_disk_write_rolls_back_room(self):
        def fail(d):raise OSError('disk full')
        self.ns['save_data']=fail
        response=await self.call('1',action='start',game='chess',kind='friend',bet=0)
        self.assertEqual(response['error'],'save_failed')
        self.assertEqual(self.users['1']['bucks'],1000)
        self.assertFalse(self.store)
        self.assertNotIn('online_room',self.users['1'])
    async def test_invalid_move_cannot_stall_an_expired_game(self):
        result=await self.call('1',action='start',game='chess',kind='friend',bet=0)
        code=result['state']['room']['id']
        await self.call('2',action='join',code=code,bet=0)
        self.store[code]['deadline']=time.time()-1
        await self.call('1',action='move',room=code,seq=0,move={'move':'illegal'})
        self.assertEqual(self.store[code]['winner'],1)
        self.assertEqual(self.users['2']['bucks'],1000)
        await self.call('2',action='state')
        self.assertEqual(self.users['2']['bucks'],1000)

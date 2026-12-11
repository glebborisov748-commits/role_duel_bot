import json
import unittest
from datetime import date, timedelta
import activity_pools
import craft_jobs
import online_games


class PoolTests(unittest.TestCase):
    def test_schedule_is_shared_complete_and_reversible(self):
        day = date(2026, 12, 8)
        self.assertEqual(len(activity_pools.daily_games(day)), 3)
        self.assertEqual(set(activity_pools.daily_games(day)) | set(activity_pools.daily_games(day + timedelta(days=1))), set(activity_pools.GAMES))
        for game in activity_pools.GAMES:
            self.assertTrue(activity_pools.game_open({'games_pool': 'all'}, day, game))
            self.assertFalse(activity_pools.game_open({'games_pool': 'hidden'}, day, game))
        self.assertEqual(activity_pools.games_state({'games_pool': 'hidden'}, day, 123)['active'], [])

    def test_maintenance_freezes_match_and_restores_remaining_time(self):
        accounts={'1':{'bucks':0},'2':{'bucks':0}}
        store={}
        room=online_games.start(store,accounts,'1','chess',0,'friend',now=100)
        online_games.join(store,accounts,'2',room['id'],now=101)
        deadline=room['deadline']
        online_games.sync_maintenance(store,lambda uid:uid=='2',now=120)
        online_games.expire(store,accounts,2000)
        self.assertEqual(room['status'],'playing')
        with self.assertRaises(online_games.GameError):
            online_games.move(room,accounts,'1',room['seq'],{},now=150)
        online_games.sync_maintenance(store,lambda uid:False,now=220)
        self.assertEqual(room['deadline'],deadline+100)
        online_games.expire(store,accounts,room['deadline']-1)
        self.assertEqual(room['status'],'playing')


class CraftTests(unittest.TestCase):
    def test_orders_survive_restart_and_claim_exactly_once(self):
        for job in craft_jobs.JOBS:
            user = {}
            craft_jobs.action(user, job, {'action': 'start'}, now=100)
            run = user['craft_orders'][job]
            for n, token in enumerate(sum(run['orders'], [])):
                craft_jobs.action(user, job, dict(action='place', id=run['id'], revision=n, item=token), now=101+n)
            user = json.loads(json.dumps(user))
            run = user['craft_orders'][job]
            body = dict(action='claim', id=run['id'], revision=run['revision'], amount=999999)
            self.assertEqual(craft_jobs.action(user, job, body, now=115), craft_jobs.JOBS[job]['reward'])
            self.assertEqual(craft_jobs.action(user, job, body, now=116), 0)
            with self.assertRaises(craft_jobs.JobError):
                craft_jobs.action(user, job, {'action': 'start'}, now=116)

    def test_wrong_item_and_stale_revision_preserve_progress(self):
        user = {}
        craft_jobs.action(user, 'courier', {'action': 'start'}, now=100)
        run = user['craft_orders']['courier']
        with self.assertRaises(craft_jobs.JobError):
            craft_jobs.action(user, 'courier', dict(action='place', id=run['id'], revision=0, item='invalid'), now=101)
        self.assertEqual(run['cursor'], 0)
        craft_jobs.action(user, 'courier', dict(action='place', id=run['id'], revision=0, item=run['orders'][0][0]), now=101)
        with self.assertRaises(craft_jobs.JobError):
            craft_jobs.action(user, 'courier', dict(action='place', id=run['id'], revision=0, item=run['orders'][0][1]), now=102)
        self.assertEqual(run['cursor'], 1)

    def test_scanner_reveals_only_current_route_and_rejects_misrouting(self):
        user = {}
        job = 'mine'
        craft_jobs.action(user, job, {'action': 'start'}, now=100)
        run = user['craft_orders'][job]
        before = craft_jobs.snapshot(user, job, now=101)['run']
        self.assertNotIn('route', before)
        self.assertEqual(before['orders'][0], ['scan', None])
        craft_jobs.action(user, job, dict(action='place', id=run['id'], revision=0, item='scan'), now=101)
        route = craft_jobs.snapshot(user, job, now=102)['run']['route']
        wrong = next(value for value in craft_jobs.CONVEYOR_LINES if value != route)
        with self.assertRaises(craft_jobs.JobError):
            craft_jobs.action(user, job, dict(action='place', id=run['id'], revision=1, item=wrong), now=102)
        self.assertEqual(run['cursor'], 1)
        craft_jobs.action(user, job, dict(action='place', id=run['id'], revision=1, item=route), now=102)
        self.assertNotIn('route', craft_jobs.snapshot(user, job, now=103)['run'])

    def test_legacy_shift_keeps_its_original_steps_after_upgrade(self):
        run = dict(id='old', status='active', revision=1, cursor=1, started=100, last=101,
                   orders=[['frame', 'board', 'lens']])
        user = {'craft_orders': {'mine': run}}
        view = craft_jobs.snapshot(user, 'mine', now=102)['run']
        self.assertNotIn('station', view)
        craft_jobs.action(user, 'mine', dict(action='place', id='old', revision=1, item='board'), now=102)
        craft_jobs.action(user, 'mine', dict(action='place', id='old', revision=2, item='lens'), now=103)
        self.assertEqual(run['status'], 'ready')

import copy
import os
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import ai_budget


class BudgetTests(unittest.TestCase):
    def test_context_is_bounded_and_original_and_system_are_preserved(self):
        history = [dict(role='user' if i % 2 == 0 else 'assistant', content=str(i)+'x'*3000, private='ignore') for i in range(80)]
        history.append(dict(role='user', content='LATEST QUESTION'))
        original = copy.deepcopy(history)
        messages = ai_budget.chat_messages('SAFETY AND PERSONALITY', history)
        self.assertEqual(messages[0]['content'], 'SAFETY AND PERSONALITY')
        self.assertEqual(messages[-1]['content'], 'LATEST QUESTION')
        self.assertLessEqual(sum(len(m['content']) for m in messages[1:]), 12000)
        self.assertEqual(messages[1]['role'], 'user')
        self.assertEqual(history, original)
        self.assertFalse(any('private' in m for m in messages))

    def test_limits_and_invalid_config(self):
        self.assertEqual(ai_budget.reply_limit({}), 320)
        self.assertEqual(ai_budget.reply_limit({'scene': 'live'}), 320)
        self.assertEqual(ai_budget.reply_limit({'scene': 'live', 'chat_location':'park'}), 440)
        with patch.dict(os.environ, AI_CHAT_MAX_TOKENS='bad'):
            self.assertEqual(ai_budget.reply_limit({}), 320)

    def test_only_exact_deterministic_requests_are_cached_and_copies_are_isolated(self):
        cache = ai_budget.UtilityCache()
        calls = []
        def compute():
            calls.append(1)
            return {'content': ['original']}
        options = dict(temperature=0, messages=[dict(role='user', content='A')])
        result = cache.run('model-a', 'ai', options, compute)
        result['content'][0] = 'modified'
        self.assertEqual(cache.run('model-a', 'ai', options, compute)['content'], ['original'])
        self.assertEqual(len(calls), 1)
        cache.run('model-b', 'ai', options, compute)
        cache.run('model-a', 'ai', dict(options, messages=[dict(role='user', content='B')]), compute)
        for _ in range(2):
            cache.run('model-a', 'ai', dict(options, temperature=.9), compute)
        self.assertEqual(len(calls), 5)

    def test_concurrent_duplicate_calls_share_one_request(self):
        cache = ai_budget.UtilityCache()
        started, release = threading.Event(), threading.Event()
        calls = []
        def compute():
            calls.append(1)
            started.set()
            self.assertTrue(release.wait(3))
            return {'answer': 'ok'}
        with ThreadPoolExecutor(max_workers=2) as pool:
            a = pool.submit(cache.run, 'model', 'ai', {'temperature': 0}, compute)
            self.assertTrue(started.wait(3))
            b = pool.submit(cache.run, 'model', 'ai', {'temperature': 0}, compute)
            release.set()
            self.assertEqual(a.result(), b.result())
        self.assertEqual(len(calls), 1)

    def test_failures_are_not_cached(self):
        cache = ai_budget.UtilityCache()
        def fail():
            raise RuntimeError('failed')
        for _ in range(2):
            with self.assertRaises(RuntimeError):
                cache.run('model', 'ai', {'temperature': 0}, fail)
        self.assertFalse(cache.values)
        self.assertFalse(cache.pending)

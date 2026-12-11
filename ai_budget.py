"""Bound outgoing chat context and cache exact deterministic utility requests only."""
import copy
import chat_context
import hashlib
import json
import os
import threading
import time
from collections import OrderedDict
from concurrent.futures import Future


def setting(name, default, minimum, maximum):
    try:
        return max(minimum, min(maximum, int(os.getenv(name, default))))
    except (ValueError, TypeError):
        return default


def reply_limit(user):
    return setting('AI_LIVE_MAX_TOKENS', 440, 160, 1500) if chat_context.snapshot(user)['mode'] == 'meeting' else setting('AI_CHAT_MAX_TOKENS', 320, 120, 1500)


def chat_messages(system, history):
    """Keep the safety/personality prompt intact; trim only the outgoing history copy."""
    budget = setting('AI_CHAT_CONTEXT_CHARS', 12000, 6000, 100000)
    selected = []
    used = 0
    messages = [m for m in history if m.get('role') in ('user', 'assistant') and isinstance(m.get('content'), str)]
    for offset, message in enumerate(reversed(messages)):
        limit = 6000 if offset == 0 else 2400 if offset < 8 else 800
        content = message['content'].strip()
        if len(content) > limit:
            marker = '\n[…]\n'
            head = (limit - len(marker)) // 2
            content = content[:head] + marker + content[-(limit - len(marker) - head):]
        if selected and used + len(content) > budget:
            break
        selected.append(dict(role=message['role'], content=content))
        used += len(content)
    selected.reverse()
    while len(selected) > 1 and selected[0]['role'] == 'assistant':
        selected.pop(0)
    return [dict(role='system', content=system)] + selected


class UtilityCache:
    """Exact-key, bounded process memory; concurrent duplicates share one call.

    No conversational responses, exceptions or on-disk conversation data are cached.
    Model ID and every request option participate in the key.
    """
    def __init__(self):
        self.lock = threading.Lock()
        self.values = OrderedDict()
        self.pending = {}

    def run(self, model, route, kwargs, compute):
        ttl = setting('AI_UTILITY_CACHE_SECONDS', 300, 0, 3600)
        if not ttl or kwargs.get('temperature') != 0 or kwargs.get('stream'):
            return compute()
        key = hashlib.sha256(json.dumps([model, route, kwargs], sort_keys=True, ensure_ascii=False, default=str).encode()).digest()
        with self.lock:
            now = time.monotonic()
            for old in list(self.values):
                if self.values[old][0] <= now:
                    del self.values[old]
            if key in self.values:
                self.values.move_to_end(key)
                return copy.deepcopy(self.values[key][1])
            owner = key not in self.pending
            future = self.pending.setdefault(key, Future())
        if not owner:
            return copy.deepcopy(future.result())
        try:
            value = compute()
            with self.lock:
                self.values[key] = (time.monotonic() + ttl, copy.deepcopy(value))
                while len(self.values) > 32:
                    self.values.popitem(last=False)
            future.set_result(copy.deepcopy(value))
            return value
        except BaseException as error:
            future.set_exception(error)
            raise
        finally:
            with self.lock:
                self.pending.pop(key, None)


UTILITY_CACHE = UtilityCache()

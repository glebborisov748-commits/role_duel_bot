"""Local real-API security, maintenance, job payment and pool regression.

Run against serve_repair_audit.py. Its Telegram/provider calls are mocks.
"""
import hashlib
import hmac
import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BASE = 'http://127.0.0.1:8901'
CHIEF = 7287815074


def call(path, body=None, uid=CHIEF, work_mode='live'):
    fields = {'auth_date': str(int(time.time())), 'user': json.dumps({'id': uid, 'first_name': 'Audit'})}
    secret = hmac.new(b'WebAppData', b'123456:TEST_ONLY', hashlib.sha256).digest()
    fields['hash'] = hmac.new(secret, '\n'.join(k+'='+v for k, v in sorted(fields.items())).encode(), hashlib.sha256).hexdigest()
    request = Request(BASE+path, data=json.dumps(body).encode() if body is not None else None,
                      headers={'Content-Type': 'application/json', 'X-Telegram-Init-Data': urlencode(fields), 'X-Work-Mode': work_mode})
    try:
        response = urlopen(request)
    except HTTPError as error:
        response = error
    return response.status, json.loads(response.read())


for uid in (CHIEF, 42, 43, 44, 45):
    assert call('/audit/control', {'uid': uid, 'reset_services': uid == CHIEF})[0] == 200
assert call('/api/staff', uid=43)[0] == 403
assert call('/api/staff', {'action': 'maintenance', 'mode': 'full'}, uid=43)[0] == 403
assert call('/api/staff', {'action': 'role', 'user_id': 42, 'role': 'tester'})[1]['ok']
assert call('/api/staff', uid=42)[1]['staff']['role'] == 'tester'
assert call('/api/staff', {'action': 'role', 'user_id': 42, 'role': 'developer'}, uid=42)[0] == 403
assert call('/api/staff', {'action': 'maintenance', 'mode': 'partial', 'sections': ['work', 'games', 'wardrobe'], 'reason': 'Локальная проверка'})[1]['ok']
assert call('/api/work/state', uid=43)[1]['error'] == 'section_maintenance'
assert call('/api/app/state', uid=43)[1]['ok']
assert call('/api/work/state', uid=CHIEF)[1]['ok']
preview = call('/api/work/state', uid=42)[1]
assert preview['ok'] and preview['state']['sandbox']
assert len(preview['state']['rotation']['active']) == 6
assert call('/api/staff', {'action': 'maintenance', 'mode': 'full', 'sections': []})[1]['ok']
assert call('/api/app/state', uid=42)[1]['error'] == 'maintenance'
assert call('/api/app/state', uid=43)[1]['error'] == 'maintenance'
assert call('/api/app/state')[1]['ok']
assert call('/api/staff', {'action': 'maintenance', 'mode': 'off', 'sections': []})[1]['ok']

# Testers and developers can configure pools. Only developers may fund a staff sandbox.
assert call('/api/staff', {'action': 'pool', 'pool': 'games', 'mode': 'hidden'}, uid=42)[1]['ok']
assert call('/api/staff', {'action': 'pool', 'pool': 'games', 'mode': 'all'}, uid=42)[1]['ok']
assert call('/api/staff', {'action': 'test_grant', 'user_id': 42}, uid=42)[0] == 403
assert call('/api/staff', {'action': 'role', 'user_id': 45, 'role': 'developer'})[1]['ok']
assert call('/api/staff', {'action': 'test_grant', 'user_id': 42}, uid=45)[1]['ok']
assert not call('/api/staff', {'action': 'test_grant', 'user_id': 43}, uid=45)[1]['ok']

# Role revocation invalidates stale sandbox tabs before a live wallet mutation.
assert call('/api/staff', {'action': 'role', 'user_id': 42, 'role': 'support'})[1]['ok']
stale = call('/api/work/craft', {'job': 'courier', 'action': 'start'}, uid=42, work_mode='sandbox')[1]
assert stale['code'] == 'work_scope_changed'
assert call('/api/staff', {'action': 'pool', 'pool': 'work', 'mode': 'hidden'}, uid=42)[0] == 403
assert call('/api/app/support', {'text': 'Не получается открыть обычную фотографию.'}, uid=43)[1]['ok']
ticket = call('/api/staff', uid=42)[1]['staff']['tickets'][0]
assert call('/api/staff', {'action': 'claim_ticket', 'id': ticket['id']}, uid=42)[1]['ok']
assert call('/api/staff', {'action': 'reply_ticket', 'id': ticket['id'], 'text': 'Проверили. Попробуй открыть ещё раз.'}, uid=42)[1]['ok']
assert not call('/api/staff', uid=42)[1]['staff']['tickets']
assert call('/api/staff', {'action': 'role', 'user_id': 44, 'role': 'moderator'})[1]['ok']
assert call('/api/staff', {'action': 'role', 'user_id': 45, 'role': 'tester'})[1]['ok']
assert call('/api/staff', {'action': 'report', 'text': 'Проверка обычного экрана и его размеров.'}, uid=45)[1]['ok']
report = call('/api/staff', uid=44)[1]['staff']['reports'][0]
assert call('/api/staff', {'action': 'resolve_report', 'id': report['id']}, uid=44)[1]['ok']
assert call('/api/staff', {'action': 'maintenance', 'mode': 'off'}, uid=44)[0] == 403

# Hidden pools prevent entry; a previously taken order can still finish.
started = call('/api/work/craft', {'job': 'courier', 'action': 'start'}, uid=43)[1]
run = started['state']['craft_jobs']['courier']['run']
assert call('/api/staff', {'action': 'pool', 'pool': 'work', 'mode': 'hidden'})[1]['ok']
assert call('/api/work/craft', {'job': 'mine', 'action': 'start'}, uid=43)[1]['code'] == 'work_closed'
assert call('/api/work/farm/plant', {'slot': 0, 'crop': 'carrot'}, uid=43)[1]['code'] == 'work_closed'
for token in sum(run['orders'], []):
    reply = call('/api/work/craft', {'job': 'courier', 'action': 'place', 'id': run['id'], 'revision': run['revision'], 'item': token, 'amount': 999999}, uid=43)[1]
    assert reply['ok'], reply
    run = reply['state']['craft_jobs']['courier']['run']
    time.sleep(.17)
claim = {'job': 'courier', 'action': 'claim', 'id': run['id'], 'revision': run['revision'], 'amount': 999999}
early = call('/api/work/craft', claim, uid=43)[1]
assert not early['ok']
remaining = early['state']['craft_jobs']['courier']['run']['claim_in']
time.sleep(remaining + .05)
before = early['state']['bucks']
paid = call('/api/work/craft', claim, uid=43)[1]
assert paid['ok'] and paid['awarded'] == 240
assert paid['state']['bucks'] == before + 240
again = call('/api/work/craft', claim, uid=43)[1]
assert again['ok'] and again['awarded'] == 0 and again['state']['bucks'] == before + 240
assert call('/api/staff', {'action': 'pool', 'pool': 'games', 'mode': 'hidden'})[1]['ok']
assert not call('/api/online', {'action': 'start', 'game': 'chess', 'kind': 'friend', 'bet': 0}, uid=43)[1]['ok']
assert not call('/api/play/start', {'mode':'movie'},uid=43)[1]['ok']
assert call('/api/staff', {'action': 'pool', 'pool': 'work', 'mode': 'all'})[1]['ok']
assert call('/api/staff', {'action': 'pool', 'pool': 'games', 'mode': 'all'})[1]['ok']
assert call('/api/online', {'action': 'start', 'game': 'chess', 'kind': 'friend', 'bet': 0}, uid=43)[1]['ok']

# A replaced job's unpaid earnings survive both rollout removal and a hidden pool.
legacy = call('/audit/control', {'uid': 43, 'work_release': True, 'work_fixture': True})[1]['work']['warehouse']['run']
opened = call('/api/work/casual', {'game': 'warehouse', 'action': 'open', 'id': legacy['id'], 'revision': legacy['revision'], 'index': 0}, uid=43)[1]
assert opened['ok'] and opened['state']['warehouse']['run']['pending'] == 16
legacy = opened['state']['warehouse']['run']
before = opened['state']['bucks']
call('/audit/control', {'uid': 43, 'preserve_user': True, 'work_release': False})
assert call('/api/staff', {'action': 'pool', 'pool': 'work', 'mode': 'hidden'})[1]['ok']
cashout = {'game': 'warehouse', 'action': 'cashout', 'id': legacy['id'], 'revision': legacy['revision']}
paid = call('/api/work/casual', cashout, uid=43)[1]
assert paid['ok'] and paid['awarded'] == 32 and paid['state']['bucks'] == before + 32
again = call('/api/work/casual', cashout, uid=43)[1]
assert again['ok'] and again['awarded'] == 0 and again['state']['bucks'] == before + 32
assert call('/api/work/casual', {'game': 'warehouse', 'action': 'start'}, uid=43)[1]['code'] == 'work_version_changed'
assert call('/api/staff', {'action': 'pool', 'pool': 'work', 'mode': 'all'})[1]['ok']
print('District runtime passed: chief-only roles/config; partial/full maintenance; tester sandbox/revocation; support queue; moderation reports; hidden pools; durable once-only job payout.')

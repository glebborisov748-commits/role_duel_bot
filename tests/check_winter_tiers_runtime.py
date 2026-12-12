"""Signed API checks for Standard billing and owner grants, without live providers."""
import asyncio, hashlib, hmac, json, os, sys, tempfile, time
from datetime import datetime
from pathlib import Path
from unittest.mock import AsyncMock
from urllib.parse import urlencode
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.update(BOT_TOKEN='123456:TEST_ONLY',PROVOD_API_KEY='mock',DATA_DIR=tempfile.mkdtemp(prefix='rd-tier-check-'))
import app, photo_wallet, premium_rules
class Request:
 def __init__(self,uid,body):
  self.body=body
  fields={'auth_date':str(int(time.time())),'user':json.dumps({'id':uid})}
  secret=hmac.new(b'WebAppData',os.environ['BOT_TOKEN'].encode(),hashlib.sha256).digest()
  fields['hash']=hmac.new(secret,'\n'.join(k+'='+v for k,v in sorted(fields.items())).encode(),hashlib.sha256).hexdigest()
  self.headers={'X-Telegram-Init-Data':urlencode(fields)}
 async def json(self):return self.body
async def call(handler,uid=960,**body):return json.loads((await handler(Request(uid,body))).text)
async def run():
 app.bot.send_message=AsyncMock();app.bot.create_invoice_link=AsyncMock(return_value='https://test.invalid/invoice')
 u=app.get_user(960);u.update(lang='ru',verified=True,agreement_accepted=True,personality_ready=True,world='anime',gender='female',style='warm',first_purchase_done=True)
 offers=app.app_sub_offers(u)
 assert len(offers)==8 and [o['stars'] for o in offers[:4]]==[99,179,399,799]
 assert [o['photos'] for o in offers[:4]]==[5,45,90,200]
 before=photo_wallet.balance(u)
 await app.grant_product(u,'subscribe_standard_week',960)
 assert app.get_subscription_level(u)=='standard' and photo_wallet.balance(u)==before+1
 assert app.intim_scenes_available(u)>=1 and app.get_history_limit(u)==30
 state=app.serialize_app_state(u)
 assert state['subscription']['level']=='standard' and not state['settings']['can_initiative']
 assert not (await call(app.api_app_settings_handler,initiative_enabled=False))['ok']
 expiry=u['subscription']['expires_at'];q=premium_rules.upgrade(u)
 assert q['target']=='pro' and q['stars']==40 and q['photos']==9
 assert app.product_stars('upgrade_to_pro',u)==q['stars']
 assert (await call(app.api_app_invoice_handler,payload='upgrade_to_pro',method='stars'))['ok']
 assert app.bot.create_invoice_link.call_args.kwargs['prices'][0].amount==40
 await app.grant_product(u,'upgrade_to_pro',960)
 assert u['subscription']['expires_at']==expiry and app.get_subscription_level(u)=='pro'
 assert photo_wallet.balance(u)==before+10
 assert (await call(app.api_app_settings_handler,initiative_enabled=False))['ok']
 # Adding Standard cannot demote an existing higher subscription.
 await app.grant_product(u,'subscribe_standard',960)
 assert app.get_subscription_level(u)=='pro' and datetime.fromisoformat(u['subscription']['expires_at'])>datetime.fromisoformat(expiry)
 assert app.subscription_payload_level('subscribe_standard_week')=='standard'
 assert 'subscribe_standard' in app.website_payment_catalog()
 owner=app.get_user(app.MAIN_ADMIN_ID);owner.update(verified=True,agreement_accepted=True,personality_ready=True)
 grant=dict(action='grant',target='960',resource='bucks',amount=321,request_id='integration-bucks-001')
 before=u['bucks']
 assert not (await call(app.api_staff_handler,**grant))['ok']
 assert u['bucks']==before
 assert (await call(app.api_staff_handler,uid=app.MAIN_ADMIN_ID,**grant))['ok']
 assert (await call(app.api_staff_handler,uid=app.MAIN_ADMIN_ID,**grant))['ok']
 assert u['bucks']==before+321
 before=photo_wallet.balance(u)
 assert (await call(app.api_staff_handler,uid=app.MAIN_ADMIN_ID,**{**grant,'resource':'photos','amount':3,'request_id':'integration-photo-001'}))['ok']
 assert photo_wallet.balance(u)==before+3
 assert (await call(app.api_staff_handler,uid=app.MAIN_ADMIN_ID,**{**grant,'resource':'elite','amount':2,'request_id':'integration-elite-001'}))['ok']
 assert app.get_subscription_level(u)=='elite'
 assert not (await call(app.api_staff_handler,uid=app.MAIN_ADMIN_ID,**{**grant,'resource':'elite','amount':366,'request_id':'integration-bad-001'}))['ok']
 gift={**grant,'resource':'gift','item':'flowers','amount':1,'request_id':'integration-gift-001'}
 assert (await call(app.api_staff_handler,uid=app.MAIN_ADMIN_ID,**gift))['ok']
 assert (await call(app.api_staff_handler,uid=app.MAIN_ADMIN_ID,**gift))['ok']
 assert u['gift_log']['flowers']['count']==1
 assert (await call(app.api_staff_handler,uid=app.MAIN_ADMIN_ID,action='maintenance',mode='full',sections=[],reason='Проверка'))['ok']
 assert app.maintenance_mode
 assert (await call(app.api_staff_handler,uid=app.MAIN_ADMIN_ID,action='maintenance',mode='off',sections=[]))['ok']
 assert not app.maintenance_mode
 first=app.get_user(961)
 first.update(lang='ru',verified=True,agreement_accepted=True,personality_ready=True,
              world='anime',gender='female',style='warm',energy=0,first_purchase_done=True)
 offer=app.welcome_pro_offer(first,issue=True)
 assert app.welcome_pro_offer(first)['code']==offer['code']
 assert not (await call(app.api_app_settings_handler,uid=960,welcome_code=offer['code']))['ok']
 assert (await call(app.api_app_settings_handler,uid=961,welcome_code=offer['code']))['ok']
 assert (await call(app.api_app_invoice_handler,uid=961,payload=app.WELCOME_PRO_PAYLOAD,method='stars'))['ok']
 assert app.bot.create_invoice_link.call_args.kwargs['prices'][0].amount==119
 from types import SimpleNamespace
 receipt=SimpleNamespace(invoice_payload=app.WELCOME_PRO_PAYLOAD,currency='XTR',
                         telegram_payment_charge_id='welcome-one',total_amount=119)
 msg=SimpleNamespace(from_user=SimpleNamespace(id=961),chat=SimpleNamespace(id=961),successful_payment=receipt)
 await app.payment_success(msg)
 assert app.get_subscription_level(first)=='pro'
 expiry=first['subscription']['expires_at']
 await app.payment_success(msg)
 assert first['subscription']['expires_at']==expiry
 assert app.welcome_pro_offer(first) is None
 print('Standard grants, photo quotas, preserved upgrades, owner authorization and replay protection passed')
asyncio.run(run())

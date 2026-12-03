"""Owner controls and charge prevention for photo-only maintenance."""
import asyncio,hashlib,hmac,json,os,sys,tempfile,time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock
from urllib.parse import urlencode
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));os.environ.update(BOT_TOKEN='123456:TEST_ONLY',PROVOD_API_KEY='fake',DATA_DIR=tempfile.mkdtemp(prefix='rd-dec3-'))
import app
UID=5255398270
app.bot.answer_pre_checkout_query=AsyncMock();app.bot.create_invoice_link=AsyncMock();app.bot.send_message=AsyncMock()
def req(data):
 fields={'auth_date':str(int(time.time())),'user':json.dumps({'id':UID})};secret=hmac.new(b'WebAppData',os.environ['BOT_TOKEN'].encode(),hashlib.sha256).digest();fields['hash']=hmac.new(secret,'\n'.join(k+'='+v for k,v in sorted(fields.items())).encode(),hashlib.sha256).hexdigest();return SimpleNamespace(headers={'X-Telegram-Init-Data':urlencode(fields)},json=AsyncMock(return_value=data))
async def main():
 u=app.get_user(UID);u.update(verified=True,agreement_accepted=True,personality_ready=True,world='anime',gender='female',style='warm',scene='phone',energy=80,satiety=100,water=100,history=[],subscription={'active':False});app.photo_wallet.ensure(u);app.photo_wallet.grant(u,2);app.save_data(app.user_data)
 command=SimpleNamespace(from_user=SimpleNamespace(id=UID),chat=SimpleNamespace(type='private'),text='/photos off Нет доступа к генератору',answer=AsyncMock());await app.photos_service_cmd(command);assert app.photo_service()['available']
 command.from_user.id=app.MAIN_ADMIN_ID;await app.photos_service_cmd(command);assert not app.photo_service()['available'];before=app.photo_wallet.balance(u)
 for handler,data in [(app.api_app_photo_handler,{}),(app.api_profile_avatar_generate_handler,{}),(app.api_app_invoice_handler,{'payload':'avatar_generate'}),(app.api_app_invoice_handler,{'payload':next(iter(app.photo_wallet.PACKS))})]:
  result=json.loads((await handler(req(data))).text);assert not result['ok'],result
 assert app.photo_wallet.balance(u)==before and not u.get('avatar_job');assert not app.bot.create_invoice_link.await_count
 query=SimpleNamespace(id='q',invoice_payload='avatar_generate',currency='XTR',total_amount=5,from_user=SimpleNamespace(id=UID));await app.pre_checkout(query);assert app.bot.answer_pre_checkout_query.await_args.kwargs['ok'] is False
 assert app.payment_blocked_reason(u,'avatar_generate');command.text='/photos on';await app.photos_service_cmd(command);assert app.photo_service()['available'];assert app.payment_blocked_reason(u,'avatar_generate') is None
 print('Dec3 API: chief-only photo switch, immediate pause, no reservation/invoice/charge, native precheckout block and resume passed')
asyncio.run(main())

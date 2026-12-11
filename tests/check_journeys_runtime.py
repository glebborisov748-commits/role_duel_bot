"""Signed owner-only trip actions, replay safety, persistence and gift non-interference."""
import asyncio,hashlib,hmac,json,os,sys,tempfile,time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock
from urllib.parse import urlencode
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));os.environ.update(BOT_TOKEN='123456:TEST_ONLY',PROVOD_API_KEY='fake',DATA_DIR=tempfile.mkdtemp(prefix='rd-journeys-'))
import app
UID=5255398280;OTHER=UID+1
app._BOT_USERNAME['v']='test_bot';app.bot.send_message=AsyncMock()
def req(uid,data):
 fields={'auth_date':str(int(time.time())),'user':json.dumps({'id':uid})};secret=hmac.new(b'WebAppData',os.environ['BOT_TOKEN'].encode(),hashlib.sha256).digest();fields['hash']=hmac.new(secret,'\n'.join(k+'='+v for k,v in sorted(fields.items())).encode(),hashlib.sha256).hexdigest();return SimpleNamespace(headers={'X-Telegram-Init-Data':urlencode(fields)},json=AsyncMock(return_value=data))
def setup(uid,text):
 u=app.get_user(uid);u.update(verified=True,agreement_accepted=True,personality_ready=True,world='anime',gender='female',style='warm',scene='phone',energy=80,satiety=100,water=100,bucks=999,starter_clothes_v1=True,inventory={'flowers':1},history=[{'role':'assistant','content':text}],subscription={'active':False});app.save_data(app.user_data);return u
async def call(handler,data=None,uid=UID):return json.loads((await handler(req(uid,data or {}))).text)
async def main():
 u=setup(UID,'Пойдём в музей?');setup(OTHER,'Привет!');offer=(await call(app.api_app_state_handler))['state']['dialogue_actions'];assert offer['destinations'][0]['seconds']==120;app.journeys.buy_ticket(u,'museum');starting_bucks=u['bucks'];starting_inventory=dict(u['inventory'])
 forged=await call(app.api_app_journey_handler,{'offer_id':offer['id'],'action':'now','destination':'museum'},OTHER);assert not forged['ok'];assert not app.get_user(OTHER).get('journey')
 bad=await call(app.api_app_journey_handler,{'offer_id':offer['id'],'action':'now','destination':'paris'});assert not bad['ok'] and not u.get('journey')
 result=await call(app.api_app_journey_handler,{'offer_id':offer['id'],'action':'now','destination':'museum','ends_at':1,'duration':0});assert result['ok'];trip=result['state']['journey']['active'];assert trip['ends_at']-trip['started_at']==120;assert result['state']['conversation']['mode']=='chat'
 replay=await call(app.api_app_journey_handler,{'offer_id':offer['id'],'action':'now','destination':'museum'});assert not replay['ok'];assert u['journey']['id']==trip['id']
 saved=json.loads(Path(app.DATA_FILE).read_text());app.user_data.clear();app.user_data.update(saved);u=app.get_user(UID);assert u['journey']['id']==trip['id'];assert u['bucks']==starting_bucks and u['inventory']==starting_inventory
 u['journey']['ends_at']=time.time()-1;app.save_data(app.user_data);arrived=await call(app.api_app_state_handler);assert arrived['state']['conversation']['location']=='museum';assert arrived['state']['journey']['active'] is None;assert len([n for n in arrived['state']['notices'] if isinstance(n,dict) and n.get('kind')=='arrival'])==1
 again=await call(app.api_app_state_handler);assert not any(isinstance(n,dict) and n.get('kind')=='arrival' for n in again['state']['notices']);assert app.bot.send_message.await_count==0
 # Later saves an outing, and resume uses that offer even after a new conversation.
 u=setup(UID,'Поедем в Париж?');offer=(await call(app.api_app_state_handler))['state']['dialogue_actions'];later=await call(app.api_app_journey_handler,{'offer_id':offer['id'],'action':'later','destination':'paris'});assert later['ok'] and later['state']['journey']['active'] is None;assert later['state']['journey']['deferred']['seconds']==900
 u['bucks']=app.journeys.TICKET_PRICES['paris'];app.journeys.buy_ticket(u,'paris');u['history'].append({'role':'user','content':'Пока обсудим другое'});resume=await call(app.api_app_journey_handler,{'offer_id':offer['id'],'action':'resume'});assert resume['ok'];assert resume['state']['journey']['active']['destination']=='paris'
 print('Journey API: owner authentication, allowed destinations, disclosed duration, no client time override, replay prevention, durable restart, arrival once, later/resume and unchanged gifts/balance passed')
asyncio.run(main())

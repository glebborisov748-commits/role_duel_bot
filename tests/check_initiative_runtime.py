"""Contextual outreach delivery using mocked providers and Telegram only."""
import asyncio,os,sys,tempfile
from datetime import datetime,timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock,Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));os.environ.update(BOT_TOKEN='123456:TEST_ONLY',PROVOD_API_KEY='fake',DATA_DIR=tempfile.mkdtemp(prefix='rd-initiative-'))
import app
app.bot.send_message=AsyncMock();app._BOT_USERNAME['v']='test_bot'
def make(uid,online=False):
 u=app.get_user(uid);u.update(verified=True,agreement_accepted=True,personality_ready=True,world='anime',gender='female',style='warm',scene='phone',energy=80,sleep_until=None,dead=False,history=[{'role':'user','content':'Завтра планирую сходить в музей'}],last_activity=(datetime.now()-timedelta(hours=7)).isoformat(),subscription={'active':False});
 if online:u['last_app_visit']=datetime.now().isoformat()
 return u

def response(text):return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))])
async def main():
 with patch('app.local_now',return_value=datetime.now().replace(hour=12)):
  u=make(5255398290);app.call_ai=Mock(return_value=response('SKIP.'));assert not await app.maybe_companion_initiative(5255398290,u);assert not app.bot.send_message.await_count;assert len(u['history'])==1;assert not u.get('initiative_sent_at');assert not await app.maybe_companion_initiative(5255398290,u);assert app.call_ai.call_count==1
  u=make(5255398291,True);app.call_ai=Mock(return_value=response('Ты рассказывал о музее. Уже выбрал, какую выставку посмотреть?'));assert await app.maybe_companion_initiative(5255398291,u);assert not app.bot.send_message.await_count;assert u['history'][-1]['initiative'];assert u['app_notices'][-1]['kind']=='companion';assert not await app.maybe_companion_initiative(5255398291,u);assert app.call_ai.call_count==1;assert 'музей' in app.call_ai.call_args.kwargs['messages'][1]['content'] or '\\u043c' in app.call_ai.call_args.kwargs['messages'][1]['content']
  u=make(5255398292);app.call_ai=Mock(return_value=response('Ты упоминал музей. Хочешь вместе выбрать выставку?'));assert await app.maybe_companion_initiative(5255398292,u);assert app.bot.send_message.await_count==1;assert not await app.maybe_companion_initiative(5255398292,u);assert app.bot.send_message.await_count==1
  u=make(5255398293)
  def stale(*args,**kwargs):u['history'].append({'role':'user','content':'Я передумал, давай о другом'});return response('Старое предложение')
  app.call_ai=stale;assert not await app.maybe_companion_initiative(5255398293,u);assert app.bot.send_message.await_count==1;assert u['history'][-1]['role']=='user';assert not u.get('initiative_pending')
  u=make(5255398294);app.call_ai=Mock(return_value=response('Как твои планы?'));app.bot.send_message.side_effect=RuntimeError('test delivery failure');assert not await app.maybe_companion_initiative(5255398294,u);assert not u.get('initiative_sent_at') and not u.get('initiative_pending');assert len(u['history'])==1
 print('Initiative runtime: SKIP sends nothing and throttles, active app gets history/banner without Telegram duplicate, offline gets one delivery per day, stale context discarded and failed delivery releases reservation passed')
asyncio.run(main())

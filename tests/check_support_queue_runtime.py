"""Signed support API: real queue ordering, subscription changes and delivery lifecycle."""
import asyncio,hashlib,hmac,json,os,sys,tempfile,time
from datetime import datetime,timedelta
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlencode
from unittest.mock import AsyncMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.update(BOT_TOKEN='123456:TEST_ONLY',PROVOD_API_KEY='FAKE',DATA_DIR=tempfile.mkdtemp(prefix='rd-support-'))
import app
app.bot.send_message=AsyncMock(return_value=SimpleNamespace(message_id=123))
FREE=5255398251;PAID=5255398252;ADMIN=app.SUPPORT_ADMIN_IDS[0]
def setup(uid,paid=False):
 u=app.get_user(uid);u.update(lang='ru',verified=True,agreement_accepted=True,personality_ready=True,gender='female',world='anime',char_name='Аля',style='warm',subscription={'active':paid,'level':'super_pro' if paid else None,'expires_at':(datetime.now()+timedelta(days=7)).isoformat()})
 app.save_data(app.user_data);return u

def request(uid,text=None,**data):
 fields=dict(auth_date=str(int(time.time())),user=json.dumps(dict(id=uid,first_name='Test')))
 secret=hmac.new(b'WebAppData',os.environ['BOT_TOKEN'].encode(),hashlib.sha256).digest();fields['hash']=hmac.new(secret,'\n'.join(k+'='+v for k,v in sorted(fields.items())).encode(),hashlib.sha256).hexdigest()
 return SimpleNamespace(headers={'X-Telegram-Init-Data':urlencode(fields)},json=AsyncMock(return_value={'text':text,**data}))
async def main():
 free=setup(FREE);paid=setup(PAID,True)
 async def send(uid,text):return json.loads((await app.api_app_support_handler(request(uid,text))).text)
 first=await send(FREE,'Нужна помощь');assert first['ok'] and first['support']['position']==1
 second=await send(PAID,'Помогите с подпиской');assert second['ok'] and second['support']['position']==1
 assert app.serialize_app_state(app.get_user(FREE))['support']['position']==2
 paid=app.get_user(PAID);paid['subscription']['expires_at']=(datetime.now()-timedelta(seconds=1)).isoformat();app.save_data(app.user_data)
 assert app.support_snapshot(FREE)['position']==1
 free=app.get_user(FREE);free['subscription'].update(active=True,level='super_pro',expires_at=(datetime.now()+timedelta(days=7)).isoformat());app.save_data(app.user_data)
 assert app.support_snapshot(FREE)['priority']
 repeat=await send(FREE,'Дополнение');assert repeat['support']['id']==first['support']['id']
 saved=json.loads(Path(app.DATA_FILE).read_text());assert len(saved['__settings__']['support_tickets_v1'])==2
 message=SimpleNamespace(from_user=SimpleNamespace(id=ADMIN),reply_to_message=SimpleNamespace(message_id=123),text='Ответ поддержки',answer=AsyncMock())
 key=f'{ADMIN}:123';app._support_threads()[key]=FREE;app._support_settings()['support_ticket_refs'][key]=first['support']['id']
 app.bot.send_message.reset_mock();await app.support_admin_reply(message);assert app.support_snapshot(FREE) is None;assert app.support_snapshot(PAID)['position']==1
 calls=app.bot.send_message.await_count;await app.support_admin_reply(message);assert app.bot.send_message.await_count==calls
 # Delivered replies have a real reopen button; ownership and replay are enforced.
 markup=app.bot.send_message.await_args.kwargs['reply_markup'];assert markup.inline_keyboard[0][0].callback_data=='support_reopen:'+first['support']['id']
 callback=SimpleNamespace(from_user=SimpleNamespace(id=PAID),data='support_reopen:'+first['support']['id'],answer=AsyncMock(),message=SimpleNamespace(answer=AsyncMock(),edit_reply_markup=AsyncMock()))
 await app.support_reopen_callback(callback);assert app.support_snapshot(FREE) is None
 callback.from_user.id=FREE;await app.support_reopen_callback(callback);reopened=app.support_snapshot(FREE);assert reopened and reopened['id']!=first['support']['id']
 count=len(app.support_queue.active(app._support_settings()));await app.support_reopen_callback(callback);assert len(app.support_queue.active(app._support_settings()))==count
 assert callback.message.edit_reply_markup.await_count==1
 saved=json.loads(Path(app.DATA_FILE).read_text());assert saved['__settings__']['support_tickets_v1'][first['support']['id']]['reopened_as']==reopened['id']
 buyer_uid=5255398253
 buyer=setup(buyer_uid)
 buyer.update(username='trial_buyer',player_name='Тестовый покупатель')
 order_id='elite-support-order'
 buyer['pending_payments']=[{'provider':'platega','mini_app':True,'invoice_id':order_id,
                            'payload':'subscribe_elite','amount':799,'method':'sbp'}]
 app.save_data(app.user_data)

 async def support(uid,text=None,**body):
  response=await app.api_app_support_handler(request(uid,text,**body))
  return response.status,json.loads(response.text)

 status,_=await support(FREE,action='state',order_id=order_id)
 assert status==404
 _,account=await support(buyer_uid,'Не открывается профиль',action='submit',topic='account')
 _,chat=await support(buyer_uid,'Пропал диалог с персонажем',action='submit',topic='chat')
 _,context=await support(buyer_uid,action='state',order_id=order_id)
 assert context['order']['status']=='pending' and context['order']['amount']==799
 _,payment=await support(buyer_uid,action='submit',order_id=order_id,elite_payment=True)
 _,repeat=await support(buyer_uid,action='submit',order_id=order_id)
 ident=payment['ticket_id']
 assert len({account['ticket_id'],chat['ticket_id'],ident})==3 and repeat['ticket_id']==ident
 assert not next(t for t in payment['tickets'] if t['id']==ident)['elite_payment']

 app.record_support_payment_status(buyer,buyer_uid,order_id,{'id':order_id,'status':'CONFIRMED','payload':f'{FREE}:subscribe_elite'})
 assert app.support_order_details(buyer,order_id)['status']=='pending'
 app.record_support_payment_status(buyer,buyer_uid,order_id,{'id':order_id,'status':'CONFIRMED','payload':f'{buyer_uid}:subscribe_elite'})
 assert app.get_subscription_level(buyer) is None
 staff=app.staff_panel_snapshot(ADMIN)['tickets']
 row=next(t for t in staff if t['id']==ident)
 assert row['elite_payment'] and row['priority'] and row['order']['status']=='confirmed'
 assert row['username']=='trial_buyer' and row['plan'] is None and staff[0]['id']==ident
 assert not any(t['elite_payment'] for t in staff if t['id'] in (account['ticket_id'],chat['ticket_id']))
 status,_=await support(FREE,'Чужое сообщение',action='submit',ticket_id=ident)
 assert status==404
 _,followup=await support(buyer_uid,'Деньги уже списали',action='submit',ticket_id=ident)
 assert followup['ticket_id']==ident
 await asyncio.sleep(0)

 staff_reply=SimpleNamespace(from_user=SimpleNamespace(id=ADMIN),reply_to_message=SimpleNamespace(message_id=321),
                            text='Проверяем оплату ELITE',answer=AsyncMock())
 ref=f'{ADMIN}:321'
 app._support_threads()[ref]=buyer_uid
 app._support_settings()['support_ticket_refs'][ref]=ident
 await app.support_admin_reply(staff_reply)
 _,history=await support(buyer_uid,action='state',ticket_id=ident)
 payment_ticket=next(t for t in history['tickets'] if t['id']==ident)
 assert payment_ticket['status']=='resolved'
 assert [(m['by'],m['text']) for m in payment_ticket['conversation']]==[
  ('user','Покупка не начислилась'),('user','Деньги уже списали'),('support','Проверяем оплату ELITE')]
 _,same=await support(buyer_uid,action='submit',order_id=order_id)
 assert same['ticket_id']==ident
 _,reopened_payment=await support(buyer_uid,action='reopen',ticket_id=ident)
 assert reopened_payment['ticket_id']==ident
 assert next(t for t in reopened_payment['tickets'] if t['id']==ident)['status']=='waiting'
 await asyncio.sleep(0)
 print('Support API: general topics, owned order threads, verified ELITE priority, staff reply and reopen passed')
asyncio.run(main())

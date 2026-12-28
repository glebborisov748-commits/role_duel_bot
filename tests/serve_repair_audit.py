"""Local-only real-API browser audit. Fake credentials, isolated data, mocked providers."""
import os,sys,json,time,tempfile,hmac,hashlib,asyncio
from datetime import datetime,timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.update(BOT_TOKEN='123456:TEST_ONLY',PROVOD_API_KEY='mock',DATA_DIR=tempfile.mkdtemp(prefix='rd-repair-audit-'))
import app,profile_options as wardrobe,photo_wallet,mine,archaeology
from aiohttp import web
UID=7287815074
app.bot.create_invoice_link=AsyncMock(return_value='https://t.me/$roleduel_test_invoice');app.bot.send_message=AsyncMock(return_value=SimpleNamespace(message_id=123));app.bot.get_me=AsyncMock(return_value=SimpleNamespace(username='repair_audit_bot'));app._BOT_USERNAME['v']='repair_audit_bot'
app.photo_generation.token=lambda:'mock';prompts=[]
async def image(prompt,**kwargs):prompts.append(prompt);return (ROOT/'assets/body_view_dress.webp').read_bytes(),'webp'
app.photo_generation.generate=image
app.promo_of_day=lambda:{('food','water'):.15}
app.energizer_discount_today=lambda:.2
app.WEBAPP_URL='http://127.0.0.1:8901';app.APP_MODE=True

def model(*args,**kwargs):
 instruction=kwargs.get('messages',[{}])[0].get('content','')
 if 'Resolve a named FICTIONAL' in instruction:content=json.dumps(dict(recognized=True,adult=True,canonical_name='Astarion',source='Baldur’s Gate 3',gender='male',race='elf',appearance=dict(hair_style='medium',hair_color='silver',eyes='red',skin='fair')))
 elif 'Return JSON' in instruction or 'Extract the CURRENT' in instruction:content='{"allowed":true,"setting":"home","lighting":"soft","pose":"leaning_closer","framing":"three_quarter"}'
 else:content='*Аля подходит к тебе ближе.* Привет! Как проходит твой день?'
 return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])
app.call_ai=model
async def reference_photo(data_url,gender,current):
 values={**app.character_options.DEFAULT,**(current or {}),'hair_color':'black','hair_style':'short' if gender=='male' else 'waves'}
 return dict(appearance={k:v for k,v in app.character_options.validate(values,gender).items() if k in app.character_options.VISUAL_KEYS},description='Тёмные волосы, мягкие черты лица.')
app.analyze_reference_photo=reference_photo

def reset(mode='chat',uid=UID):
 u=app.get_user(uid);u.clear();u.update(work_preview_enabled=False,_telegram_id=uid,lang='ru',verified=True,agreement_accepted=True,personality_ready=mode!='onboarding',gender='female',world='anime',style='warm',scene='phone',char_name='Аля',appearance=dict(app.character_options.DEFAULT),appearance_race_v2=True,bucks=100000,energy=80,energizers=3,satiety=100,water=100,tour_seen=True,xp_migrated_v2=True,xp_migrated_v3=True,xp=app.LEVEL_XP_THRESHOLD[5],inventory={k:1 for k in wardrobe.WARDROBE},photo_wallet_version=1,photo_trial_granted=True,photo_credits=1,subscription={'active':True,'level':'super_pro','term_days':7,'expires_at':(datetime.now()+timedelta(days=7)).isoformat()},history=[{'id':'u0','role':'user','content':'Привет! Как твой день?','user_reaction':'💖'},{'id':'a0','role':'assistant','content':'*Аля подходит к тебе ближе.* Привет! Рада тебя видеть.','reaction':'🤔'}],relationship={})
 u['inventory'].pop('beanie',None)
 if mode in ('mine','dig'):
  mine.start(u);archaeology.start(u);m=u['mine_run']['maze'];n=m['size'];m['cells'][n+2].update(wall=False,ore=0,left=1);u['dig_run']['cells'][u['dig_run']['x']].update(earth=1,loot=0)
 if mode=='wardrobe':wardrobe.equip(u,'female_corset_skirt',5)
 app.save_data(app.user_data);return u
reset()

def init_data(uid=UID):
 fields={'auth_date':str(int(time.time())),'user':json.dumps({'id':uid,'first_name':'Audit'})};secret=hmac.new(b'WebAppData',os.environ['BOT_TOKEN'].encode(),hashlib.sha256).digest();fields['hash']=hmac.new(secret,'\n'.join(k+'='+v for k,v in sorted(fields.items())).encode(),hashlib.sha256).hexdigest();return urlencode(fields)
async def sdk(request):
 data=json.dumps(init_data(int(request.cookies.get('audit_uid',UID))));script='window.__popups=[];window.__tgSdkSettled=true;window.Telegram={WebApp:{initData:'+data+',initDataUnsafe:{user:{username:"test_account",photo_url:"/assets/channel_avatar.webp"}},ready(){},expand(){},setHeaderColor(){},setBackgroundColor(){},disableVerticalSwipes(){},BackButton:{hide(){},show(){},onClick(){},offClick(){}},HapticFeedback:{impactOccurred(){},selectionChanged(){},notificationOccurred(){}},showConfirm(t,c){c(true)},showPopup(o,c){window.__popups.push(o);if(c)c("cancel")},showAlert(t){window.__popups.push(t)},openInvoice(url,callback){window.__invoices=(window.__invoices||[]).concat(url);callback("cancelled");}}};'
 return web.Response(text=script,content_type='application/javascript')
original_local_today = app.local_today

async def control(request):
 body=await request.json()
 if 'winter_date' in body:
  value=body['winter_date']
  app.local_today=(lambda: datetime.fromisoformat(value).date()) if value else original_local_today
 uid=int(body.get('uid',UID));u=app.get_user(uid) if body.get('preserve_user') else reset(body.get('mode','chat'),uid)
 if body.get('reset_services'):
  app.maintenance_mode=False;app.staff_settings().update(maintenance_mode=False,maintenance_sections=[],staff_roles={},work_pool='all',games_pool='all')
 if 'work_preview' in body:u.update(work_preview_enabled=body['work_preview'],work_preview_explicit=True)
 if 'work_release' in body:app.user_data.setdefault('__settings__',{})['work_games_v2']=body['work_release']
 if 'courier_release' in body:app.user_data.setdefault('__settings__',{})['courier_city_v2']=body['courier_release']
 if body.get('city_fixture'):
  t=app.work_profile(u);kind=body['city_fixture'];r=app.courier_city.scenario(t,'tips' if kind=='parked_tip' else kind)
  if kind=='parked_tip':r.update(distance=70,lane=3,speed=0,target_speed=0,hold=.7)
  app.save_data(app.user_data)
 if body.get('work_fixture'):
  t=app.work_profile(u);app.casual_work.action(t,'puzzle',{'action':'start'});t['puzzle_job'].update(board=[1,2,3,4,5,6,7,0,8],started=time.time()-10)
  app.casual_work.action(t,'warehouse',{'action':'start'});t['warehouse_job']['contents']=[16,20,24,0,0,28,32,42,60]
  app.save_data(app.user_data)
 if body.get('chat_long'):
  u['history']=[{'id':'long-'+str(i),'role':'user' if i%2==0 else 'assistant','content':('Спокойно обсуждаем прогулку и планы на завтра. '*12)+str(i)} for i in range(12)]
 if body.get('outing_fixture'):u['history']=[{'role':'assistant','content':'Пойдём на рок-концерт? Сейчас или попозже?'}]
 if body.get('choices_fixture'):u['history']=[{'role':'assistant','content':'Что предпочитаешь: чай, кофе, сок или какао?'}]
 if body.get('romance_fixture'):u['intim_scenes']=10
 if body.get('legacy_scene_fixture'):u['last_hot_scene']={'text':'LEGACY_PRIVATE_TEXT','scene_type':'kiss','location':'home','dominant':'any'}
 if body.get('journey_arrive') and u.get('journey'):u['journey']['ends_at']=time.time()-1
 if body.get('purchase_fixture'):u.update(water=20,satiety=50,history=[{'role':'assistant','content':'Хочу пить, принеси воды?'}])
 if body.get('farm_fixture'):
  target=app.work_profile(u);target['farm_plots']=[{'crop':c,'planted_at':datetime.now().isoformat(),'watered_slots':0,'ready_notified':False} for c in ('mango','tomato')]
 if body.get('farm_full_fixture'):
  target=app.work_profile(u);target['farm_slots_bought']=3;target['farm_plots']=[{'crop':c,'planted_at':(datetime.now()-timedelta(days=2) if i<2 else datetime.now()).isoformat(),'watered_slots':0,'ready_notified':False} for i,c in enumerate(('pumpkin','pumpkin','mango','tomato'))]+[None]
 if body.get('fertilizer_fixture'):app.farm_upgrade.grant(app.work_profile(u))
 if body.get('avatar_pending'):u['avatar_job']={'id':'test-curtain','started':datetime.now().isoformat()}
 if body.get('avatar_ready'):
  app.os.makedirs(app.AVATAR_DIR,exist_ok=True);name='1234567890abcdef12345678.webp';(Path(app.AVATAR_DIR)/name).write_bytes((ROOT/'assets/fitting_catalog_female_dress.webp').read_bytes());u['avatar_fullbody']=name;u['avatar']=name
 if 'photo_service' in body:app.user_data.setdefault('__settings__',{})['photo_service']=body['photo_service']
 if 'scene' in body:u['scene']=body['scene']
 if 'gender' in body:u['gender']=body['gender']
 if 'dead' in body:u['dead']=body['dead']
 if 'stock' in body:u['defib_stock']=body['stock']
 if 'level' in body:u['xp']=app.LEVEL_XP_THRESHOLD[body['level']]
 if 'tour' in body:u['tour_seen']=not body['tour']
 if 'inventory' in body:u['inventory']=body['inventory'];u['starter_clothes_v1']=True
 if 'maintenance_preview' in body:u['maintenance_preview']=body['maintenance_preview']
 for key in ('energy','energizers'):
  if key in body:u[key]=int(body[key])
 if 'illness' in body:u['illness']=body['illness']
 if 'tier' in body:u['subscription'].update(active=bool(body['tier']),level=body['tier'])
 return web.json_response({'ok':True,'state':app.serialize_app_state(u),'shop':app.serialize_shop_state(u),'work':app.serialize_work_state(u)})
async def queue_notices(request):
 u=app.get_user(UID);u.setdefault('app_notices',[]).extend([{'id':'level-test','text':'Теперь уровень общения 2','kind':'level'},{'id':'info-test','text':'Поездка сохранена','kind':'info'}]);return web.json_response({'ok':True})
async def finish_journey(request):
 u=app.get_user(UID)
 if u.get('journey'):u['journey']['ends_at']=time.time()-1;app.save_data(app.user_data)
 return web.json_response({'ok':True})
async def report(request):
 u=app.get_user(int(request.cookies.get('audit_uid',UID)));return web.json_response({'prompts':prompts,'photos':photo_wallet.balance(u),'history':u['history'],'avatar':u.get('avatar'),'character_template':u.get('character_template'),'custom_character':u.get('custom_character'),'app':app.serialize_app_state(u),'shop':app.serialize_shop_state(u),'work':app.serialize_work_state(u),'sent_messages':app.bot.send_message.await_count})
server=web.Application(middlewares=[app.section_maintenance_middleware]);server.add_routes([web.post('/api/app/hot/start',app.api_app_hot_start_handler),web.post('/api/app/message',app.api_app_message_handler),web.get('/api/play/state',app.api_play_state_handler),web.post('/api/play/start',app.api_play_start_handler),web.post('/api/play/fleet',app.api_play_fleet_handler),web.post('/api/play/quit',app.api_play_quit_handler),web.post('/api/play/move',app.api_play_move_handler),web.post('/api/work/workshop',app.api_work_workshop_handler),web.get('/api/staff',app.api_staff_handler),web.post('/api/staff',app.api_staff_handler),web.post('/api/work/craft',app.api_work_craft_handler),web.post('/audit/notices',queue_notices),web.post('/audit/arrive',finish_journey),web.get('/spin',app.spin_page_handler),web.get('/api/spin/state',app.api_spin_state_handler),web.post('/api/spin/free',app.api_spin_free_handler),web.post('/api/spin/reminder',app.api_spin_reminder_handler),web.get('/tg-sdk.js',sdk),web.post('/audit/control',control),web.post('/api/app/winter',app.api_app_winter_handler),web.get('/audit/report',report),web.get('/app',app.app_page_handler),web.get('/shop',app.shop_page_handler),web.get('/work',app.work_page_handler),web.get('/online',app.online_page_handler),web.get('/play',app.play_page_handler),web.get('/guide',app.guide_page_handler),web.get('/agreement',app.site_page_handler),web.get('/theme.css',app.theme_css_handler),web.get('/sfx.js',app.sfx_js_handler if hasattr(app,'sfx_js_handler') else app.sfx_handler),web.get('/assets/audio/{name}',app.audio_sample_handler),web.get('/assets/{name}',app.asset_image_handler),web.get('/avatars/{name}',app.avatar_file_handler)])
for path,handler in [('/api/app/state',app.api_app_state_handler),('/api/state',app.api_state_handler),('/api/work/state',app.api_work_state_handler)]:server.router.add_get(path,handler)
for path,handler in [('/api/app/journey',app.api_app_journey_handler),('/api/app/photo-reference',app.api_photo_reference_handler),('/api/collection/favorite',app.api_collection_favorite_handler),('/api/work/farm/fertilizer',app.api_work_fertilizer_handler),('/api/work/farm/plant',app.api_work_farm_plant_handler),('/api/work/farm/water',app.api_work_farm_water_handler),('/api/work/farm/harvest',app.api_work_farm_harvest_handler),('/api/work/farm/buy_slot',app.api_work_farm_buy_slot_handler),('/api/work/courier',app.api_work_courier_handler),('/api/work/casual',app.api_work_casual_handler),('/api/work/hit',app.api_work_hit_handler),('/api/work/powerup',app.api_work_powerup_handler),('/api/work/penalty',app.api_work_penalty_handler),('/api/app/support',app.api_app_support_handler),('/api/app/photo',app.api_app_photo_handler),('/api/app/invoice',app.api_app_invoice_handler),('/api/app/send',app.api_app_send_handler),('/api/online',app.api_online_handler),('/api/app/reset',app.api_app_reset_handler),('/api/app/revive',app.api_app_revive_handler),('/api/app/create',app.api_app_create_handler),('/api/app/settings',app.api_app_settings_handler),('/api/app/avatar-generate',app.api_profile_avatar_generate_handler),('/api/app/avatar',app.api_app_avatar_handler),('/api/app/wake',app.api_app_wake_handler),('/api/wardrobe',app.api_wardrobe_handler),('/api/buy',app.api_buy_handler),('/api/work/mine',app.api_work_mine_handler),('/api/work/dig',app.api_work_dig_handler)]:server.router.add_post(path,handler)
server.router.add_post('/api/app/reply-rating',app.api_reply_rating_handler)
server.router.add_post('/api/app/leave',app.api_app_leave_handler)
server.router.add_post('/api/app/reroll',app.api_app_reroll_handler)
web.run_app(server,host='127.0.0.1',port=8901,print=lambda x:print(x,flush=True))

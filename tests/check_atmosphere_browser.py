"""Mobile routing, weather transitions, tier presentation and owner form."""
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:8901'
OUT=Path('/workspace/previews/winter-finish');OUT.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
 errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 def reset(**values):
  response=page.request.post(BASE+'/audit/control',data={'winter_date':'2026-12-11','reset_services':True,**values});assert response.ok
 reset(work_release=True)
 page.goto(BASE+'/app?tab=chat');page.locator('#winter-chat').wait_for()
 page.locator('#winter-chat').click();page.locator('#view-winter.on .winter-back').click();page.locator('#view-chat.on').wait_for()
 page.locator('#nav [data-tab="profile"]').click();page.locator('#view-profile .winter-entry').click()
 assert 'Назад' in page.locator('.winter-back').inner_text()
 page.locator('.winter-back').click();page.locator('#view-profile.on').wait_for()
 assert page.locator('#profile-romance .romance-heart').count()==6
 page.screenshot(path=str(OUT/'profile.png'),animations='disabled')
 page.locator('#profile-premium').click()
 assert page.locator('#sheet .tier[data-plan]').count()==4
 assert page.locator('#sheet [data-plan="standard"]').inner_text().find('STANDARD')>=0
 page.screenshot(path=str(OUT/'subscriptions.png'),animations='disabled')
 page.evaluate("document.querySelector('#sheet').classList.remove('on')")
 page.locator('#nav [data-tab="activities"]').click()
 page.locator('.pd-activity[data-game="clicker"]').wait_for() if page.locator('.pd-activity[data-game="clicker"]').count() else None
 # Enter a single job via the normal navigation API, then use its own back button.
 page.evaluate("rdOpenTab('/work?game=farm')")
 frame=page.frame_locator('#view-work iframe');frame.locator('#work-back').wait_for()
 assert not frame.locator('#tabs').is_visible()
 assert frame.locator('#title').inner_text()=='Тихий сад'
 assert not page.locator('#shortcuts').is_visible()
 frame.locator('#work-back').click();page.locator('#view-activities.on').wait_for()
 # Go outdoors through the signed server API, rather than fabricating a mode.
 headers={'X-Telegram-Init-Data':page.evaluate('Telegram.WebApp.initData')}
 result=page.request.post(BASE+'/api/app/settings',headers=headers,data={'starter_setting':'walk'}).json();assert result['ok']
 page.goto(BASE+'/app?tab=chat');page.locator('#view-chat.comic').wait_for()
 page.locator('#weather-switch').click() # auto -> snow, unlock recorded audio
 page.locator('#weather-switch').click() # snow -> rain
 assert page.locator('#view-chat').get_attribute('data-weather')=='rain'
 assert page.locator('#weather-layer i').count()==48
 page.wait_for_function("document.querySelector('#weather-layer i').getAnimations().length>0")
 page.screenshot(path=str(OUT/'rain.png'))
 assert page.request.get(BASE+'/assets/audio/rainambient.wav').headers['content-type'].startswith('audio/')
 page.evaluate("localStorage.setItem('rd_weather','auto')")
 page.reload();page.locator('#weather-switch').wait_for()
 # A weather spell persists across rendering/reload, then actually changes after expiry.
 before=page.evaluate("JSON.parse(sessionStorage.getItem('rd_weather_spell'))")
 assert before['mode']=='snow'
 page.evaluate("""async () => {
   const state=(await (await fetch('/audit/report')).json()).app;
   const oldNow=Date.now,oldRandom=Math.random;
   Date.now=()=>oldNow()+360000;Math.random=()=>.99;
   RDWeather.update(state,true);
   Date.now=oldNow;Math.random=oldRandom;
 }""")
 assert page.locator('#view-chat').get_attribute('data-weather')=='rain'
 after=page.evaluate("JSON.parse(sessionStorage.getItem('rd_weather_spell'))")
 assert after['until']>before['until']
 # Snow also works after the festival, without seasonal decorations.
 page.request.post(BASE+'/audit/control',data={'preserve_user':True,'winter_date':'2027-01-21'})
 page.evaluate("localStorage.setItem('rd_weather','snow')")
 page.reload();page.locator('#weather-layer.weather-own-snow').wait_for()
 assert page.locator('#chat-snow').count()==0
 # Texting without a confirmed meeting cannot accidentally show comic speech balloons.
 reset(scene='live');page.goto(BASE+'/app?tab=chat');page.locator('#view-chat.on').wait_for()
 assert not page.locator('#view-chat').evaluate("n=>n.classList.contains('comic')")
 # The same owner form available via /dev can grant real account resources.
 page.goto(BASE+'/app?tab=profile&staff=1');page.get_by_role('dialog').wait_for()
 page.get_by_text('Выдать ресурсы и подарки',exact=True).click()
 page.get_by_label('Telegram ID или @username получателя',exact=True).fill('7287815074')
 page.get_by_label('Количество или дни подписки',exact=True).fill('123')
 before=page.request.get(BASE+'/audit/report').json()['app']['stats']['bucks']
 page.get_by_role('button',name='Выдать на основной аккаунт',exact=True).click()
 page.get_by_text('Сохранено',exact=True).wait_for()
 assert page.request.get(BASE+'/audit/report').json()['app']['stats']['bucks']==before+123
 page.screenshot(path=str(OUT/'owner.png'),animations='disabled')
 assert not errors,errors
 browser.close();print('Winter back origins, single work screen, four tiers, random weather, audio files and owner grant form passed')

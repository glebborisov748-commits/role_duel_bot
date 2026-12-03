"""Real mobile dialogue controls, durable travel, location art and queued notifications."""
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:8901'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);p=b.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 def control(**kw):return p.request.post(BASE+'/audit/control',data={'mode':'chat',**kw}).json()
 def open_chat():
  p.goto(BASE+'/app');p.wait_for_selector('#nav');p.locator('#nav [data-tab="chat"]').click()
 for width in (320,390,430):
  p.set_viewport_size({'width':width,'height':844});control(outing_fixture=True);open_chat();p.wait_for_selector('.dialogue-actions');assert '2 мин' in p.locator('.outing-option').inner_text();assert p.locator('.dialogue-actions button').count()==2;assert p.locator('#reply-choices').is_hidden();composer=p.locator('#composer').bounding_box();nav=p.locator('#nav').bounding_box();assert abs(composer['y']+composer['height']-nav['y'])<2
  p.locator('.dialogue-actions button').filter(has_text='Попозже').click();p.wait_for_selector('#journey-panel:not([hidden])');assert 'Отложено' in p.locator('#journey-panel').inner_text();p.reload();p.wait_for_selector('#journey-panel button');p.locator('#journey-panel button').click();p.wait_for_selector('.journey-clock');assert 'Рок-концерт' in p.locator('#journey-panel').inner_text();assert p.locator('#journey-panel progress').get_attribute('max')=='1';p.wait_for_selector('.location-backdrop.visible');assert 'location_street.webp' in p.locator('.location-backdrop').get_attribute('style');assert p.locator('#h-status').inner_text()=='В дороге'
  if width==390:p.screenshot(path='/tmp/journey-travelling.png')
  p.reload();p.wait_for_selector('.journey-clock');assert p.locator('#journey-panel progress').evaluate('(e)=>e.value')<.5
  if width==390:
   p.request.post(BASE+'/audit/notices');p.wait_for_function("document.querySelector('#toast.on')&&document.querySelector('#toast').textContent.includes('Теперь уровень')",timeout=5000);assert 'Поездка сохранена' not in p.locator('#toast').inner_text();p.locator('#toast button').evaluate('(e)=>{e.click();e.click();}');p.wait_for_function("document.querySelector('#toast.on')&&document.querySelector('#toast').textContent.includes('Поездка сохранена')");p.locator('#toast button').click();p.wait_for_timeout(300)
  p.request.post(BASE+'/audit/arrive');p.wait_for_selector('#journey-panel',state='hidden',timeout=6000);p.wait_for_function("document.querySelector('.location-backdrop').style.backgroundImage.includes('location_concert.webp')");assert p.locator('#h-status').inner_text()=='Рок-концерт';assert p.locator('#h-ava .dot').is_hidden();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  if width==390:p.wait_for_timeout(650);p.screenshot(path='/tmp/journey-arrived.png')
  report=p.request.get(BASE+'/audit/report').json();assert report['app']['stats']['bucks']==100000;assert len(report['history'])==1
 # A normal question yields four responses under the actual character message.
 control(choices_fixture=True);open_chat();p.wait_for_selector('.dialogue-actions');assert p.locator('.dialogue-actions button').count()==4;p.locator('.dialogue-actions button').filter(has_text='кофе').click();p.wait_for_function("async()=>{let r=await fetch('/audit/report');return (await r.json()).history.some(m=>m.role==='user'&&m.content==='кофе');}")
 # Decode every location background using the same browser image pipeline as production.
 names=['street','cafe','park','museum','concert','paris','visit','restaurant','beach','forest','cinema','rooftop'];bad=p.evaluate("async names=>{let bad=[];await Promise.all(names.map(async n=>{let r=await fetch('/assets/location_'+n+'.webp');if(!r.ok){bad.push(n);return;}let bmp=await createImageBitmap(await r.blob());if(bmp.width<300||bmp.height<300)bad.push(n);bmp.close();}));return bad;}",names);assert not bad,bad
 assert not errors,errors;b.close();print('Journeys browser: 320/390/430 inline choices, visible duration, later/resume/reload, server arrival and changing backdrop; sequential top notifications, four-button actual reply, all 12 backgrounds decoded; no spend/gift mutation passed')

"""Weather layers, progressive message exposure, thunder lifecycle and opaque chat seams."""
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:8901'
OUT=Path('/workspace/previews/weather-effects');OUT.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
 page.set_default_timeout(10000);errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 page.clock.install()
 page.add_init_script("""window.weatherAudio=[];
 const NativeAudio=window.Audio;window.Audio=function(src){const a=new NativeAudio(src);
 a.play=function(){window.weatherAudio.push({kind:'play',src});return Promise.resolve()};
 a.pause=function(){window.weatherAudio.push({kind:'pause',src})};return a;};""")
 assert page.request.post(BASE+'/audit/control',data={'winter_date':'2026-12-13','reset_services':True}).ok
 page.goto(BASE+'/app?tab=chat');page.locator('#weather-layer').wait_for(state='attached')
 # The virtual JS clock does not advance Chromium's compositor transitions.
 page.add_style_tag(content='#view-chat #msgs .bw:before,#view-chat #msgs .bw:after{transition:none!important}')
 page.route('**/api/app/state',lambda route:route.abort())
 page.mouse.click(180,250) # browser audio gesture
 def mode(value):
  page.evaluate("""async value=>{const state=(await(await fetch('/audit/report')).json()).app;state.conversation={mode:'meeting',location:'park',weather:value};RDWeather.update(state,true);}""",value)
 def level(property,selector='#msgs .row.ai:not(.fresh-weather-test) .bw'):
  return page.locator(selector).first.evaluate('(n,p)=>Number(n.style.getPropertyValue(p)||0)',property)
 assert page.locator('#view-chat').get_attribute('data-weather')=='clear'
 assert page.locator('#view-chat').get_attribute('data-season-snow')=='true'
 assert level('--snow-level')==0
 mode('rain')
 assert not page.evaluate("weatherAudio.some(x=>x.kind==='play')")
 page.locator('#ambience-toggle').evaluate('button=>button.click()')
 assert page.evaluate("weatherAudio.some(x=>x.kind==='play'&&x.src.endsWith('/rainsoft.wav'))")
 mode('snow');page.clock.run_for(31000)
 snow=level('--snow-level');assert .2<snow<.5,snow
 cap=page.locator('#msgs .row.ai .bw').first.evaluate("n=>({o:getComputedStyle(n,'::before').opacity,t:getComputedStyle(n,'::before').transform,h:getComputedStyle(n,'::before').height,v:n.style.getPropertyValue('--snow-level')})")
 assert float(cap['o'])>.5,cap
 page.screenshot(path=str(OUT/'snow-building.png'))
 page.evaluate("""()=>{const row=document.createElement('div');row.className='row ai fresh-weather-test';
 row.innerHTML='<div class="bw"><div class="bub">Новое сообщение</div></div>';document.querySelector('#msgs').appendChild(row);}""")
 assert level('--snow-level','.fresh-weather-test .bw')<.02
 # Reacting or reattaching a rendered message does not reset its accumulated layer.
 page.evaluate("""()=>{const row=document.querySelector('#msgs .row.ai');row.remove();document.querySelector('#msgs').appendChild(row);}""")
 assert level('--snow-level')>=snow
 mode('clear');page.clock.run_for(1500)
 assert level('--snow-level')==0
 assert page.locator('#msgs .row.ai .bw').first.evaluate("n=>Number(getComputedStyle(n,'::before').opacity)")==0
 mode('rain');page.clock.run_for(11000)
 assert page.locator('#weather-layer>i').first.evaluate("n=>getComputedStyle(n).animationName==='rain-drop' && getComputedStyle(n).animationPlayState==='running'")
 assert page.evaluate("weatherAudio.some(x=>x.kind==='play'&&x.src.endsWith('/rainsoft.wav'))")
 wet=level('--wet-level');assert wet>.35,wet
 assert level('--snow-level')==0
 page.screenshot(path=str(OUT/'wet-messages.png'))
 mode('clear');page.clock.run_for(8000)
 assert level('--wet-level')<wet
 # Rare single lightning flashes, followed by recorded thunder after a delay.
 page.evaluate("""async()=>{const state=(await(await fetch('/audit/report')).json()).app;state.conversation={mode:'meeting',location:'park',weather:'storm'};
 const random=Math.random;Math.random=()=>0;RDWeather.update(state,true);Math.random=random;}""")
 page.clock.run_for(18100)
 assert page.locator('#weather-layer').evaluate("n=>n.classList.contains('lightning-flash')")
 page.screenshot(path=str(OUT/'storm.png'))
 page.clock.run_for(3000)
 assert page.evaluate("weatherAudio.some(x=>x.kind==='play'&&x.src.endsWith('/thunder.wav'))")
 assert page.request.get(BASE+'/assets/audio/thunder.wav').status==200
 page.locator('#nav [data-tab="profile"]').click()
 assert not page.locator('#weather-layer').evaluate("n=>n.classList.contains('lightning-flash')")
 assert page.evaluate("weatherAudio.filter(x=>x.src.endsWith('/thunder.wav')).at(-1).kind")=='pause'
 # Muting suppresses thunder and ambience. Reduced motion suppresses flashes.
 page.locator('#nav [data-tab="chat"]').click();page.emulate_media(reduced_motion='reduce')
 page.evaluate("localStorage.setItem('rd_ambience','off');window.weatherAudio=[]")
 mode('storm');page.clock.run_for(50000)
 assert not page.evaluate("weatherAudio.some(x=>x.kind==='play')")
 assert not page.locator('#weather-layer').evaluate("n=>n.classList.contains('lightning-flash')")
 mode('fog');assert page.locator('#view-chat').get_attribute('data-weather')=='fog'
 # Check both geometry and opacity: adjacent rectangles alone miss rounded transparent corners.
 for width,height in [(320,640),(390,844),(430,932),(390,510)]:
  page.set_viewport_size({'width':width,'height':height})
  page.locator('#input').focus();page.clock.run_for(400)
  assert page.locator('#nav').is_hidden()
  assert page.locator('#composer').is_visible()
  page.locator('#input').blur();page.clock.run_for(450)
  seam=page.evaluate("""()=>{const c=document.querySelector('#composer'),n=document.querySelector('#nav');
   return {gap:n.getBoundingClientRect().top-c.getBoundingClientRect().bottom,
   radius:getComputedStyle(n).borderTopLeftRadius,nav:getComputedStyle(n).backgroundColor,composer:getComputedStyle(c).backgroundColor};}""")
  assert abs(seam['gap'])<=1,seam
  assert seam['radius']=='0px' and seam['nav']==seam['composer']=='rgb(23, 16, 32)',seam
  page.locator('#input').blur()
 page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(OUT/'navigation-seam.png'))
 assert not errors,errors
 real=browser.new_page(viewport={'width':390,'height':844})
 real.goto(BASE+'/app?tab=chat');real.locator('#weather-layer').wait_for(state='attached')
 real.evaluate("""async()=>{const state=(await(await fetch('/audit/report')).json()).app;
 state.conversation={mode:'meeting',location:'park',weather:'snow'};RDWeather.update(state,true);}""")
 real.wait_for_function("Number(getComputedStyle(document.querySelector('#msgs .row.ai .bw'),'::before').opacity)>0")
 real.close()
 browser.close();print('Progressive snow, fresh messages, drying rain, thunder delay/muting, reduced motion and four viewport seams passed')

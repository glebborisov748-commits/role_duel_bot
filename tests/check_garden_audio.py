"""Run against the local serve_repair_audit.py fixture only."""
import os
from playwright.sync_api import sync_playwright

base = 'http://127.0.0.1:' + os.getenv('AUDIT_PORT', '8901')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':390,'height':820}, has_touch=True, is_mobile=True)
    page.set_default_timeout(8000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""
      window.sounds=[];
      const startBuffer=AudioBufferSourceNode.prototype.start;
      AudioBufferSourceNode.prototype.start=function(...args){
        if(this.buffer?.length>1){
          let peak=0;
          for(const x of this.buffer.getChannelData(0))peak=Math.max(peak,Math.abs(x));
          sounds.push([this.context.state,this.buffer.duration,peak]);
        }
        return startBuffer.apply(this,args);
      };
      const startTone=OscillatorNode.prototype.start;
      OscillatorNode.prototype.start=function(...args){
        sounds.push(['tone',this.frequency.value]);
        return startTone.apply(this,args);
      };
    """)
    assert page.request.post(base+'/audit/control', data={'reset_services':True,'farm_fixture':True}).ok
    page.goto(base+'/app?tab=activities')
    page.locator('.pd-activity-card[data-job="farm"]').tap()
    frame = page.frame_locator('#view-work iframe')
    plots = frame.locator('.farm-plot:has(.farm-thirsty-badge)')
    plots.first.wait_for()
    work = frame.locator('body').element_handle().owner_frame()
    page.evaluate("localStorage.setItem('rd_sound','off')")
    work.wait_for_function("document.querySelector('#sound-toggle').ariaPressed==='false'")
    page.evaluate("sounds=[]")
    plots.first.tap()
    page.wait_for_timeout(800)
    assert not page.evaluate('sounds'), page.evaluate('sounds')
    page.evaluate("localStorage.setItem('rd_sound','on')")
    work.wait_for_function("document.querySelector('#sound-toggle').ariaPressed==='true'")
    assert work.evaluate('RDSFX.ctx()===parent.RDSFX.ctx()')
    page.evaluate("RDSFX.ctx().suspend()")
    plots.first.tap()
    page.wait_for_timeout(900)
    audio = page.evaluate('sounds')
    assert len(audio)==1 and audio[0][0]=='running' and .4<audio[0][1]<1 and audio[0][2]>.6, audio
    page.route('**/assets/audio/waterplant*', lambda route: route.abort())
    page.evaluate("sounds=[]")
    work.evaluate("RDSFX.game('waterplant')")
    page.wait_for_timeout(500)
    fallback = page.evaluate('sounds')
    assert [s[0] for s in fallback]==['tone']*4, fallback  # Two oscillators per droplet
    print('Garden mute, resume, playback and fallback passed')
    assert not errors, errors
    browser.close()

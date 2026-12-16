"""Mobile shake coaching, tab alignment and one redemption on the audit server."""
import os
from playwright.sync_api import sync_playwright

base = 'http://127.0.0.1:' + os.getenv('AUDIT_PORT','8901')
video = os.getenv('CAN_VIDEO')
with sync_playwright() as pw:
    browser = getattr(pw, os.getenv('ENGINE','chromium'))
    b = browser.launch(**({'executable_path':'/usr/bin/chromium','args':['--no-sandbox']} if browser == pw.chromium else {}))
    size = {'width':390,'height':844}
    p = b.new_page(viewport=size,has_touch=True,is_mobile=True,
                   record_video_dir=video,record_video_size=size if video else None)
    errors, uses = [], []
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda r: uses.append(r.url) if r.url.endswith('/api/app/wake') else None)
    p.request.post(base+'/audit/control',data={'mode':'chat','tier':None})
    p.goto(base+'/app',wait_until='domcontentloaded')
    p.locator('#energy-action').tap()
    p.wait_for_selector('.energy-can-wrap')
    p.wait_for_timeout(1220)
    assert not p.locator('.energy-guide.visible').count()
    p.wait_for_selector('.energy-guide.visible.swipe',timeout=2600)
    p.wait_for_timeout(1050)
    p.mouse.move(190,460)
    p.mouse.down()
    for i in range(7):
        p.mouse.move(135 if i%2==0 else 225,460,steps=3)
        p.wait_for_timeout(100)
        if i % 2 == 0:
            assert p.locator('.can-bead').count() >= 7
            assert p.locator('.can-run').count() >= 2
        assert p.locator('.energy-marks').get_attribute('aria-valuenow') == str(i+1)
        p.wait_for_timeout(92)
    p.mouse.up()
    p.wait_for_selector('.energy-guide.visible.pull',timeout=2000)
    p.wait_for_timeout(580)
    ring = p.locator('.energy-ring').bounding_box()
    x,y = ring['x']+ring['width']/2, ring['y']+ring['height']/2
    p.mouse.move(x,y)
    p.mouse.down()
    p.mouse.move(x,y-70,steps=12)
    p.wait_for_selector('.can-opened',timeout=1800)
    p.mouse.up()
    assert p.evaluate("""()=>{
      const spray=document.querySelector('.soda-spray').getBoundingClientRect();
      const hole=document.querySelector('.soda-hole').getBoundingClientRect();
      return Math.abs(spray.x+spray.width/2-hole.x-hole.width/2)<5 &&
             Math.abs(spray.y+spray.height*136/210-hole.y-hole.height/2)<5
    }""")
    p.locator('.energy-ritual').wait_for(state='detached',timeout=4000)
    assert not errors and len(uses)==1,(errors,uses)
    p.close()
    b.close()
    print('Shake, droplets, pull, foam alignment and single redemption passed')

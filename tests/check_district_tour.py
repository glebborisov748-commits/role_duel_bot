"""The complete revised tutorial makes no purchases; safe controls and sound survive reloads."""
from playwright.sync_api import sync_playwright

BASE='http://127.0.0.1:8901'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844})
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.request.post(BASE+'/audit/control',data={'reset_services':True,'tour':True,'avatar_ready':True})
    before=page.request.get(BASE+'/audit/report').json()
    page.goto(BASE+'/app?tab=chat')
    page.wait_for_selector('.rd-tour[data-step="0"]')
    actions={2:('#nav [data-tab="places"]',None),4:('#nav [data-tab="activities"]',None),
             6:('#nav [data-tab="shop"]',None),7:('#section-shortcuts [data-destination="wardrobe"]',None),8:('#section-shortcuts [data-destination="shop"]',None),
             9:('[data-category="drinks"]','#view-shop iframe'),11:('#nav [data-tab="profile"]',None),
             14:('#nav [data-tab="chat"]',None)}
    for step in range(15):
        page.wait_for_selector('.rd-tour[data-step="'+str(step)+'"]')
        if step in actions:
            selector,frame=actions[step]
            target=page.frame_locator(frame).locator(selector) if frame else page.locator(selector)
            target.click()
        else:
            page.locator('.tour-next').click()
    page.wait_for_selector('.rd-tour',state='detached')
    after=page.request.get(BASE+'/audit/report').json()
    assert before['app']['stats']['bucks']==after['app']['stats']['bucks']
    assert before['app']['stats']['energizers']==after['app']['stats']['energizers']
    assert before['photos']==after['photos']
    assert after['app']['settings']['tour_seen']
    page.evaluate("localStorage.setItem('rd_sound','off')")
    page.goto(BASE+'/work?game=farm')
    page.wait_for_selector('#sound-toggle')
    assert page.locator('#sound-toggle').inner_text()=='🔇'
    assert page.evaluate('RDSFX.out().gain.value')==0
    page.locator('#sound-toggle').click()
    page.reload()
    page.wait_for_selector('#sound-toggle')
    assert page.locator('#sound-toggle').inner_text()=='🔊'
    page.set_viewport_size({'width':320,'height':568})
    page.goto(BASE+'/app?tab=profile')
    page.wait_for_selector('#staff-panel-open')
    page.evaluate("document.documentElement.style.setProperty('--tg-safe-area-inset-top','24px');document.documentElement.style.setProperty('--tg-content-safe-area-inset-top','88px')")
    page.locator('#staff-panel-open').click()
    page.wait_for_selector('.pd-service-state')
    page.wait_for_timeout(300)
    sheet=page.locator('.pd-sheet').bounding_box()
    close=page.get_by_role('button',name='Закрыть',exact=True).bounding_box()
    assert sheet['y']>=112 and sheet['y']+sheet['height']<=568
    assert close['y']>=112 and close['width']>=44 and close['height']>=44
    page.screenshot(path='/workspace/previews/district/staff-short.png')
    assert not errors,errors
    browser.close()
    print('District tour passed: all 15 steps, zero purchases, sound persists/mutes audio, short-screen safe staff dialog.')

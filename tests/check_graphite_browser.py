"""Run against the isolated serve_repair_audit fixture."""
import os
from playwright.sync_api import sync_playwright, expect

base = os.getenv("RD_AUDIT_URL", "http://127.0.0.1:8901")
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.request.post(base+'/audit/control', data={'winter_date':'2026-12-28','tier':'elite'})
    page.goto(base+'/app?tab=chat', wait_until='domcontentloaded')
    page.wait_for_timeout(910)
    page.screenshot(path='/tmp/rdstart.png')
    page.wait_for_selector('#startup',state='detached')
    expect(page.locator('.rd-lights')).to_be_visible()
    page.screenshot(path='/tmp/rdchat.png')
    headers={'X-Telegram-Init-Data':page.evaluate('Telegram.WebApp.initData')}
    def rate(**payload):
        return page.request.post(base+'/api/app/reply-rating',headers=headers,data=payload)
    guest = browser.new_context()
    guest.add_cookies([{'name':'audit_uid','value':'5255398251','url':base}])
    guest_page = guest.new_page()
    guest_page.request.post(base+'/audit/control', data={'uid':5255398251})
    guest_page.goto(base+'/app', wait_until='domcontentloaded')
    guest_page.wait_for_function('window.Telegram?.WebApp?.initData')
    forbidden = guest_page.request.post(base+'/api/app/reply-rating',
        headers={'X-Telegram-Init-Data':guest_page.evaluate('Telegram.WebApp.initData')},
        data={'report':True})
    assert forbidden.status == 403
    guest.close()
    assert rate(id='u0',score=3).status==400
    assert rate(id='a0',score=6).status==400
    assert rate(id='a0',score=4).ok
    assert rate(id='a0',score=4,note='Проверка').ok
    assert rate(report=True).json()['counts'][3]==1
    page.locator('#input').fill('Снег')
    page.wait_for_selector('#composer.snow-spent')
    page.evaluate('RDChatAtmosphere.refill()')
    expect(page.locator('#composer.snow-spent')).to_have_count(0)
    page.locator('#input').fill('')
    page.evaluate('RDUI.energyPurchase(6)')
    expect(page.locator('.ion-receipt img')).to_have_count(3)
    expect(page.locator('.ion-receipt strong')).to_have_text('+6')
    page.locator('.ion-receipt').click()
    expect(page.locator('.ion-receipt')).to_have_count(0)
    page.locator('#nav [data-tab="activities"]').click()
    page.wait_for_timeout(570)
    page.screenshot(path='/tmp/rdgames.png')
    page.locator('#nav [data-tab="profile"]').click()
    toggle = page.locator('#view-profile .sw .tg').nth(1)
    toggle.scroll_into_view_if_needed()
    before = toggle.bounding_box()['y']
    toggle.click()
    page.wait_for_timeout(500)
    assert abs(toggle.bounding_box()['y'] - before) <= 1
    page.locator('#reply-report').click()
    expect(page.locator('.rd-chart')).to_contain_text('Проверка')
    page.locator('.rd-hide').click()
    page.wait_for_selector('.rd-sheet',state='detached')
    page.locator('#profile-support').click()
    page.wait_for_timeout(650)
    page.screenshot(path='/tmp/rdsupport.png')
    header=page.locator('.rd-sheet > header').bounding_box()
    page.mouse.move(160,header['y']+15)
    page.mouse.down()
    page.mouse.move(160,header['y']+155,steps=10)
    page.mouse.up()
    page.wait_for_selector('.rd-sheet',state='detached')
    assert not errors, errors
    browser.close()

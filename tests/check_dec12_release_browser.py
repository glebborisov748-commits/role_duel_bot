"""Mobile release paths with Telegram and payment providers replaced by the audit fixture."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8901'
OUT = Path('/workspace/previews/dec12-release')
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    page.set_default_timeout(10000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def reset(**values):
        assert page.request.post(BASE + '/audit/control', data={'winter_date': '2026-12-12', **values}).ok

    def request(path, **values):
        headers = {'X-Telegram-Init-Data': page.evaluate('Telegram.WebApp.initData')}
        return page.request.post(BASE + path, headers=headers, data=values).json()

    reset(tier=None, energy=0, energizers=0)
    page.goto(BASE + '/app?tab=profile')
    page.locator('#profile-premium').click()
    assert page.locator('#sheet .tier[data-plan]').count() == 4
    code = page.locator('.welcome-promo code').text_content().strip()
    assert code.startswith('PRO-')
    assert not request('/api/app/invoice', payload='subscribe_pro_welcome')['ok']
    assert not request('/api/app/settings', welcome_code='PRO-INVALID')['ok']
    page.locator('.welcome-promo summary').click()
    page.locator('.welcome-promo').get_by_role('button', name='Вставить').click()
    page.locator('.welcome-promo').get_by_role('button', name='Применить').click()
    page.locator('.welcome-promo').get_by_role('button', name='179 → 119', exact=False).click()
    page.wait_for_function('window.__invoices && window.__invoices.length === 1')
    page.screenshot(path=str(OUT / 'premium.png'))

    reset(tier='elite')
    page.reload()
    page.locator('#profile-premium').click()
    assert page.locator('.elite-active').is_visible()
    assert page.locator('#sheet .tier[data-plan]').count() == 0

    reset(tier='standard')
    page.reload()
    page.locator('#profile-premium').click()
    assert page.locator('#sheet [data-plan="standard"]').get_by_text('Этот тариф уже активен').is_visible()
    assert page.get_by_text('Улучшить до PRO').is_visible()

    reset(tier=None, energizers=0)
    page.goto(BASE + '/app?tab=chat')
    page.locator('#energy-action').click()
    page.get_by_role('heading', name='Энергетики закончились').wait_for()
    page.locator('#sheet-box').get_by_role('button', name='Энергетики в магазине').click()
    shop = page.frame_locator('#view-shop iframe')
    shop.locator('.tab[data-category="energizer"].active').wait_for()

    page.locator('#nav [data-tab="chat"]').click()
    assert page.locator('#view-chat').get_attribute('data-season-snow') == 'true'
    assert page.locator('#weather-switch').count() == 0
    assert request('/api/app/settings', starter_setting='home')['ok']
    page.reload()
    page.locator('#view-chat.comic').wait_for()
    assert page.locator('#view-chat').get_attribute('data-weather') == 'clear'
    assert not page.locator('#ambience-toggle').is_visible()
    assert request('/api/app/settings', starter_setting='walk')['ok']
    page.reload()
    page.locator('#ambience-toggle').wait_for(state='attached')
    weather = page.locator('#view-chat').get_attribute('data-weather')
    assert weather in {'snow', 'wind', 'fog', 'rain', 'storm', 'clear', 'sunny'}
    page.locator('#ambience-toggle').click()
    assert page.locator('#view-chat').get_attribute('data-weather') == weather
    assert page.locator('#ambience-toggle').get_attribute('aria-pressed') == 'false'
    page.locator('#input').fill('Как здесь сегодня?')
    page.locator('#send').click()
    page.locator('.chat-message-part span[style*="spoken-letter"]').first.wait_for()
    assert page.locator('.chat-flight-card').count() == 0
    page.screenshot(path=str(OUT / 'meeting.png'))

    assert page.request.post(BASE + '/audit/control', data={'preserve_user':True,'illness':'cold'}).ok
    page.goto(BASE + '/app?tab=chat')
    page.locator('#view-chat[data-weather="clear"].on').wait_for()
    assert not page.locator('#view-chat.comic').count()
    assert not request('/api/app/settings', starter_setting='walk')['ok']
    assert not request('/api/app/journey', action='catalog', offer_id='catalog', destination='park')['ok']
    assert not request('/api/buy', category='food', key='water')['ok']
    page.locator('#nav [data-tab="places"]').click()
    page.get_by_role('button', name='Аптека', exact=True).click()
    shop = page.frame_locator('#view-shop iframe')
    shop.locator('.tab[data-category="medicine"].active').wait_for()
    assert shop.locator('.tab[data-category="food"],.tab[data-category="drinks"]').count() == 0
    assert shop.locator('#stats .store-stat').count() == 3
    assert shop.locator('#stats [data-stat="mood"]').is_visible()

    reset(romance_fixture=True)
    page.goto(BASE + '/app?tab=hot')
    page.locator('.scene-balance').wait_for()
    assert page.locator('.scene-option-art').count() >= 5
    assert '10' in page.locator('.scene-balance').inner_text() or int(page.locator('.scene-balance').inner_text().split()[-1]) >= 10

    def seed_maze(route):
        response = route.fetch()
        html = response.text().replace('var mode=eligible[Math.floor(Math.random()*eligible.length)];', "var mode='maze';")
        html = html.replace('var rotate=Math.floor(Math.random()*4),mirror=Math.random()<.5;', 'var rotate=0,mirror=false;')
        route.fulfill(response=response, body=html)

    page.route('**/work?**', seed_maze)
    page.goto(BASE + '/work?game=clicker')
    page.locator('.wire-maze .terminal').first.wait_for()
    assert page.locator('.wire-maze .terminal').count() == 8
    assert page.locator('.wire-maze .obstacle').count() == 14
    page.screenshot(path=str(OUT / 'wires.png'))

    def trace(cells):
        positions = [page.locator(f'.wire-maze [data-cell="{cell}"]').bounding_box() for cell in cells]
        center = [(box['x'] + box['width']/2, box['y'] + box['height']/2) for box in positions]
        page.mouse.move(*center[0])
        page.mouse.down()
        for point in center[1:]:
            page.mouse.move(*point, steps=4)
        page.mouse.up()

    trace([0, 1, 2])
    assert page.locator('.wire-maze polyline').count() == 0
    trace([0, 1, 2, 9, 16, 15, 22])
    trace([6, 5, 12, 11, 18, 19, 26])
    trace([28, 29, 30, 37, 44, 45])
    with page.expect_response(lambda response: response.url.endswith('/api/work/hit')) as payout:
        trace([48, 41, 40, 39, 32, 31])
    assert payout.value.json()['awarded'] > 0
    page.goto(BASE + '/app?tab=profile&staff=1')
    page.get_by_role('dialog').wait_for()
    before = page.request.get(BASE + '/audit/report').json()['app']['stats']['bucks']
    page.get_by_role('button', name='Баксы +1 000', exact=True).click()
    page.get_by_text('Сохранено', exact=True).wait_for()
    assert page.request.get(BASE + '/audit/report').json()['app']['stats']['bucks'] == before + 1000
    before = page.request.get(BASE + '/audit/report').json()['photos']
    page.get_by_role('button', name='Фото +1', exact=True).click()
    page.wait_for_function("document.querySelector('.pd-staff p[role=\"status\"]')?.textContent==='Сохранено'")
    assert page.request.get(BASE + '/audit/report').json()['photos'] == before + 1
    before_reset = page.request.get(BASE + '/audit/report').json()['app']
    page.get_by_text('Сброс персонажа', exact=True).click()
    page.once('dialog', lambda dialog: dialog.accept())
    page.get_by_role('button', name='Сбросить себя', exact=True).click()
    page.wait_for_function("!document.querySelector('dialog.pd-sheet')")
    after_reset = page.request.get(BASE + '/audit/report').json()['app']
    assert after_reset['messages'] == []
    assert after_reset['stats']['bucks'] == before_reset['stats']['bucks']
    assert after_reset['subscription'] == before_reset['subscription']
    assert not errors, errors
    print('Browser passed welcome promo, Elite and Standard, energy shop, indoor and outdoor weather, speech and paid circuit board.')

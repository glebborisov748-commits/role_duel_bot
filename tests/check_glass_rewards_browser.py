"""Meeting speech surfaces and actual wheel receipts on the signed audit fixture."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8901'
OUT = Path('/workspace/previews/glass-rewards')
OUT.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    page.set_default_timeout(10000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    assert page.request.post(BASE + '/audit/control', data={'winter_date':'2026-12-12'}).ok
    page.goto(BASE + '/app?tab=chat')
    page.locator('#energy-action').wait_for()
    before = page.request.get(BASE + '/audit/report').json()['app']['stats']
    page.locator('#energy-action').click()
    assert page.locator('.energy-direct,.energy-shake-caption,.energy-hint').count() == 0
    can = page.locator('.energy-ritual-can').bounding_box()
    x, y = can['x'] + can['width']/2, can['y'] + can['height']/2
    page.mouse.move(x, y); page.mouse.down()
    for i in range(7):
        page.wait_for_timeout(340)
        page.mouse.move(x + (40 if i % 2 else -40), y)
    page.mouse.up()
    page.wait_for_function("!document.querySelector('.energy-ring').disabled")
    page.wait_for_timeout(650)
    ring = page.locator('.energy-ring').bounding_box()
    page.mouse.move(ring['x'] + ring['width']/2, ring['y'] + ring['height']/2)
    page.mouse.down(); page.mouse.move(ring['x'] + ring['width']/2, ring['y'] + ring['height']/2 - 85)
    page.wait_for_timeout(450); page.mouse.up()
    page.locator('.energy-ritual').wait_for(state='detached')
    after = page.request.get(BASE + '/audit/report').json()['app']['stats']
    assert after['energy'] > before['energy']
    assert after['energizers'] == before['energizers'] - 1
    assert 'выпил энергетик' not in page.locator('#toast').text_content()

    headers = {'X-Telegram-Init-Data':page.evaluate('Telegram.WebApp.initData')}
    assert page.request.post(BASE+'/api/app/settings',headers=headers,data={'starter_setting':'walk'}).json()['ok']
    page.reload()
    page.locator('#view-chat.comic .meeting-dialogue').first.wait_for()
    bubble = page.locator('.meeting-dialogue').last
    assert bubble.locator('.spoken-line').count() == 1
    assert bubble.locator('.chat-stage-direction').count() == 1
    assert bubble.evaluate("n=>getComputedStyle(n).backgroundImage") == 'none'
    assert bubble.locator('.spoken-line').evaluate("n=>getComputedStyle(n).backdropFilter") == 'blur(12px)'
    assert page.locator('.row.me .spoken-line').count() == 1
    page.locator('#location-backdrop.visible').wait_for()
    assert page.locator('#location-backdrop').evaluate("n=>getComputedStyle(n).zIndex")=='0'
    page.wait_for_timeout(650)
    assert bubble.evaluate("n=>getComputedStyle(n,'::after').content")== 'none'
    assert not page.locator('#h-name').is_visible()
    assert page.locator('#photo-count').text_content().isdigit()
    assert page.locator('#winter-chat').evaluate("n=>getComputedStyle(n,'::after').content") == 'none'
    page.locator('#input').fill('Как здесь сегодня?'); page.locator('#send').click()
    page.wait_for_function("document.querySelectorAll('[data-speaking]').length > 0")
    page.wait_for_function("!document.querySelector('#send').disabled")
    old = page.locator('.row.ai').last
    old_key = old.get_attribute('data-render-key')
    page.locator('#input').fill('Продолжим прогулку'); page.locator('#send').click()
    page.wait_for_function("key => {const n = [...document.querySelectorAll('.row.ai')].find(n=>n.dataset.renderKey===key); return n && !n.querySelector('[data-speaking]');}", arg=old_key)
    page.wait_for_function("!document.querySelector('#send').disabled")
    page.locator('#input').focus()
    assert page.locator('.keyboard-dismiss').bounding_box()['height'] <= 30
    assert not page.locator('#nav').is_visible()
    page.locator('#msgs').evaluate("n=>{n.dispatchEvent(new TouchEvent('touchstart',{touches:[new Touch({identifier:1,target:n,clientY:100})]}));n.dispatchEvent(new TouchEvent('touchmove',{touches:[new Touch({identifier:1,target:n,clientY:140})]}));}")
    assert page.evaluate("document.activeElement.id !== 'input'")
    assert page.locator('#nav').is_visible()
    page.screenshot(path=str(OUT/'meeting.png'))

    page.goto(BASE + '/spin')
    page.locator('#actions .action-btn').first.wait_for()
    page.screenshot(path=str(OUT/'wheel.png'))
    with page.expect_response(lambda response:response.url.endswith('/api/spin/free')) as pending:
        page.locator('#actions .action-btn').first.click()
    result = pending.value.json()
    assert result['ok']
    page.locator('#result-banner.reward-receipt').wait_for()
    expected=page.evaluate(r"text=>text.replace(/[\p{Extended_Pictographic}\uFE0F*]/gu,'').replace(/\s+/g,' ').trim()",result['result_text'])
    assert page.locator('.reward-copy strong').text_content() == expected
    assert page.locator('.awarded-sector').count() == 1
    assert page.locator('.awarded-sector').evaluate("n=>Number(n.style.getPropertyValue('--sector'))") == result['prize_index']
    prize = result['state']['prizes'][result['prize_index']]
    if prize['kind'] in result['state']['reward_balances']:
        assert page.locator('.reward-total').count() == 1
    actual = page.request.get(BASE+'/audit/report').json()
    assert result['state']['reward_balances']['bucks'] == actual['app']['stats']['bucks']
    assert result['state']['reward_balances']['photos'] == actual['photos']
    page.screenshot(path=str(OUT/'reward.png'))
    assert not errors, errors
    browser.close()
    print('Glass meeting dialogue, silent energizer confirmation and actual wheel reward receipts passed')

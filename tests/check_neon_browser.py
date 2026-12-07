"""Real mobile controls with generated art, wire dragging and one-use energy."""
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8901'
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def reset(**values):
        page.request.post(BASE + '/audit/control', data={'mode': 'chat', **values})

    for width in (320, 390, 430):
        page.set_viewport_size({'width': width, 'height': 844})
        reset(farm_fixture=True, fertilizer_fixture=True)
        page.goto(BASE + '/work?game=farm')
        page.locator('#tab-farm').click()
        page.wait_for_selector('.neon-bed')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert 'neon_garden.webp' in page.locator('#farm-plots').evaluate('(e)=>getComputedStyle(e).backgroundImage')
        for plant in page.locator('.farm-plant').all():
            root = plant.bounding_box()
            bed = plant.locator('..').bounding_box()
            assert bed['y'] <= root['y'] + root['height'] <= bed['y'] + bed['height']
        page.locator('.fertilizer-dock summary').click()
        page.wait_for_function('document.querySelector(".fertilizer-card").matches(":modal")')
        page.locator('.fertilizer-close').click()
        if width == 390:
            page.locator('#game-farm').screenshot(path='/tmp/neon-farm-live.png')

        reset()
        page.goto(BASE + '/app')
        page.wait_for_selector('#energy-action')
        before = page.request.get(BASE + '/audit/report').json()['app']['stats']
        page.locator('#energy-action').click()
        assert page.locator('.energy-direct').is_visible()
        assert page.locator('.energy-marks').get_attribute('aria-valuenow') == '0'
        can = page.locator('.energy-ritual-can').bounding_box()
        x, y = can['x'] + can['width']/2, can['y'] + can['height']/2
        page.mouse.move(x, y)
        page.mouse.down()
        for i in range(7):
            page.mouse.move(x + (40 if i % 2 == 0 else -40), y)
            page.wait_for_timeout(340)
        page.mouse.up()
        assert page.locator('.energy-marks').get_attribute('aria-valuenow') == '7'
        assert 'Готово' in page.locator('.energy-shake-caption').inner_text()
        caption = page.locator('.energy-shake-caption').bounding_box()
        page.wait_for_timeout(500)
        assert page.locator('.energy-shake-caption').bounding_box()['y'] == caption['y']
        if width == 390:
            page.screenshot(path='/tmp/neon-energy-ready.png')
        page.locator('.energy-direct').click()
        page.wait_for_selector('.energy-ritual', state='detached')
        after = page.request.get(BASE + '/audit/report').json()['app']['stats']
        assert after['energizers'] == before['energizers'] - 1
        assert after['energy'] == min(before['energy_max'], before['energy'] + 78)

    reset()
    page.goto(BASE + '/work')
    page.wait_for_selector('#tab-clicker')
    for _ in range(15):
        page.locator('#tab-farm').click()
        page.locator('#tab-clicker').click()
        if page.locator('#hacker-wires.active').count():
            break
    page.wait_for_selector('#hacker-wires.active')
    inlet = page.locator('.hacker-wire-end').first
    shape = inlet.inner_text()
    socket = page.locator('.hacker-wire-socket').filter(has_text=shape)
    start, end = inlet.bounding_box(), socket.bounding_box()
    page.mouse.move(start['x'] + start['width']/2, start['y'] + start['height']/2)
    page.mouse.down()
    page.mouse.move((start['x']+end['x'])/2, start['y']+65, steps=10)
    page.mouse.move(end['x']+end['width']/2, end['y']+end['height']/2, steps=10)
    page.mouse.up()
    page.wait_for_selector('.hacker-wire-end.connected')
    page.wait_for_function('document.querySelectorAll("#hacker-wires-svg path").length===3')
    assert page.locator('#hacker-wires-svg path').count() == 3
    page.set_viewport_size({'width': 320, 'height': 844})
    page.wait_for_timeout(300)
    assert page.locator('#hacker-wires-svg path').count() == 3
    page.locator('#hacker-wires').screenshot(path='/tmp/neon-wire-live.png')

    reset()
    page.goto(BASE + '/app')
    page.wait_for_selector('#input')
    page.evaluate("""async()=>await fetch('/api/app/send',{method:'POST',headers:{'Content-Type':'application/json','X-Telegram-Init-Data':Telegram.WebApp.initData},body:JSON.stringify({text:'Мы уже сидим в кафе'})})""")
    page.wait_for_timeout(600)
    page.reload()
    page.wait_for_selector('#view-chat.comic')
    for side in ('ai', 'me'):
        bubble = page.locator('#msgs .row.' + side + ' .bub').first
        assert 'meeting_cloud.webp' in bubble.evaluate('(e)=>getComputedStyle(e,"::before").backgroundImage')
        assert float(bubble.evaluate('(e)=>getComputedStyle(e,"::before").opacity')) < 1
    page.set_viewport_size({'width': 390, 'height': 844})
    page.wait_for_timeout(650)
    page.screenshot(path='/tmp/neon-clouds-live.png')
    assert not errors, errors
    browser.close()
    print('Neon mobile passed:320/390/430 garden and dialogs;7shakes/one-use energy;real wire drag/rescale;translucent clouds for both roles.')

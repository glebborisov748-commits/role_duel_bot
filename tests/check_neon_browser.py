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
        assert 'garden_courtyard.webp' in page.locator('#farm-plots').evaluate('(e)=>getComputedStyle(e).backgroundImage')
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
        if width == 390:
            lid = page.locator('.energy-ring').bounding_box()
            page.mouse.move(lid['x'] + lid['width']/2, lid['y'] + lid['height']/2)
            page.mouse.down()
            page.mouse.move(lid['x'] + lid['width']/2, lid['y'] + lid['height']/2 - 65, steps=6)
            page.wait_for_timeout(450)
            page.mouse.up()
        else:
            page.locator('.energy-direct').click()
        page.wait_for_selector('.energy-ritual', state='detached')
        after = page.request.get(BASE + '/audit/report').json()['app']['stats']
        assert after['energizers'] == before['energizers'] - 1
        assert after['energy'] == min(before['energy_max'], before['energy'] + 78)

    # Five plots use a shared care panel. A dropped response must leave a retry.
    page.set_viewport_size({'width': 390, 'height': 844})
    reset(farm_full_fixture=True, fertilizer_fixture=True)
    page.goto(BASE + '/work?game=farm')
    page.locator('#tab-farm').click()
    page.wait_for_selector('.farm-plot[data-slot="4"]')
    assert page.locator('.farm-plot').count() == 5
    assert page.locator('.farm-detail').count() == 1
    page.locator('.farm-plot[data-slot="2"]').click()
    page.route('**/api/work/farm/water', lambda route: route.abort(), times=1)
    page.get_by_role('button', name='Полить', exact=True).click()
    page.wait_for_selector('.farm-error[role="alert"]')
    assert page.get_by_role('button', name='Полить', exact=True).is_enabled()
    assert page.locator('.farm-plot[data-slot="2"]').get_attribute('aria-pressed') == 'true'
    page.get_by_role('button', name='Полить', exact=True).click()
    page.wait_for_function("document.querySelector('.farm-detail .farm-actions button').textContent==='Полито'")
    assert not page.locator('.farm-error').count()
    page.locator('.farm-detail-close').click()
    page.locator('.farm-plot[data-slot="0"]').click()
    before = page.request.get(BASE + '/audit/report').json()['work']['bucks']
    promised = int(page.locator('.farm-detail .farm-actions button').first.inner_text().split('+')[-1])
    page.locator('.farm-detail .farm-actions button').first.click()
    page.wait_for_function("document.querySelector('.farm-plot[data-slot=\"0\"]').classList.contains('empty-bed')")
    assert page.request.get(BASE + '/audit/report').json()['work']['bucks'] == before + promised
    page.get_by_role('button', name='Выбрать семена', exact=True).click()
    page.wait_for_selector('#farm-crop-picker:modal')
    page.locator('.farm-crop-option').first.click()
    page.wait_for_selector('.farm-plot[data-slot="0"][data-crop="carrot"]')
    page.wait_for_timeout(600)
    page.locator('#game-farm').screenshot(path='/tmp/neon-farm-five.png')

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
        tail = bubble.evaluate('''(e)=>{
            const style = getComputedStyle(e, '::after');
            return {position: style.position, width: style.width, left: style.left, right: style.right};
        }''')
        assert tail['position'] == 'absolute' and tail['width'] == '10px'
        assert tail['left' if side == 'ai' else 'right'] == ('10px' if side == 'ai' else '9px')
    page.set_viewport_size({'width': 390, 'height': 844})
    page.wait_for_timeout(650)
    page.screenshot(path='/tmp/neon-clouds-live.png')
    # Long dialogue wraps inside the bubble while the comic tail keeps its size.
    first = page.locator('#msgs .row.ai .bub').first
    first.evaluate('(e)=>e.textContent="Тихая прогулка по парку. ".repeat(12)')
    page.add_style_tag(content='#msgs .bub{font-size:26px!important;line-height:1.55!important}')
    assert first.evaluate('(e)=>getComputedStyle(e,"::after").width') == '10px'
    assert first.evaluate('(e)=>{let r=document.createRange();r.selectNodeContents(e);let t=r.getBoundingClientRect(),b=e.getBoundingClientRect();return t.left>=b.left+10&&t.right<=b.right-10&&t.top>=b.top+8&&t.bottom<=b.bottom-8}')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    # Telegram's reserved chrome must not cover the close control on a short screen.
    page.set_viewport_size({'width': 320, 'height': 568})
    page.evaluate("document.documentElement.style.setProperty('--tg-safe-area-inset-top','24px');document.documentElement.style.setProperty('--tg-content-safe-area-inset-top','88px')")
    page.locator('#energy-action').click()
    close = page.locator('.energy-close').bounding_box()
    assert close['y'] >= 112 and close['width'] >= 44 and close['height'] >= 44
    meter = page.locator('.energy-marks').bounding_box()
    can = page.locator('.energy-can-wrap').bounding_box()
    caption = page.locator('.energy-shake-caption').bounding_box()
    direct = page.locator('.energy-direct').bounding_box()
    assert meter['y'] + meter['height'] <= can['y']
    assert can['y'] + can['height'] <= caption['y']
    assert caption['y'] + caption['height'] <= direct['y']
    assert direct['y'] + direct['height'] <= 568
    page.screenshot(path='/tmp/neon-energy-short.png')
    page.locator('.energy-close').click()
    assert not page.locator('.energy-ritual').count()
    assert not errors, errors
    browser.close()
    print('Neon mobile passed:320/390/430 garden and dialogs;five plots/water retry/harvest/plant;7 shakes, actual lid pull and one-use energy;short screen/Telegram safe area;wire drag/rescale;both cloud roles and large text.')

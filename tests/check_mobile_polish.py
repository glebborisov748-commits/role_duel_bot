"""Exercise the reported mobile regressions against serve_repair_audit.py."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8901'
OUT = Path('/workspace/previews/mobile-polish')
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 820})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def reset(**kwargs):
        assert page.request.post(BASE + '/audit/control', data={'reset_services': True, **kwargs}).ok

    reset()
    page.goto(BASE + '/app?tab=profile')
    page.locator('#profile-romance').wait_for()
    assert page.locator('#profile-romance').bounding_box()['y'] < page.locator('#view-profile .hero').bounding_box()['y']
    page.locator('#profile-premium').click()
    for package in ('subscribe_pro', 'subscribe_super', 'subscribe_elite'):
        for suffix in ('', '_week'):
            plan = page.locator(f'#sheet-box [data-payload="{package}{suffix}"]')
            assert plan.is_visible()
            assert plan.is_disabled() == (package != 'subscribe_super')
    page.screenshot(path=str(OUT / 'premium.png'))
    page.locator('.premium-heading button').click()
    page.locator('#nav [data-tab="places"]').click()
    page.locator('.pd-place-card').filter(has_text='Париж').click()
    page.get_by_role('button', name='К билетам в магазине').click()
    shop = page.frame_locator('#view-shop iframe')
    shop.locator('#tabs [data-category="event"].active').wait_for()
    assert shop.locator('#tabs :is([data-category="tickets"], [data-category="date"])').count() == 0
    assert shop.locator('#tabs').evaluate("tabs => getComputedStyle(tabs).display === 'grid' && tabs.scrollWidth <= tabs.clientWidth")
    shop.locator('.ticket-card img[src="/assets/outing_pass_paris.webp"]').wait_for()
    for tile in shop.locator('#stats .store-stat').all():
        assert tile.locator('img').count() == 1
    page.wait_for_function("document.querySelector('#view-shop iframe').contentDocument.querySelector('.ticket-card img').naturalWidth > 0")
    page.screenshot(path=str(OUT / 'store.png'))

    for width in (320, 390, 430):
        reset(farm_fixture=True, fertilizer_fixture=True)
        page.set_viewport_size({'width': width, 'height': 760})
        page.goto(BASE + '/app?tab=activities')
        page.locator('.pd-activity-card[data-job="farm"]').click()
        work = page.frame_locator('#view-work iframe')
        work.locator('.fertilizer-dock summary').click()
        dialog = work.locator('#farm-fertilizer-dialog:modal')
        dialog.wait_for()
        assert dialog.evaluate('d => d.parentNode === d.ownerDocument.body')
        assert dialog.evaluate('''d => {
          const r=d.getBoundingClientRect();
          return d.contains(d.ownerDocument.elementFromPoint(r.left+r.width/2,r.top+24));
        }''')
        if width == 390:
            page.screenshot(path=str(OUT / 'fertilizer.png'))
        dialog.locator('.fertilizer-close').click()
        page.locator('#view-work iframe').evaluate('''f => {
          f.contentWindow.__farmImpacts = 0;
          f.contentWindow.RDSFX.impact = () => ++f.contentWindow.__farmImpacts;
        }''')
        work.locator('.farm-plot[data-slot="0"]').click()
        work.locator('.farm-splash i').first.wait_for()
        work.locator('.farm-splash').wait_for(state='detached')
        assert page.locator('#view-work iframe').evaluate('f => f.contentWindow.__farmImpacts') == 0

    reset()
    page.set_viewport_size({'width': 390, 'height': 820})
    page.goto(BASE + '/app?tab=chat')
    page.locator('#energy-action').wait_for()
    before = page.request.get(BASE + '/audit/report').json()['app']['stats']
    page.locator('#energy-action').click()
    page.locator('.energy-direct').click()
    page.locator('.energy-foam i').first.wait_for()
    page.locator('.energy-ritual').wait_for(state='detached')
    page.locator('#h-en .energy-gain-label').wait_for()
    report = page.request.get(BASE + '/audit/report').json()['app']['stats']
    assert report['energizers'] == before['energizers'] - 1 and report['energy'] > before['energy']
    page.wait_for_function("!document.querySelector('.energy-gain-label')")
    page.evaluate("window.rdOpenTab('/spin')")
    wheel = page.frame_locator('#view-spin iframe')
    wheel.locator('.wheel-prize img').first.wait_for()
    assert wheel.locator('.wheel-prize img').count() >= 10
    assert wheel.locator('.wheel-slot').count() == wheel.locator('.wheel-prize').count()
    notice = page.locator('#toast.on button')
    if notice.is_visible():
        notice.click()
    page.screenshot(path=str(OUT / 'wheel.png'))
    page.goto(BASE + '/play')
    city = page.locator('.game-shelf [data-game="cities"]')
    city.locator('img[src="/assets/game_menu_cities.webp"]').wait_for()
    page.wait_for_function("document.querySelector('.game-shelf [data-game=cities] img').naturalWidth > 0")
    assert page.locator('.game-shelf .arcade-tile').count() == 6
    page.screenshot(path=str(OUT / 'games.png'))
    assert not errors, errors
    browser.close()
    print('Mobile polish passed: visible plans, unified ticket shop, isolated fertilizer modal, no watering impact, animated can and illustrated wheel.')

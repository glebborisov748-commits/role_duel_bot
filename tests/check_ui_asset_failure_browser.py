"""Essential counters survive an unavailable optional animation asset."""
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8901'
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.route('**/assets/ui_motion.js', lambda route: route.abort())
    page.goto(BASE + '/app')
    page.wait_for_selector('#h-bucks .resource-count')
    assert page.locator('#h-bucks .resource-count').inner_text().strip()
    assert page.locator('#full').is_hidden()
    page.locator('#nav [data-tab="shop"]').click()
    shop = page.frame_locator('#view-shop iframe')
    shop.locator('#items .card').first.wait_for()
    assert shop.locator('#stats').inner_text().strip()
    assert not errors, errors
    browser.close()
    print('Blocked animation asset: chat and embedded store remain usable.')

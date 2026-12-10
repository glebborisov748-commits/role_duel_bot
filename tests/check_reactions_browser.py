"""Check real saved reactions and changing animation frames against serve_repair_audit.py."""
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8901'

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    assert page.request.post(BASE + '/audit/control', data={'reset_services': True}).ok
    page.goto(BASE + '/app?tab=chat')
    reply = page.locator('#msgs .row.ai .bub').last
    reply.wait_for()

    for emoji in ('✨', '🔥', '🎉', '💖'):
        reply.press('Enter')
        page.get_by_role('button', name=emoji + ' PRO', exact=True).click()
        burst = page.locator('#msgs .reaction-burst')
        burst.wait_for()
        first_frame = burst.evaluate('canvas => canvas.toDataURL()')
        page.wait_for_function("""previous => {
            const canvas = document.querySelector('#msgs .reaction-burst');
            return canvas && canvas.toDataURL() !== previous;
        }""", arg=first_frame)
        burst.wait_for(state='detached')
        assert page.locator('#msgs .reaction-art').count() == 1

    page.reload()
    page.locator('#msgs .rd-user-react[aria-label="💖"] canvas').wait_for()
    assert page.locator('#msgs .reaction-burst').count() == 0

    page.emulate_media(reduced_motion='reduce')
    reply.press('Enter')
    page.get_by_role('button', name='✨ PRO', exact=True).click()
    saved = page.locator('#msgs .rd-user-react[aria-label="✨"]')
    saved.locator('canvas').wait_for()
    assert page.locator('#msgs .reaction-burst').count() == 0
    saved.click()
    saved.wait_for(state='detached')
    assert not errors, errors
    browser.close()
    print('Four reactions animate in real frames, persist without replay and respect reduced motion.')

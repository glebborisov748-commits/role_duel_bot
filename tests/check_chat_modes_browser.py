"""Check typing alignment and chat controls with serve_repair_audit.py."""
import os
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:' + os.getenv('AUDIT_PORT', '8901')
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    p = b.new_page(viewport=dict(width=390, height=844))
    p.set_default_timeout(4500)
    p.request.post(base + '/audit/control', data={'mode': 'chat', 'chat_long': True, 'avatar_ready': True})

    def pending(route):
        r = route.fetch()
        data = r.json()
        data['state']['pending'] = True
        route.fulfill(json=data)
    p.route('**/api/app/state', pending)
    p.goto(base + '/app')
    p.wait_for_selector('#rd-chat-typing.show')
    for width in [320, 390, 430]:
        p.set_viewport_size(dict(width=width, height=844))
        p.wait_for_timeout(400)
        x = p.locator('#msgs .ai .bub').last.bounding_box()['x']
        y = p.locator('#rd-chat-typing').bounding_box()['x']
        print(width, x, y, p.locator('#rd-chat-typing i').first.evaluate('e=>getComputedStyle(e).animationDuration'))
        assert abs(x - y) < 1
        assert p.locator('#rd-chat-typing i').first.evaluate('e=>getComputedStyle(e).animationDuration') == '1.45s'
    p.unroute('**/api/app/state')

    def post(path, **data):
        return p.evaluate("async ([path,data])=> (await fetch('/api/app/'+path,{method:'POST',headers:{'Content-Type':'application/json','X-Telegram-Init-Data':Telegram.WebApp.initData},body:JSON.stringify(data)})).json()", [path, data])

    def load():
        p.reload()
        p.wait_for_selector('#msgs .ai .bub')
    load()
    assert p.locator('.reroll').count()
    r = post('journey', action='catalog', offer_id='catalog', destination='park')
    assert r['ok'], r.get('error')
    for phase in ('out', 'park', 'back'):
        if phase == 'park':
            p.request.post(base + '/audit/arrive')
        if phase == 'back':
            assert post('leave')['ok']
        load()
        assert not p.locator('.reroll').count()
        assert not p.locator('.ai .bub[tabindex]').count()
        assert not post('message', action='react', id='long-11', emoji='👍')['ok']
        assert not post('message', action='edit', id='long-10', text='замена')['ok']
        assert not post('reroll')['ok']
        print(phase, 'ok')
    p.request.post(base + '/audit/arrive')
    load()
    assert p.locator('.reroll').count()
    assert post('message', action='react', id='long-11', emoji='👍')['ok']
    print('home ok')

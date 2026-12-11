"""Replies appear as soon as received, with stale-poll fencing and stable reading."""
import time
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8901'
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    errors = []
    for width in (320, 390, 430):
        page = browser.new_page(viewport={'width': width, 'height': 844})
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.request.post(BASE + '/audit/control', data={'mode': 'chat', 'chat_long': True})
        page.goto(BASE + '/app')
        page.locator('#input').wait_for()
        page.evaluate("window.clockOffset=47000; window.realNow=Date.now; Date.now=()=>window.realNow()+window.clockOffset")
        page.wait_for_function("document.querySelector('#h-ava').dataset.presence==='offline'")
        old_count = page.locator('#msgs .row.ai[data-message-id]').count()
        page.evaluate("window.stableRow=document.querySelector('#msgs .row.ai[data-message-id]')")
        held = []

        def hold(route):
            held.append((route, route.fetch()))

        page.route('**/api/app/state', hold)
        page.locator('#nav [data-tab="chat"]').click()
        page.wait_for_timeout(100)
        assert held
        page.locator('#input').fill('Проверяю быстрый ответ')
        started = time.monotonic()
        page.locator('#send').click()
        page.locator('.read-eye.closed').wait_for()
        for route, response in held:
            route.fulfill(response=response)
        held.clear()
        # A stale pre-send response must not erase the submitted message.
        page.wait_for_timeout(100)
        assert page.locator('#msgs .row.me .bub').last.text_content() == 'Проверяю быстрый ответ'
        page.locator('.receipt-typing-slot.visible').wait_for(timeout=1500)
        page.evaluate("document.querySelector('#msgs').scrollTop-=450; window.readerPosition=document.querySelector('#msgs').scrollTop")
        # Let the current poll return an already-generated answer.
        page.wait_for_function('document.querySelector("#h-status").dataset.phase === "typing"')
        for route, response in held:
            received = time.monotonic()
            route.fulfill(response=response)
            break
        else:
            raise AssertionError('No pending poll to release')
        page.unroute('**/api/app/state', hold)
        page.wait_for_function(
            'count=>document.querySelectorAll("#msgs .row.ai[data-message-id]").length===count+1',
            arg=old_count, timeout=1000,
        )
        assert time.monotonic() - received < 1
        assert time.monotonic() - started < 3
        assert not page.locator('.read-eye').count()
        assert page.evaluate('window.stableRow.isConnected')
        assert abs(page.evaluate("document.querySelector('#msgs').scrollTop-window.readerPosition")) < 2
        page.close()
    assert not errors, errors
    browser.close()
    print('Fast receipts passed on 320/390/430: no delayed ready answer, stale polls fenced, rows and manual scroll preserved.')

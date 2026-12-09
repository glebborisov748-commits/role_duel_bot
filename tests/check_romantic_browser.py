"""Restored romantic section, legacy isolation, continuation and portrait integration.

Run against the local serve_repair_audit.py fixture (no real providers/payments).
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8901'
OUT = Path('/workspace/previews/romance')
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def reset(**values):
        return page.request.post(BASE+'/audit/control', data={'reset_services': True, 'romance_fixture': True, **values}).json()

    def api(body):
        return page.evaluate("""async body=>{
          let res=await fetch('/api/app/hot/start',{method:'POST',headers:{'Content-Type':'application/json','X-Telegram-Init-Data':Telegram.WebApp.initData},body:JSON.stringify(body)});
          return res.json();
        }""", body)

    for width in (320, 390, 430):
        reset(legacy_scene_fixture=True)
        page.set_viewport_size({'width': width, 'height': 844})
        page.goto(BASE+'/app?tab=profile')
        page.locator('#profile-romance').click()
        view = page.locator('#view-hot.on')
        view.wait_for()
        assert 'Романтические сцены' in view.inner_text()
        assert '18+' not in view.inner_text()
        assert 'LEGACY_PRIVATE_TEXT' not in view.inner_text()
        assert page.locator('#view-hot .hopt').count() == 7
        initial = page.request.get(BASE+'/audit/report').json()['app']['hot']['available']
        assert not api({'type': 'bed', 'photo': False})['ok']
        assert not api({'continue': True, 'photo': False})['ok']
        assert page.request.get(BASE+'/audit/report').json()['app']['hot']['available'] == initial
        page.locator('#view-hot input[type="checkbox"]').uncheck()
        view.get_by_role('button', name='Уютное свидание', exact=True).click()
        view.get_by_role('button', name='В кафе', exact=True).click()
        view.get_by_role('button', name='Персонаж предлагает', exact=True).click()
        if width == 390:
            page.screenshot(path=str(OUT/'romantic-choices.png'))
        view.get_by_role('button', name='Начать историю', exact=True).click()
        page.wait_for_selector('#view-hot .scene')
        text = page.locator('#view-hot .scene').inner_text()
        assert 'кафе' in text.lower()
        assert page.request.get(BASE+'/audit/report').json()['app']['hot']['available'] == initial - 1
        for part in (2, 3):
            view.get_by_role('button', name='Следующая часть', exact=True).click()
            page.wait_for_function("n=>document.querySelector('#view-hot h4')?.textContent.endsWith('· '+n)", arg=part)
        assert not view.get_by_role('button', name='Следующая часть', exact=True).count()
        before = page.request.get(BASE+'/audit/report').json()['app']['hot']['available']
        assert before == initial - 3
        assert not api({'continue': True})['ok']
        assert page.request.get(BASE+'/audit/report').json()['app']['hot']['available'] == before
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.goto(BASE+'/app?tab=hot')
        page.wait_for_selector('#view-hot.on .scene')
        assert page.locator('#view-hot .scene').inner_text() != text
        if width == 390:
            page.screenshot(path=str(OUT/'romantic-story.png'))
        view.get_by_role('button', name='Назад в профиль', exact=True).click()
        page.wait_for_selector('#view-profile.on #profile-romance')

    # Optional portrait uses ordinary clothes, regardless of inventory/equipped items.
    reset()
    page.goto(BASE+'/app?tab=hot')
    page.wait_for_selector('#view-hot.on')
    assert api({'type': 'date', 'location': 'cafe', 'dominant': 'any', 'photo': True})['ok']
    page.wait_for_function("""async()=>{
      let r=await fetch('/audit/report');let state=await r.json();
      return state.app.hot.last?.photo_status==='ready';
    }""")
    report = page.request.get(BASE+'/audit/report').json()
    assert 'opaque everyday sweater or shirt and trousers' in report['prompts'][-1]
    assert report['photos'] == 0
    assert report['history'][0]['content'] == 'Привет! Как твой день?'
    assert not errors, errors
    browser.close()
    print('Romantic section passed: restored profile entry; 320/390/430 layouts; safe catalogue; legacy scenes hidden; rejected requests do not spend; three parts survive refresh; optional clothed portrait.')

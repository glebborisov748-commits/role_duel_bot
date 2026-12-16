"""Exercise the UI with synthetic rewards against serve_repair_audit.py."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

base = 'http://127.0.0.1:' + os.getenv('AUDIT_PORT', '8901')
output = os.getenv('REVEAL_SHOTS')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':390,'height':844}, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))

    def inject(route):
        response = route.fetch()
        html = response.text().replace('function openPurchases(){',
            'window.reveal=showSubscriptionCelebration;function openPurchases(){')
        route.fulfill(response=response, body=html)

    def capture(name):
        if output:
            page.screenshot(path=Path(output)/(name+'.png'))

    page.route('**/app', inject)
    assert page.request.post(base+'/audit/control', data={'mode':'chat'}).ok
    page.goto(base+'/app', wait_until='domcontentloaded')
    page.wait_for_selector('#h-level')
    for tier in ['super_pro','elite','standard','pro']:
        reduced = tier in ['standard','pro']
        if reduced:
            page.emulate_media(reduced_motion='reduce')
            page.set_viewport_size({'width':320,'height':568})
        page.evaluate("""tier=>reveal(tier,'demo_week',{offers:[{payload:'demo_week',
          perks:tier==='elite'?[
            'Память диалога','Дополнительные стили общения','Бонус к опыту и наградам',
            'Ежедневный запас энергетиков','Фотографии персонажа','Перелив при отправке сообщений',
            'Анимированные реакции','Свой персонаж по описанию','Настройка уведомлений',
            'Особое оформление профиля','Дополнительные варианты внешности',
            'Бесплатное пробуждение раз в неделю']:['Первая привилегия','Вторая привилегия']}]},false)""",tier)
        if not reduced:
            page.locator('.medal-flight').wait_for()
            page.wait_for_timeout(610)
            assert page.locator('.medal-flight').evaluate('''e=>
                e.getBoundingClientRect().width<=innerWidth*.74 &&
                getComputedStyle(e,'::after').maskImage.includes(e.firstChild.src)''')
            capture(tier+'-launch')
        page.locator('.subscription-perks-button.ready').wait_for()
        page.locator('.medal-flight').wait_for(state='detached')
        page.wait_for_timeout(210)
        capture(tier)
        card = page.locator('.subscription-celebration-card')
        assert card.evaluate('e=>e.scrollWidth<=e.clientWidth')
        page.locator('.subscription-perks-button').tap()
        done = page.locator('.subscription-celebration-done')
        done.wait_for()
        if tier == 'elite':
            page.wait_for_timeout(550)
            assert card.evaluate('''e=>e.scrollTop>0 && e.classList.contains('perks-scrolling')
                && getComputedStyle(e,'::after').content==='none' ''')
            capture('elite-perks')
        assert done.inner_text()=='Окей'
        done.tap()
        page.locator('.subscription-celebration').wait_for(state='detached')
    page.emulate_media(reduced_motion='no-preference')
    page.set_viewport_size({'width':390,'height':844})
    for n in [2,6,15,35]:
        page.evaluate('n=>RDUI.energyPurchase(n)',n)
        page.wait_for_timeout(1600 if n>=15 else 540)
        assert page.locator('.charge-show strong').text_content().startswith('+'+str(n))
        if n == 35:
            fans = page.locator('.chest-stock .pile-piece')
            assert fans.count() == 6
            assert page.locator('.chest-inside .pile-piece').count() == 12
            assert fans.evaluate_all('els=>els.every(e=>getComputedStyle(e).position==="absolute" && e.getBoundingClientRect().top < e.parentElement.getBoundingClientRect().top)')
        if n == 15:
            assert page.locator('.pile-piece').count() == 10
        capture('pack'+str(n))
        page.locator('.charge-show').wait_for(state='detached')
    page.emulate_media(reduced_motion='reduce')
    page.evaluate("reveal('elite','demo',{offers:[]},true)")
    page.locator('.subscription-perks-button.ready').wait_for()
    assert not page.locator('.medal-flight').count()
    assert 'Предпросмотр' in page.locator('.subscription-celebration-title').text_content()
    assert not errors, errors
    browser.close()
    print('Purchase reveals passed')

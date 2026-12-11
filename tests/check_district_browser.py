"""Mobile layout and real drag interactions, plus the chief's in-app controls."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8901'
OUT = Path('/workspace/previews/district')
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def reset(**values):
        return page.request.post(BASE+'/audit/control', data={'mode': 'chat', 'reset_services': True, **values}).json()

    def auth(path, data):
        return page.evaluate("""async([path,data])=>{let response=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-Telegram-Init-Data':Telegram.WebApp.initData},body:JSON.stringify(data)});return response.json();}""", [path, data])

    for width in (320, 390, 430):
        page.set_viewport_size({'width': width, 'height': 844})
        reset(farm_full_fixture=True, fertilizer_fixture=True)
        page.goto(BASE+'/app?tab=chat')
        page.wait_for_selector('#nav button')
        assert page.locator('#nav button > span:last-child').all_inner_texts() == ['Чат', 'Места', 'Развлечения', 'Магазин', 'Профиль']
        for label in page.locator('#nav button>span:last-child').all():
            box = label.bounding_box()
            assert box['y'] >= 0 and box['y'] + box['height'] <= 844
        if width == 390:
            page.screenshot(path=str(OUT/'chat.png'))
        page.locator('#nav [data-tab="places"]').click()
        page.wait_for_selector('.pd-place-card')
        assert page.locator('.pd-place-card').count() == 13
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if width == 390:
            page.wait_for_timeout(250)
            page.screenshot(path=str(OUT/'places.png'))
        page.locator('.pd-place-card').first.click()
        page.wait_for_selector('.pd-sheet:modal')
        assert 'Дорога в игре' in page.locator('.pd-sheet').inner_text()
        page.get_by_role('button', name='Закрыть', exact=True).click()
        page.locator('#nav [data-tab="activities"]').click()
        page.wait_for_selector('.pd-activity-card')
        if width == 390:
            page.wait_for_timeout(250)
            page.screenshot(path=str(OUT/'activities.png'))
        page.locator('.pd-segment button[data-pool="games"]').click()
        assert page.locator('.pd-activity-card').count() == 6
        assert not page.locator('.pd-activity-card[data-job]').count()
        page.locator('#nav [data-tab="shop"]').click()
        page.wait_for_selector('#view-shop iframe')
        page.locator('#section-shortcuts [data-destination="wardrobe"]').click()
        page.wait_for_selector('#view-wardrobe iframe')
        page.locator('#nav [data-tab="profile"]').click()
        page.wait_for_selector('#staff-panel-open')
        if width == 390:
            page.screenshot(path=str(OUT/'profile.png'))
        page.locator('#staff-panel-open').click()
        page.wait_for_selector('.pd-service-state')
        page.wait_for_timeout(300)
        sheet = page.locator('.pd-sheet').bounding_box()
        assert sheet['x'] >= 0 and sheet['x']+sheet['width'] <= width
        assert sheet['y'] >= 0 and sheet['y']+sheet['height'] <= 844
        page.get_by_role('button', name='Закрыть', exact=True).click()

        for job in ('courier', 'mine', 'dig'):
            page.goto(BASE+'/work?game='+job)
            page.wait_for_selector('.craft-job .pd-button')
            art = page.locator('.craft-object').bounding_box()
            start = page.locator('.craft-job>.pd-button').bounding_box()
            assert art['y']+art['height'] <= start['y']+1
            page.locator('.craft-job>.pd-button').click()
            if job in ('courier', 'mine'):
                action = 'beans' if job == 'courier' else 'scan'
                page.locator(f'.craft-job [data-item="{action}"]').click()
            else:
                page.wait_for_selector('.craft-recipe-item.current')
                snapshot = page.request.get(BASE+'/audit/report').json()['work']['craft_jobs'][job]['run']
                token = snapshot['orders'][0][0]
                source = page.locator('.craft-ingredient[data-item="'+token+'"]')
                target = page.locator('.craft-dropzone')
                a, b = source.bounding_box(), target.bounding_box()
                page.mouse.move(a['x']+a['width']/2, a['y']+a['height']/2)
                page.mouse.down()
                page.mouse.move(b['x']+b['width']/2, b['y']+b['height']/2, steps=14)
                page.mouse.up()
            page.wait_for_function("document.querySelector('.craft-progress').getAttribute('aria-valuenow')==='1'")
            assert not page.locator('.craft-dragging').count()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            if width == 390:
                page.wait_for_timeout(300)
                page.screenshot(path=str(OUT/('work-'+job+'.png')))
        page.goto(BASE+'/work?game=farm')
        for slot in (0, 1):
            page.locator(f'.farm-plot[data-slot="{slot}"]').click()
            page.wait_for_selector(f'.farm-plot.empty-bed[data-slot="{slot}"]')
        report = page.request.get(BASE+'/audit/report').json()
        assert report['work']['farm'][0] is None and report['work']['farm'][1] is None
        if width == 390:
            page.locator('#game-farm').screenshot(path=str(OUT/'farm-after-harvest.png'))

    # Catalogue tickets purchase and direct travel, with no companion-generated invitation.
    reset()
    page.goto(BASE+'/app?tab=places')
    page.locator('.pd-place-card').filter(has_text='Париж').click()
    page.get_by_role('button', name='К билетам в магазине').click()
    shop = page.frame_locator('#view-shop iframe')
    paris_ticket = shop.locator('.card').filter(has=shop.get_by_text('Париж', exact=True))
    paris_ticket.get_by_role('button', name='Купить', exact=True).click()
    paris_ticket.get_by_role('button', name='Билет есть').wait_for()
    report = page.request.get(BASE+'/audit/report').json()
    assert report['app']['stats']['bucks'] == 98800
    page.locator('#nav [data-tab="places"]').click()
    page.locator('.pd-place-card').filter(has_text='Париж').filter(has_text='билет есть').click()
    page.get_by_role('button', name='Поехать сейчас').click()
    page.wait_for_selector('#journey-panel progress')
    report = page.request.get(BASE+'/audit/report').json()
    assert report['app']['journey']['active']['destination'] == 'paris'
    assert report['app']['stats']['bucks'] == 98800
    assert len(report['history']) == 2

    # A growing bed takes one watering tap. The next one requires a new growth window.
    reset(farm_fixture=True, fertilizer_fixture=True)
    page.goto(BASE+'/work?game=farm')
    plot=page.locator('.farm-plot[data-slot="0"]')
    plot.locator('.farm-thirsty-badge').wait_for()
    plot.click()
    page.wait_for_function("!document.querySelector('.farm-plot[data-slot=\"0\"] .farm-thirsty-badge')")
    farm = page.request.get(BASE+'/audit/report').json()['work']['farm']
    assert farm[0]['watered_slots'] == 1 and not farm[0]['can_water']
    assert not auth('/api/work/farm/water', {'slot':0})['ok']

    # Old unpaid earnings remain visible in the replacement, even with no new orders.
    reset(work_release=True, work_fixture=True)
    page.goto(BASE+'/work?game=dig')
    page.wait_for_selector('.craft-job')
    legacy = page.request.get(BASE+'/audit/report').json()['work']['warehouse']['run']
    opened = auth('/api/work/casual', {'game': 'warehouse', 'action': 'open', 'id': legacy['id'], 'revision': legacy['revision'], 'index': 0})
    assert opened['ok']
    before = opened['state']['bucks']
    page.request.post(BASE+'/audit/control', data={'preserve_user': True, 'work_release': False})
    assert auth('/api/staff', {'action': 'pool', 'pool': 'work', 'mode': 'hidden'})['ok']
    page.reload()
    legacy_button = page.get_by_role('button', name='Забрать прежний заработок', exact=True)
    legacy_button.wait_for()
    assert not page.get_by_role('button', name='Взять три заказа', exact=False).count()
    legacy_button.click()
    legacy_button.wait_for(state='detached')
    assert page.request.get(BASE+'/audit/report').json()['work']['bucks'] == before + 32

    # Configure the new service state through its real controls.
    page.set_viewport_size({'width': 390, 'height': 844})
    reset()
    page.request.post(BASE+'/audit/control', data={'uid': 61})
    page.goto(BASE+'/app?tab=profile')
    page.wait_for_selector('#staff-panel-open')
    page.locator('#staff-panel-open').click()
    page.wait_for_selector('.pd-service-state')
    page.get_by_text('Команда и роли', exact=True).click()
    page.get_by_label('Telegram ID участника').fill('61')
    page.get_by_label('Роль', exact=True).select_option('tester')
    page.get_by_role('button', name='Сохранить роль', exact=True).click()
    page.wait_for_selector('.pd-member')
    page.get_by_text('Доступность разделов', exact=True).click()
    page.get_by_label('Режим', exact=True).select_option('partial')
    maintenance = page.locator('.pd-settings-group').filter(has_text='Доступность разделов')
    for label in ('Работы', 'Игры', 'Гардероб'):
        maintenance.get_by_label(label, exact=True).check()
    page.get_by_label('Сообщение для пользователей').fill('Проверяем обновление интерфейса.')
    page.get_by_role('button', name='Применить режим', exact=True).click()
    page.wait_for_function("document.querySelector('.pd-service-state').textContent==='Частичные техработы'")
    page.screenshot(path=str(OUT/'staff.png'))
    page.request.post(BASE+'/audit/control', data={'uid': 62})
    visitor = browser.new_context(viewport={'width':390,'height':844})
    visitor.add_cookies([{'name':'audit_uid','value':'62','url':BASE}])
    visitor_page = visitor.new_page()
    visitor_page.goto(BASE+'/app?tab=chat')
    visitor_page.wait_for_selector('#nav button')
    visitor_page.locator('#nav [data-tab="shop"]').click()
    visitor_page.locator('#section-shortcuts [data-destination="wardrobe"]').click()
    visitor_page.wait_for_selector('.pd-sheet:modal')
    assert 'Раздел обновляется' in visitor_page.locator('.pd-sheet').inner_text()
    visitor_page.get_by_role('button',name='Закрыть',exact=True).click()
    visitor_page.locator('#nav [data-tab="activities"]').click()
    visitor_page.wait_for_selector('.pd-empty')
    visitor_page.locator('#nav [data-tab="chat"]').click()
    assert visitor_page.locator('#input').is_visible()
    visitor_page.locator('#h-ava').click()
    visitor_page.wait_for_selector('#view-profile.on')
    assert not visitor_page.locator('#staff-panel-open').count()
    tester = browser.new_context(viewport={'width': 390, 'height': 844})
    tester.add_cookies([{'name':'audit_uid','value':'61','url':BASE}])
    test_page = tester.new_page()
    test_page.goto(BASE+'/work?game=courier')
    test_page.wait_for_selector('.craft-job')
    assert test_page.locator('#work-sandbox-banner').is_visible()
    assert 'Песочница' in test_page.locator('#work-sandbox-banner').inner_text()
    assert auth('/api/staff', {'action':'maintenance','mode':'off','sections':[]})['ok']
    reset()
    page.route('**/assets/product.js*', lambda route: route.abort(), times=1)
    page.goto(BASE+'/app?tab=chat')
    page.wait_for_selector('#nav button')
    assert page.locator('#input').is_visible()
    page.locator('#nav [data-tab="activities"]').click()
    assert 'Упрощённый режим' in page.locator('#view-activities').inner_text()
    assert not errors, errors
    browser.close()
    print('District browser passed: 320/390/430 navigation/places/hubs/profile; real actions in all three workshops; one-tap farm care, ticket purchase and Paris travel; in-app role/maintenance controls and isolated tester preview.')

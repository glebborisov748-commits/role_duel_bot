"""Signed Mini App sessions for general support, staff replies and payment help."""
import os
from playwright.sync_api import expect, sync_playwright

BASE = 'http://127.0.0.1:8901'
FREE, PAID, ADMIN = 5255398251, 5255398252, 7287815074

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    errors = []

    def session(uid, tier):
        context = browser.new_context(viewport={'width': 390, 'height': 844})
        context.add_cookies([{'name': 'audit_uid', 'value': str(uid), 'url': BASE}])
        page = context.new_page()
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.request.post(BASE + '/audit/control', data={'uid': uid, 'mode': 'chat', 'tier': tier})
        page.goto(BASE + '/app?tab=profile', wait_until='domcontentloaded')
        expect(page.locator('#profile-support')).to_be_visible(timeout=20000)
        return page

    def ask(page, topic, text):
        page.locator('#profile-support').click()
        dialog = page.locator('.rd-support-dialog')
        dialog.get_by_role('button', name='Новое обращение').click()
        dialog.get_by_label('Тема').select_option(topic)
        dialog.locator('#sup-text').fill(text)
        dialog.get_by_role('button', name='Отправить обращение').click()
        expect(dialog.get_by_text('Обращение принято')).to_be_visible()
        expect(dialog.locator('.support-status')).to_contain_text('В очереди · № 1')
        return dialog

    free = session(FREE, None)
    free_dialog = ask(free, 'account', 'Не могу открыть профиль')
    free_dialog.locator('#sup-text').fill('Незавершённый черновик')
    paid = session(PAID, 'super_pro')
    paid_dialog = ask(paid, 'chat', 'Проблема в переписке')
    expect(paid_dialog.locator('.support-status')).to_contain_text('Приоритет подписки')
    expect(free_dialog.locator('.support-status')).to_contain_text('№ 2', timeout=20000)
    expect(free_dialog.locator('#sup-text')).to_have_value('Незавершённый черновик')

    staff = session(ADMIN, None)
    staff.locator('#support-staff-open').click()
    queue = staff.get_by_role('dialog')
    card = queue.locator('.pd-ticket').filter(has_text='Проблема в переписке')
    expect(card).to_contain_text('Чат и персонаж')
    expect(card).to_contain_text(str(PAID))
    expect(card).to_contain_text('SUPER PRO')
    card.get_by_role('button', name='Взять обращение').click()
    expect(card).to_contain_text('Взял: вы')
    card.locator('textarea').fill('Уточняем детали')
    card.get_by_role('button', name='Отправить ответ', exact=True).click()
    expect(paid_dialog.get_by_text('Уточняем детали')).to_be_visible(timeout=20000)
    card.locator('textarea').fill('Ответ по переписке')
    card.get_by_role('button', name='Отправить ответ и закрыть').click()
    expect(paid_dialog.get_by_text('Ответ по переписке')).to_be_visible(timeout=20000)
    expect(free_dialog.locator('.support-status')).to_contain_text('№ 1', timeout=20000)
    expect(free_dialog.locator('#sup-text')).to_have_value('Незавершённый черновик')

    if os.getenv('RD_CHECK_PAYMENT_SUPPORT') == '1':
        order_id = 'support-browser-sbp'
        order = {'id': order_id, 'title': 'Пробный набор · 1 энергетик', 'amount': 2, 'status': 'pending'}

        attempts = []
        def invoice(route):
            if route.request.method == 'POST':
                attempts.append(route.request.post_data_json)
                route.fulfill(json={'ok': True, 'order_id': order_id, 'url': 'https://pay.test/mock'})
            else:
                route.fulfill(json={'ok': True, 'status': 'pending'})

        def support(route):
            assert route.request.post_data_json == {'action': 'state', 'order_id': order_id}
            route.fulfill(json={'ok': True, 'orders': [order], 'tickets': [], 'order': order, 'ticket_id': None})

        staff.route('**/api/app/platega**', invoice)
        staff.route('**/api/app/support', support)
        staff.goto(BASE + '/app?checkout=energizer_1', wait_until='domcontentloaded')
        expect(staff.locator('.checkout-overlay')).to_be_visible(timeout=20000)
        staff.evaluate('Telegram.WebApp.openLink = () => {}')
        staff.locator('.checkout-submit').click()
        staff.locator('.checkout-check').click()
        expect(staff.locator('.checkout-panel')).to_contain_text('Не плати повторно')
        assert len(attempts) == 1
        help_button = staff.get_by_role('button', name='Покупка не начислилась', exact=True)
        help_button.click()
        draft = staff.locator('.rd-support-dialog')
        expect(draft.get_by_text(order_id, exact=True)).to_be_visible()
        expect(draft.get_by_text('Пробный набор · 1 энергетик')).to_be_visible()
        expect(draft.get_by_role('button', name='Отправить обращение')).to_be_visible()

    assert not errors, errors
    for page in (free, paid, staff):
        page.unroute_all(behavior='wait')
    browser.close()
    print('Browser: profile support, general categories, live queue, draft retention and staff conversation passed.')

"""Role Duel mobile checkout, season, new games and station controls."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8901"
OUT = Path("/workspace/previews/workshop-refresh")
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 390, "height": 820}, has_touch=True, is_mobile=True)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))

    def configure(**data):
        response = page.request.post(BASE + "/audit/control", data={
            "winter_date": "2026-12-11", "reset_services": True, **data,
        })
        assert response.ok, response.text()

    configure()
    page.goto(BASE + "/app?tab=chat")
    page.locator('#h-hot').wait_for()
    assert page.locator('#chat-channel').count() == 0
    assert page.locator('#chat-snow i').count() == 18
    assert page.locator('#h-hot .scene-chip-label').inner_text() == '+'
    assert page.locator('#h-hot .scene-chip-label').count() == 1
    page.evaluate("""() => {
      const animate = Element.prototype.animate;
      Element.prototype.animate = function(frames, opts) {
        if(this.classList.contains('chat-flight-card')) {
          const field = window.sendField;
          const destination = [parseFloat(this.style.left),parseFloat(this.style.top),
            parseFloat(this.style.width),parseFloat(this.style.height)];
          window.flightAudit = {field, destination, origin:frames[0].transform, tier:this.dataset.tier,
            trail:!!this.parentElement.querySelector('.chat-flight-trail')};
        }
        return animate.call(this,frames,opts);
      };
      Telegram.WebApp.initDataUnsafe.user.photo_url = 'https://role.test/user-avatar.webp';
    }""")
    page.route("https://role.test/user-avatar.webp", lambda route: route.fulfill(
        path=str(Path(__file__).resolve().parents[1] / "assets/channel_avatar.webp"), content_type="image/webp",
    ))
    page.locator('#input').fill("Проверяю анимацию из поля ввода")
    page.evaluate("window.sendField = document.querySelector('.input-shell').getBoundingClientRect().toJSON()")
    page.locator('#send').click()
    page.wait_for_function("window.flightAudit")
    flight = page.evaluate("window.flightAudit")
    assert flight["tier"] == "super_pro" and flight["trail"]
    assert flight["field"]["y"] > flight["destination"][1]
    page.wait_for_function("!document.querySelector('.chat-flight-layer')")
    page.locator('#input').blur()
    page.locator('#nav [data-tab="profile"]').click()
    assert page.locator('#nav [data-tab="profile"] .nav-account-avatar').count() == 1
    assert page.locator('.pd-account .pd-channel').count() == 0
    assert page.locator('.profile-channel-footer .pd-channel').count() == 1
    page.locator('#profile-premium').click()
    page.locator('[data-payload="subscribe_super_week"]').click()
    page.wait_for_function("window.__invoices && window.__invoices.length === 1")

    configure()
    page.goto(BASE + "/shop?category=event")
    page.locator('.ticket-card img[src="/assets/outing_pass_paris.webp"]').wait_for()
    assert page.locator('.store-item .card-name').filter(has_text='Париж').count() == 1
    assert page.locator('.store-item .card-name').filter(has_text='Рок-концерт').count() == 1
    page.screenshot(path=str(OUT / "shop.png"), animations="disabled")

    configure(work_release=True)

    def seeded_work(route):
        response = route.fetch()
        html = response.text().replace(
            "eligible[Math.floor(Math.random()*eligible.length)]",
            "eligible[Math.floor(Number(new URLSearchParams(location.search).get('seed')||'.01')*eligible.length)]",
        )
        route.fulfill(response=response, body=html)

    page.route("**/work?**", seeded_work)
    page.goto(BASE + "/work?game=clicker&seed=.3")
    page.locator('#hacker-terminal[data-mode="wires"]').wait_for()
    assert page.locator('[data-hack-mode]').count() == 0
    left = page.locator('.hacker-wire-end').first
    symbol = left.text_content()
    left.tap()
    page.locator('.hacker-wire-socket').filter(has_not_text=symbol).first.tap()
    page.locator('#work-notice').get_by_text('Контакты не совпадают', exact=False).wait_for()
    page.wait_for_function("!document.querySelector('#hacker-wires-svg .cable-rejected')")
    page.locator('.hacker-wire-socket').filter(has_text=symbol).tap()
    assert left.evaluate("n => n.classList.contains('connected')")
    other = page.locator('.hacker-wire-end:not(.connected)').first
    target = page.locator('.hacker-wire-socket').filter(has_text=other.text_content()).first
    a, b = other.bounding_box(), target.bounding_box()
    page.mouse.move(a["x"]+a["width"]/2, a["y"]+a["height"]/2)
    page.mouse.down()
    page.mouse.move(b["x"]+b["width"]/2, b["y"]+b["height"]/2, steps=14)
    page.mouse.up()
    page.wait_for_function("document.querySelectorAll('.hacker-wire-end.connected').length === 2")
    page.screenshot(path=str(OUT / "wires.png"), animations="disabled")
    page.goto(BASE + "/work?game=clicker&seed=.58")
    page.locator('#hacker-terminal[data-mode="memory"]').wait_for()
    page.evaluate("""() => {
      window.pattern=[];
      new MutationObserver(records => records.forEach(record => {
        if(record.target.matches('.memory-console button.lit'))
          window.pattern.push(Array.from(record.target.parentNode.children).indexOf(record.target));
      })).observe(document.querySelector('.memory-console'),{attributes:true,attributeFilter:['class'],subtree:true});
    }""")
    page.locator('.memory-console button').first.wait_for()
    page.wait_for_function("window.pattern.length>=3 && !document.querySelector('.memory-console button').disabled")
    for step in page.evaluate("window.pattern.slice()"):
        page.locator('.memory-console button').nth(step).tap()
    page.wait_for_function("document.getElementById('hacker-mode').textContent.includes('2/2')")
    page.screenshot(path=str(OUT / "memory.png"), animations="disabled")

    page.goto(BASE + "/work?game=clicker&seed=.01")
    page.locator('#hacker-terminal[data-mode="code"]').wait_for()
    page.evaluate("localStorage.setItem('rd-hacker-draws', JSON.stringify(['code','code']))")
    page.reload()
    page.locator('#hacker-terminal[data-mode="wires"]').wait_for()
    assert page.evaluate("JSON.parse(localStorage.getItem('rd-hacker-draws'))") == ["code", "wires"]

    page.goto(BASE + "/work?game=courier")
    page.get_by_role('button', name='Взять три заказа', exact=False).click()
    page.locator('.coffee-worktop[data-step="beans"]').wait_for()
    recipe = page.request.get(BASE + "/audit/report").json()['work']['craft_jobs']['courier']['run']['orders'][0]
    for token in recipe:
        page.locator(f'.coffee-worktop[data-step="{token}"]').wait_for()
        page.locator(f'.craft-job [data-item="{token}"]').click()
        if token == 'brew':
            page.wait_for_function("getComputedStyle(document.querySelector('.coffee-pour-stream')).opacity > .7")
            page.screenshot(path=str(OUT / "coffee.png"))
    page.locator('.coffee-order').get_by_text('Заказ 2', exact=False).wait_for()

    page.goto(BASE + "/work?game=mine")
    page.get_by_role('button', name='Взять три заказа', exact=False).click()
    page.locator('.sorting-line[data-phase="scan"]').wait_for()
    assert page.locator('.sorting-barcode').count() == 0
    page.get_by_role('button', name='Сканировать').click()
    page.locator('.sorting-line[data-phase="dispatch"]').wait_for()
    route = page.request.get(BASE + "/audit/report").json()['work']['craft_jobs']['mine']['run']['route']
    page.screenshot(path=str(OUT / "conveyor.png"), animations="disabled")
    page.locator(f'.sorting-exit:not([data-item="{route}"])').first.click()
    page.locator('#work-notice').get_by_text('Изделие осталось на ленте', exact=False).wait_for()
    page.locator(f'.sorting-exit[data-item="{route}"]').click()
    page.locator('.sorting-identity').get_by_text('Изделие 2', exact=False).wait_for()

    configure()
    page.goto(BASE + '/online?game=chess')
    page.locator('.online-primary').click()
    page.locator('.board.chess').wait_for()
    page.goto(BASE + "/play")
    page.locator('.arcade-tile[data-game="fleet"]').wait_for()
    assert page.locator('[data-resume="chess"]').is_visible()
    page.screenshot(path=str(OUT / "games.png"), animations="disabled")
    page.locator('.arcade-tile[data-game="fleet"]').click()
    page.get_by_role('button', name='Начать партию').wait_for()
    assert page.locator('.fleet-ship').count() == 10
    page.get_by_role('button', name='Перемешать').click()
    page.get_by_role('button', name='Начать партию').click()
    page.locator('button.fleet-cell').first.click()
    page.locator('.fleet-last').wait_for()
    page.screenshot(path=str(OUT / "fleet.png"), animations="disabled")
    page.locator('.fleet-back').click()
    page.locator('[data-resume="fleet"]').wait_for()
    assert page.locator('[data-resume="chess"]').is_visible()
    page.locator('[data-resume="fleet"]').click()
    page.wait_for_function("document.querySelectorAll('button.fleet-cell:disabled').length === 1")

    configure(mode='onboarding')
    page.goto(BASE + '/app?tab=chat')
    onb = page.locator('#view-onb')
    onb.locator('.opt:not(.locked)').first.click()
    onb.locator('.ob-nav button:not(.ghost)').click()
    onb.locator('.opt:not(.locked)').first.click()
    onb.locator('.ob-nav button:not(.ghost)').click()
    onb.locator('.ob-nav button:not(.ghost)').click()
    onb.locator('.opt:not(.locked)').first.click()
    onb.locator('.ob-nav button:not(.ghost)').click()
    onb.locator('[data-story="academy"]').click()
    onb.locator('[data-setting="cafe"]').click()
    page.screenshot(path=str(OUT / 'story.png'), animations='disabled')
    onb.locator('.ob-nav button:not(.ghost)').click()
    page.locator('#view-chat .location-banner').filter(has_text='Кафе').wait_for()
    report = page.request.get(BASE + '/audit/report').json()
    assert report['app']['starter_story']['key'] == 'academy'
    assert report['app']['conversation']['location'] == 'cafe'
    assert 'первый день' in report['history'][0]['content']
    page.locator('#nav [data-tab="profile"]').click()
    page.locator('#view-profile .story-setting-entry').click()
    page.locator('#sheet-box [data-setting="phone"]').click()
    page.locator('#view-chat.on').wait_for()
    report_after = page.request.get(BASE + '/audit/report').json()
    assert report_after['app']['conversation']['mode'] == 'chat'
    assert report_after['history'] == report['history']

    assert not errors, errors
    browser.close()
    print("Dec 11 browser passed: flight geometry, profile, renewal, shop, wires, memory, café, resumable games and starter stories.")

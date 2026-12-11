"""Mobile create-character layout, comic dialogue and scene effects."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8901"
OUT = Path("/workspace/previews/compact-chat")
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
        assert response.ok

    def setting(key):
        return page.evaluate("""async setting => {
          const response = await fetch('/api/app/settings', {
            method:'POST', headers:{'Content-Type':'application/json','X-Telegram-Init-Data':Telegram.WebApp.initData},
            body:JSON.stringify({starter_setting:setting}),
          });
          return await response.json();
        }""", key)

    configure(mode="onboarding")
    page.goto(BASE + "/app?tab=chat")
    setup = page.locator("#view-onb")
    for _ in range(2):
        setup.locator(".opt:not(.locked)").first.click()
        setup.locator(".ob-nav button:not(.ghost)").click()
    field = setup.locator("#ob-character-name")
    dice = setup.get_by_role("button", name="Случайное имя")
    field.fill("Первое имя")
    dice.tap()
    first = field.input_value()
    assert first and first != "Первое имя"
    dice.tap()
    selected = field.input_value()
    assert selected and selected != first
    field.focus()
    assert not page.locator("#nav").is_visible()
    a, b = field.bounding_box(), dice.bounding_box()
    assert b["x"] >= a["x"] + a["width"] and b["x"] + b["width"] <= 390
    field.blur()
    setup.locator(".onb-name-field").scroll_into_view_if_needed()
    page.screenshot(path=str(OUT / "name.png"), animations="disabled")
    setup.locator(".ob-nav button:not(.ghost)").click()
    setup.locator(".opt:not(.locked)").first.click()
    setup.locator(".ob-nav button:not(.ghost)").click()
    setup.locator(".ob-nav button:not(.ghost)").click()
    page.locator("#view-chat.on").wait_for()
    assert page.locator("#h-name").inner_text() == selected

    for width in (320, 390, 430):
        configure()
        page.set_viewport_size({"width": width, "height": 790})
        page.goto(BASE + "/app?tab=chat")
        page.locator("#msgs .bub").first.wait_for()
        assert setting("walk")["ok"]
        page.reload()
        page.locator("#view-chat.comic .location-backdrop.outdoors.visible").wait_for()
        bubble = page.locator("#msgs .row.ai .bub").first
        assert bubble.evaluate("b => parseFloat(getComputedStyle(b).fontSize)") < 15
        for author in ("ai", "me"):
            message = page.locator("#msgs .row." + author + " .bub").first
            assert message.evaluate("""(bubble, author) => {
                const incoming = author === 'ai';
                return ['::before','::after'].every(part => {
                    const tail = getComputedStyle(bubble, part);
                    return tail.clipPath.startsWith('path(') && tail.bottom === '-12px'
                        && parseFloat(incoming ? tail.left : tail.right) <= 14
                        && new DOMMatrix(tail.transform).a === (incoming ? -1 : 1);
                });
            }""", author)
            reactions = message.locator("..").locator(".message-reactions")
            if reactions.count():
                assert reactions.bounding_box()["y"] >= message.bounding_box()["y"] + message.bounding_box()["height"] + 12
        assert page.locator("#h-en").evaluate("n => n.getBoundingClientRect().right <= innerWidth")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.locator(".scene-glints i").first.evaluate("n => n.getAnimations().length") == 1
        page.evaluate("const now=Date.now.bind(Date); Date.now=()=>now()+20000")
        page.wait_for_function("document.getElementById('h-ava').dataset.presence === 'away'")
        assert page.locator(".scene-glints i").first.evaluate("n => n.getAnimations().length") == 1
        if width == 390:
            page.screenshot(path=str(OUT / "park-chat.png"), animations="disabled")
            page.emulate_media(reduced_motion="reduce")
            assert page.locator(".scene-glints i").first.evaluate("n => n.getAnimations().length") == 0
            page.emulate_media(reduced_motion="no-preference")

    configure()
    page.goto(BASE + "/app?tab=chat")
    page.locator("#input").fill("*Киваю.*\n\nДа.\n\n*Улыбаюсь.*\n\n**Хорошо.**")
    page.locator("#send").click()
    page.wait_for_function("!!document.querySelector('.chat-flight-card')")
    assert page.locator(".chat-flight-card .chat-stage-direction").count() == 2
    bubble = page.locator("#msgs .row.me .bub").last
    parts = bubble.locator(".chat-message-part")
    assert parts.all_text_contents() == ["Киваю.", "Да.", "Улыбаюсь.", "Хорошо."]
    assert parts.nth(1).evaluate("n => getComputedStyle(n).fontStyle") == "normal"
    assert parts.nth(2).evaluate("n => getComputedStyle(n).marginBlockStart") == "5px"
    page.locator("#msgs .reply-enter").wait_for(timeout=12000)
    page.locator("#msgs .reply-enter").wait_for(state="detached")
    page.locator("#input").blur()
    assert not page.locator(".chat-flight-card").count()
    page.screenshot(path=str(OUT / "chat.png"), animations="disabled")
    assert not errors, errors
    browser.close()
    print("Compact chat passed: random name saved, hidden onboarding nav, three mobile widths, idle glints, reduced motion and both message animations.")

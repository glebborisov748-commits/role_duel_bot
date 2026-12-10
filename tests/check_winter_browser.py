"""Seasonal calendar checks using the isolated repair-audit server."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8901"
OUT = Path("/workspace/previews/winter")
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 390, "height": 820})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))

    def configure(day, preserve=False):
        result = page.request.post(BASE + "/audit/control", data={
            "winter_date": day, "preserve_user": preserve, "reset_services": not preserve,
        })
        assert result.ok, result.text()

    def claim(day):
        page.locator(f'.winter-day[data-day="{day}"]').click()
        page.get_by_role("button", name="Забрать подарок").click()
        page.locator(f'.winter-day.winter-claimed[data-day="{day}"]').wait_for()

    configure("2026-12-10")
    page.goto(BASE + "/app?tab=chat")
    page.locator("#winter-chat").click()
    page.locator("#view-winter.on").wait_for()
    assert page.locator(".winter-day").count() == 30
    assert page.locator(".winter-day.winter-waiting").count() == 30
    assert page.locator(".winter-deadline").inner_text() == "Первая коробка откроется 11 декабря"
    page.wait_for_function("document.querySelector('.winter-hero img').naturalWidth > 0")

    configure("2026-12-31", preserve=True)
    page.goto(BASE + "/app?tab=winter")
    page.locator(".winter-today[data-day='21']").wait_for()
    assert page.locator(".winter-ready").count() == 21
    page.screenshot(path=str(OUT / "calendar.png"), animations="disabled")
    before = page.request.get(BASE + "/audit/report").json()["app"]["stats"]["bucks"]
    claim(1)
    after = page.request.get(BASE + "/audit/report").json()["app"]["stats"]["bucks"]
    assert after == before + 500
    repeated = page.evaluate("""async () => {
      const result = await fetch('/api/app/winter', {
        method: 'POST', headers: {'Content-Type': 'application/json', 'X-Telegram-Init-Data': Telegram.WebApp.initData},
        body: JSON.stringify({day: 1}),
      });
      return result.json();
    }""")
    assert not repeated["ok"] and repeated["state"]["stats"]["bucks"] == after
    claim(21)
    status = page.request.get(BASE + "/audit/report").json()["app"]["subscription"]
    assert status["level"] == "super_pro"

    configure("2027-01-20", preserve=True)
    page.set_viewport_size({"width": 320, "height": 740})
    page.emulate_media(reduced_motion="reduce")
    page.goto(BASE + "/app?tab=winter")
    claim(30)
    assert page.locator("#view-winter").evaluate("view => view.scrollWidth <= view.clientWidth")
    assert not page.locator(".winter-hero .winter-snow").is_visible()
    page.get_by_role("button", name="‹  Профиль").click()
    page.locator(".winter-avatar-frame").wait_for()

    configure("2027-01-21", preserve=True)
    page.goto(BASE + "/app?tab=profile")
    page.locator(".winter-avatar-frame").wait_for()
    assert page.locator(".winter-entry").count() == 0
    assert not page.locator("#winter-chat").is_visible()
    assert not errors, errors
    configure(None)
    browser.close()
    print("Winter browser passed: preview, calendar, delivery, claim once, PRO, finale and grace cutoff.")

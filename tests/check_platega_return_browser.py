"""Run against serve_repair_audit.py with Platega enabled and dummy credentials."""
import time

from playwright.sync_api import expect, sync_playwright


def run(browser, cold_start):
    page = browser.new_page(viewport={"width": 390, "height": 820}, is_mobile=True, has_touch=True)
    phase = {"paid": cold_start, "failed_refresh": False, "checks": 0}
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    product = "bucks_5000" if cold_start else "energizer_1"

    def state(route):
        response = route.fetch()
        data = response.json()
        current = data["state"]
        if cold_start and not phase["checks"]:
            current["pending_platega"] = ["test-order"]
        elif phase["paid"] and phase["checks"]:
            if not cold_start and not phase["failed_refresh"]:
                phase["failed_refresh"] = True
                route.abort()
                return
            receipt = {"id": "platega:test-order", "channel": "platega", "product": product,
                       "confirmed_epoch": time.time() + 2}
            if cold_start:
                receipt["bucks"] = 5000
            else:
                receipt["energizers"] = 1
                current["stats"]["energizers"] += 1
            current["payment_receipts"] = [receipt]
        route.fulfill(response=response, json=data)

    def payment(route):
        if route.request.method == "POST":
            route.fulfill(json={"ok": True, "order_id": "test-order", "url": "https://pay.test/order"})
        else:
            phase["checks"] += 1
            route.fulfill(json={"ok": True, "status": "paid" if phase["paid"] else "pending"})

    page.route("**/api/app/state", state)
    page.route("**/api/app/platega**", payment)
    page.goto("http://127.0.0.1:8901/app" + ("" if cold_start else "?checkout=" + product),
              wait_until="domcontentloaded")
    if not cold_start:
        expect(page.locator(".checkout-overlay")).to_be_visible(timeout=20000)
        page.evaluate("Telegram.WebApp.openLink = () => {}")
        starting = int(page.locator("#energy-count").text_content())
        with page.expect_response("**/api/app/platega/test-order"):
            page.locator(".checkout-submit").click()
        phase["paid"] = True
        page.evaluate("window.dispatchEvent(new Event('pageshow'))")
        expect(page.locator("#toast")).to_contain_text("Куплено · +1 энергетик", timeout=6000)
        expect(page.locator("#energy-count")).to_have_text(str(starting + 1))
        expect(page.locator(".checkout-overlay")).to_have_count(0)
        assert phase["failed_refresh"] and phase["checks"] >= 3
    else:
        expect(page.locator("#toast")).to_contain_text("Куплено · +5 000 баксов", timeout=20000)
    assert page.evaluate("JSON.parse(localStorage.getItem('rd-platega-orders') || '[]')") == []
    assert not errors, errors
    page.unroute_all(behavior="wait")
    page.close()


with sync_playwright() as pw:
    chromium = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    run(chromium, False)
    run(chromium, True)
    chromium.close()
    print("Platega: resume, failed state refresh, balance, cold start and receipts passed.")

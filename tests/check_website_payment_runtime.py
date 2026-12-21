"""Exercise web checkout with signed local tokens and a mocked Platega API."""
import asyncio
import os
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import jwt
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from cryptography.hazmat.primitives.asymmetric import rsa

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.update(
    BOT_TOKEN="123456:TEST_ONLY", PROVOD_API_KEY="test",
    DATA_DIR=tempfile.mkdtemp(prefix="rd-website-pay-"), WEBAPP_URL="https://role.test",
    TELEGRAM_LOGIN_CLIENT_ID="123456", PLATEGA_MERCHANT_ID="test-merchant", PLATEGA_SECRET="test-secret",
    PLATEGA_REVIEW_MODE="0",
)
import app

UID = 24680
ORIGIN = "https://role.test"


async def run():
    user = app.get_user(UID)
    user.update(personality_ready=True, agreement_accepted=True, lang="ru", bucks=100, energizers=2)
    app.save_data(app.user_data)
    app.bot.send_message = AsyncMock()
    server = web.Application()
    server.add_routes([
        web.get("/pay", app.website_checkout_page),
        web.post("/api/pay", app.website_checkout_invoice),
        web.post("/api/app/invoice", app.api_app_invoice_handler),
        web.post("/api/shop/energizer/invoice", app.api_shop_energizer_invoice_handler),
        web.post("/api/platega/callback", app.platega_callback_handler),
    ])

    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    app._telegram_login_keys = SimpleNamespace(
        get_signing_key_from_jwt=lambda _: SimpleNamespace(key=private.public_key()),
    )
    invoices = {}
    provider_posts = []

    def provider(request):
        import json
        assert request.headers["X-MerchantId"] == app.PLATEGA_MERCHANT_ID
        if request.method == "POST":
            assert request.url.path == "/transaction/process"
            body = json.loads(request.content)
            key = f"transaction-{len(provider_posts) + 1}"
            provider_posts.append(body)
            invoices[key] = {"id": key, "status": "PENDING", "payload": body["payload"],
                             "paymentDetails": body["paymentDetails"]}
            return httpx.Response(200, json={"transactionId": key, "redirect": f"https://pay.test/{key}"})
        return httpx.Response(200, json=invoices[request.url.path.rsplit("/", 1)[-1]])

    actual_http = httpx.AsyncClient
    with patch.object(app.httpx, "AsyncClient", side_effect=lambda **kw: actual_http(
            transport=httpx.MockTransport(provider), **kw)):
        async with TestClient(TestServer(server)) as browser:
            with patch.object(app, "PLATEGA_REVIEW_MODE", True):
                preview = await browser.get("/pay")
                markup = await preview.text()
                assert preview.ok and "STANDARD · 30 дней" in markup
                assert "Фотожетоны ×" in markup and "Оплата пока недоступна." in markup
                assert '<summary class="btn">Выбрать оплату ' in markup
                for title in ("SUPER PRO · 30 дней", "SUPER PRO · 7 дней", "ELITE · 30 дней", "ELITE · 7 дней", "Романтическая сцена"):
                    assert title in markup
                assert markup.count('<article class="card">') == 22
                assert "intim_scene" not in app.website_payment_catalog()
                assert "website-pay-script" not in markup and not preview.cookies
                blocked = await browser.post("/api/pay", json={"product": "subscribe_standard"})
                assert blocked.status == 503 and not provider_posts
                with patch.object(app.bot, "create_invoice_link", new_callable=AsyncMock) as invoice:
                    for endpoint in ("/api/app/invoice", "/api/shop/energizer/invoice"):
                        blocked = await browser.post(endpoint,json={"payload":"energizer_2","method":"stars"})
                        assert blocked.status==401
                    invoice.assert_not_awaited()
            page = await browser.get("/pay")
            assert page.ok, await page.text()
            assert "telegram-login.js" in await page.text()
            nonce = page.cookies["rd_checkout_nonce"].value
            assert page.cookies["rd_checkout_nonce"]["httponly"]
            now = int(time.time())
            claims = {"iss": "https://oauth.telegram.org", "aud": "123456", "sub": "999",
                      "id": UID, "iat": now, "exp": now + 600, "nonce": nonce}
            login = jwt.encode(claims, private, algorithm="RS256")

            base_headers = {"Origin": ORIGIN, "Cookie": f"rd_checkout_nonce={nonce}"}
            product = "energizer_2"
            quote = app.product_rub(product)
            order = {"product": product, "method": "card", "amount": quote, "login": login}

            async def submit(payload, **headers):
                return await browser.post("/api/pay", json=payload, headers={**base_headers, **headers})

            assert (await submit(order, Origin="https://other.test")).status == 403
            assert (await submit({**order, "login": jwt.encode(dict(claims, nonce="wrong"), private, algorithm="RS256")})).status == 401
            assert (await submit({**order, "amount": 1})).status == 409
            assert not provider_posts
            assert (await (await submit(order)).json())["url"] == "https://pay.test/transaction-1"
            assert (await (await submit(order)).json())["url"] == "https://pay.test/transaction-1"
            assert (await (await submit({**order, "method": "sbp"})).json())["url"] == "https://pay.test/transaction-2"
            assert [entry["paymentMethod"] for entry in provider_posts] == [11, 2]
            assert app.available_payment_methods(product) == ["stars"]

            callback_headers = {"X-MerchantId": app.PLATEGA_MERCHANT_ID, "X-Secret": app.PLATEGA_SECRET}

            async def callback(key, **headers):
                return await browser.post("/api/platega/callback", json={"id": key, "status": "CONFIRMED"},
                                          headers={**callback_headers, **headers})

            assert (await callback("transaction-1", **{"X-Secret": "wrong"})).status == 403
            assert (await callback("transaction-1")).ok and user["energizers"] == 2
            assert not app.payment_receipts(user)
            invoices["transaction-1"]["status"] = "CONFIRMED"
            invoices["transaction-1"]["paymentDetails"]["amount"] = quote - 1
            assert (await callback("transaction-1")).ok and user["energizers"] == 2
            assert not app.payment_receipts(user)
            invoices["transaction-1"]["paymentDetails"]["amount"] = quote
            assert all(response.ok for response in await asyncio.gather(callback("transaction-1"), callback("transaction-1")))
            assert user["energizers"] == 4 and len(user["pending_payments"]) == 1
            saved = app.load_data()[str(UID)]
            assert saved["energizers"] == 4
            assert list(saved["website_payment_receipts"]) == ["transaction-1"]
            assert saved["website_payment_receipts"]["transaction-1"]["amount"] == quote
            receipt=app.payment_receipts(user)
            assert len(receipt)==1 and receipt[0]["product"]==product
            assert receipt[0]["channel"]=="platega" and receipt[0]["confirmed_epoch"]>0

            expiry = (app.datetime.now()+app.timedelta(days=15)).isoformat()
            user['subscription'] = dict(level='super_pro',active=True,expires_at=expiry,term_days=30)
            app.save_data(app.user_data)
            plans = await (await submit(dict(login=login,action='plans'))).json()
            upgrade = plans['upgrade']
            assert upgrade['rub'] == 250 and upgrade['stars'] == 200
            assert app.checkout_products(user)['upgrade_to_elite']['rub'] == 250
            assert (await submit({**order,'product':'subscribe_super','amount':app.product_rub('subscribe_super')})).status == 409
            upgrade_order = {**order,'product':upgrade['payload'],'amount':upgrade['rub']}
            assert (await submit({**upgrade_order,'amount':1})).status == 409
            assert (await submit(upgrade_order)).ok
            invoices['transaction-3']['status'] = 'CONFIRMED'
            assert (await callback('transaction-3')).ok
            assert user['subscription']['level']=='elite' and user['subscription']['expires_at']==expiry
            assert not (await submit(upgrade_order)).ok
            assert app.product_stars('story_scene') == 15 and app.product_rub('story_scene') == 18
            before = user.get('intim_scenes', 0)
            assert (await submit({**order,'product':'story_scene','amount':18})).ok
            invoices['transaction-4']['status'] = 'CONFIRMED'
            for _ in range(2):
                assert (await callback('transaction-4')).ok
            assert user['intim_scenes'] == before + 1

    print("Website checkout passed: signed login, price checks, card and SBP, pending reuse, verified callback, exactly-once grants.")


asyncio.run(run())

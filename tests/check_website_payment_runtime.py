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
            invoices["transaction-1"]["status"] = "CONFIRMED"
            invoices["transaction-1"]["paymentDetails"]["amount"] = quote - 1
            assert (await callback("transaction-1")).ok and user["energizers"] == 2
            invoices["transaction-1"]["paymentDetails"]["amount"] = quote
            assert all(response.ok for response in await asyncio.gather(callback("transaction-1"), callback("transaction-1")))
            assert user["energizers"] == 4 and len(user["pending_payments"]) == 1
            saved = app.load_data()[str(UID)]
            assert saved["energizers"] == 4
            assert list(saved["website_payment_receipts"]) == ["transaction-1"]
            assert saved["website_payment_receipts"]["transaction-1"]["amount"] == quote

    print("Website checkout passed: signed login, price checks, card and SBP, pending reuse, verified callback, exactly-once grants.")


asyncio.run(run())

"""Exercise web checkout with signed local tokens and a mocked Platega API."""
import asyncio
import hashlib
import hmac
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from urllib.parse import urlencode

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


def mini_app_headers(uid):
    fields = {"auth_date": str(int(time.time())), "user": json.dumps({"id": uid})}
    data = "\n".join(f"{key}={value}" for key, value in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", app.BOT_TOKEN.encode(), hashlib.sha256).digest()
    fields["hash"] = hmac.new(secret, data.encode(), hashlib.sha256).hexdigest()
    return {"X-Telegram-Init-Data": urlencode(fields)}


async def run():
    user = app.get_user(UID)
    user.update(verified=True, personality_ready=True, agreement_accepted=True, lang="ru", bucks=100, energizers=2)
    other = app.get_user(UID + 1)
    other.update(verified=True, personality_ready=True, agreement_accepted=True)
    app.save_data(app.user_data)
    app.bot.send_message = AsyncMock()
    server = web.Application()
    server.add_routes([
        web.get("/pay", app.website_checkout_page),
        web.post("/api/pay", app.website_checkout_invoice),
        web.post("/api/app/invoice", app.api_app_invoice_handler),
        web.post("/api/shop/energizer/invoice", app.api_shop_energizer_invoice_handler),
        web.post("/api/platega/callback", app.platega_callback_handler),
        web.post("/api/app/platega", app.api_app_platega_handler),
        web.get("/api/app/platega/{order_id}", app.api_app_platega_status_handler),
        web.post("/api/shop/energizer/platega", app.api_app_platega_handler),
    ])

    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    app._telegram_login_keys = SimpleNamespace(
        get_signing_key_from_jwt=lambda _: SimpleNamespace(key=private.public_key()),
    )
    invoices = {}
    provider_posts = []
    provider_gets = []
    creation_fields = {}

    def provider(request):
        assert request.headers["X-MerchantId"] == app.PLATEGA_MERCHANT_ID
        if request.method == "POST":
            assert request.url.path == "/transaction/process"
            body = json.loads(request.content)
            assert "id" not in body
            assert body["metadata"] == {"user_email": f"{UID}@telegram.org"}
            key = f"transaction-{len(provider_posts) + 1}"
            provider_posts.append(body)
            invoices[key] = {"id": key, "status": "PENDING", "payload": body["payload"],
                             "paymentDetails": body["paymentDetails"]}
            return httpx.Response(200, json={"transactionId": key, "redirect": f"https://pay.test/{key}", **creation_fields})
        provider_gets.append(request.url.path)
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

            async def callback(key, status="CONFIRMED", *, payment=None, **headers):
                event = {"id": key, "status": status, **(payment or {})}
                return await browser.post("/api/platega/callback", json=event,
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

            checkout = "/api/app/platega"
            owner_headers = mini_app_headers(UID)
            purchase = {"product": product, "method": "sbp", "amount": app.product_rub(product, user)}
            assert (await browser.post(checkout, json=purchase)).status == 401
            with patch.object(app, "PLATEGA_REVIEW_MODE", True):
                assert (await browser.post(checkout, json=purchase, headers=owner_headers)).status == 400
            with patch.object(app, "STAGING_MODE", True), patch.object(app, "staging_allowed", return_value=True):
                assert (await browser.post(checkout, json=purchase, headers=owner_headers)).status == 400
            assert (await browser.post(checkout, json={**purchase, "product": "intim_scene"}, headers=owner_headers)).status == 400
            assert (await browser.post(checkout, json={**purchase, "method": "stars"}, headers=owner_headers)).status == 400
            assert len(provider_posts) == 4

            async def create_energizer_order(method):
                response = await browser.post(checkout, json={**purchase, "method": method}, headers=owner_headers)
                assert response.ok, await response.text()
                return await response.json()

            sbp = await create_energizer_order("sbp")
            assert await create_energizer_order("sbp") == sbp
            card = await create_energizer_order("card")
            crypto = await create_energizer_order("crypto")
            assert [entry["paymentMethod"] for entry in provider_posts[-3:]] == [2, 11, 13]
            assert all(entry["paymentDetails"] == {"amount": app.product_rub(product, user), "currency": "RUB"}
                       for entry in provider_posts[-3:])
            assert all(entry["return"] == entry["failedUrl"] == app.PLATEGA_RETURN_URL for entry in provider_posts[-3:])
            assert sbp["url"] == f'https://pay.test/{sbp["order_id"]}'
            persisted = app.load_data()[str(UID)]["pending_payments"]
            assert any(row["invoice_id"] == sbp["order_id"] and row["mini_app"] for row in persisted)

            async def order_status(order, headers=owner_headers):
                return await browser.get(f'{checkout}/{order["order_id"]}', headers=headers)

            initial_checks = len(provider_gets)
            assert (await order_status(sbp, {})).status == 401
            assert (await order_status(sbp, mini_app_headers(UID + 1))).status == 404
            assert len(provider_gets) == initial_checks
            assert (await (await order_status(sbp)).json())["status"] == "pending"
            before = user["energizers"]
            card_id = card["order_id"]
            invoices[card_id]["status"] = "CANCELED"
            assert (await callback(card_id, status="CANCELED")).ok
            canceled = await (await order_status(card)).json()
            assert canceled["status"] == "canceled" and canceled["label"] == app.product_invoice_texts(user, product)[0]
            assert any(row["invoice_id"] == card_id and row.get("canceled_at")
                       for row in app.load_data()[str(UID)]["pending_payments"])
            assert user["energizers"] == before
            sbp_id = sbp["order_id"]
            invoices[sbp_id]["status"] = "CONFIRMED"
            quoted = invoices[sbp_id]["paymentDetails"]["amount"]
            invoices[sbp_id]["paymentDetails"]["amount"] = quoted - 1
            assert (await callback(sbp_id)).status == 503
            assert user["energizers"] == before
            assert (await (await order_status(sbp)).json())["status"] == "review"
            assert user["energizers"] == before
            invoices[sbp_id]["paymentDetails"]["amount"] = quoted
            assert all(response.ok for response in await asyncio.gather(callback(sbp_id), callback(sbp_id)))
            assert user["energizers"] == before + 2
            assert app.load_data()[str(UID)]["energizers"] == before + 2
            assert (await (await order_status(sbp)).json())["status"] == "paid"
            assert (await (await order_status(crypto)).json())["status"] == "pending"

            legacy = await browser.post("/api/shop/energizer/platega", json={"pack": product, "method": "crypto"}, headers=owner_headers)
            assert await legacy.json() == crypto
            legacy_bucks = await browser.post("/api/shop/energizer/platega", json={"pack": "bucks_5000", "method": "crypto"}, headers=owner_headers)
            assert legacy_bucks.status == 400

            async def submit_catalog(product_key, method, amount=None):
                item = app.checkout_products(user)[product_key]
                assert method in item["platega_methods"]
                return await browser.post(checkout, json={"product": product_key, "method": method,
                    "amount": item["rub"] if amount is None else amount}, headers=owner_headers)

            async def confirm_catalog(product_key, method):
                response = await submit_catalog(product_key, method)
                assert response.ok, await response.text()
                new_order = await response.json()
                invoice_id = new_order["order_id"]
                assert (await (await order_status(new_order)).json())["status"] == "pending"
                invoices[invoice_id]["status"] = "CONFIRMED"
                assert (await callback(invoice_id)).ok
                assert (await (await order_status(new_order)).json())["status"] == "paid"
                return new_order

            assert (await submit_catalog("bucks_5000", "card", amount=1)).status == 409
            def card_rejected(request):
                assert json.loads(request.content)["paymentMethod"] == 11
                return httpx.Response(422, json={"error":"fixture"})
            with patch.object(app.httpx, "AsyncClient", side_effect=lambda **kw: actual_http(
                    transport=httpx.MockTransport(card_rejected), **kw)):
                before = list(user.get("pending_payments", []))
                rejected = await submit_catalog("bucks_5000", "card")
                assert rejected.status == 502 and "по карте" in (await rejected.json())["message"]
                assert before == user.get("pending_payments", [])
            previous_bucks = user["bucks"]
            bucks_order = await confirm_catalog("bucks_5000", "card")
            assert (await callback(bucks_order["order_id"])).ok
            assert user["bucks"] == previous_bucks + 5000

            user["subscription"].update(active=False, level=None, expires_at=None)
            app.save_data(app.user_data)
            await confirm_catalog("subscribe_standard", "sbp")
            expiry = user["subscription"]["expires_at"]
            assert user["subscription"]["level"] == "standard"
            assert (await submit_catalog("subscribe_standard", "sbp")).status == 409
            await confirm_catalog("upgrade_to_pro", "card")
            assert user["subscription"]["level"] == "pro" and user["subscription"]["expires_at"] == expiry

            photo_pack = next(iter(app.photo_wallet.PACKS))
            with patch.object(app, "photo_service", return_value={"available": True}):
                previous_photos = app.photo_wallet.balance(user)
                await confirm_catalog(photo_pack, "crypto")
                assert app.photo_wallet.balance(user) == previous_photos + app.photo_wallet.PACKS[photo_pack][0]

            user["energy"] = 0
            user["sleep_until"] = (app.datetime.now() + app.timedelta(hours=1)).isoformat()
            app.save_data(app.user_data)
            await confirm_catalog("wake_now", "sbp")
            assert user["energy"] == app.ENERGY_MAX and user["sleep_until"] is None
            user["dead"] = True
            app.save_data(app.user_data)
            assert (await submit_catalog("bucks_5000", "card")).status == 409
            await confirm_catalog("defibrillator", "card")
            assert not user["dead"]

            with patch.object(app, "platega_restricted_products", return_value={"bucks_5000", "upgrade_to_super"}):
                catalog = app.checkout_products(user)
                assert "platega_methods" not in catalog["bucks_5000"]
                assert "platega_methods" not in catalog["upgrade_to_super"]
                count = len(provider_posts)
                for key in ("bucks_5000", "upgrade_to_super"):
                    response = await browser.post(checkout, headers=owner_headers,
                        json={"product": key, "method": "sbp", "amount": catalog[key]["rub"]})
                    assert response.status == 400
                assert len(provider_posts) == count
            trial = app.TRIAL_ENERGIZER
            trial_card = app.serialize_shop_state(user)["energizer_packs"][0]
            assert trial_card["key"] == trial and trial_card["amount"] == 1 and trial_card["rub"] == 2
            assert trial_card["stars"] is None and app.checkout_products(user)[trial]["stars"] is None
            native = await browser.post("/api/app/invoice", json={"payload": trial, "method": "stars"}, headers=owner_headers)
            assert not (await native.json())["ok"]
            assert (await submit_catalog(trial, "sbp", amount=3)).status == 409
            previous_energy = user["energizers"]
            response = await submit_catalog(trial, "sbp")
            assert response.ok
            trial_order = await response.json()
            trial_id = trial_order["order_id"]
            assert provider_posts[-1]["paymentDetails"] == {"amount": 2, "currency": "RUB"}
            invoices[trial_id]["status"] = "CONFIRMED"
            invoices[trial_id]["paymentDetails"] = {"amount": "2.28", "currency": "RUB"}
            invoices[trial_id].pop("payload")
            confirmation = {"amount": 2, "currency": "RUB", "payload": f"{UID}:{trial}"}
            await app.poll_mini_app_platega_orders({})
            assert user["energizers"] == previous_energy
            for invalid in ({"amount": 2.28}, {"currency": "USD"}, {"payload": f"{UID + 1}:{trial}"}):
                assert (await callback(trial_id, payment={**confirmation, **invalid})).status == 503
                assert user["energizers"] == previous_energy
            assert (await callback(trial_id, payment=confirmation, **{"X-Secret": "wrong"})).status == 403
            invoices[trial_id]["paymentDetails"]["amount"] = "1.99"
            assert (await callback(trial_id, payment=confirmation)).status == 503
            assert user["energizers"] == previous_energy
            stored_trial = next(row for row in app.load_data()[str(UID)]["pending_payments"] if row["invoice_id"] == trial_id)
            assert stored_trial["original_price_confirmed"] is True
            invoices[trial_id]["paymentDetails"]["amount"] = "2.28"
            invoices[trial_id]["payload"] = f"{UID + 1}:{trial}"
            await app.poll_mini_app_platega_orders({})
            assert user["energizers"] == previous_energy
            invoices[trial_id].pop("payload")
            await asyncio.gather(app.poll_mini_app_platega_orders({}), callback(trial_id, payment=confirmation))
            assert (await (await order_status(trial_order)).json())["status"] == "paid"
            assert (await callback(trial_id, payment=confirmation)).ok and user["energizers"] == previous_energy + 1
            trial_receipt = next(receipt for receipt in app.payment_receipts(user) if receipt["product"] == trial)
            assert trial_receipt["energizers"] == 1
            with patch.object(app, "PLATEGA_REVIEW_MODE", True):
                assert not any(pack["key"] == trial for pack in app.serialize_shop_state(user)["energizer_packs"])
                assert not app.checkout_products(user)[trial]["platega_methods"]

            # Reconcile a missed callback and recheck a canceled order after a restart.
            card_id, crypto_id = card["order_id"], crypto["order_id"]
            invoices[card_id]["status"] = invoices[crypto_id]["status"] = "CONFIRMED"
            previous_energy = user["energizers"]
            await app.poll_mini_app_platega_orders({})
            assert (await (await order_status(card)).json())["status"] == "paid"
            assert (await (await order_status(crypto)).json())["status"] == "paid"
            assert user["energizers"] == previous_energy + 4
            assert (await callback(card_id)).ok
            await app.poll_mini_app_platega_orders({})
            assert app.load_data()[str(UID)]["energizers"] == previous_energy + 4

            legacy_id, mismatch_id = "legacy-canceled-bucks", "legacy-canceled-unverified"
            user["mini_app_canceled_payments"] = [legacy_id, mismatch_id]
            app.save_data(app.user_data)
            for key, amount in ((legacy_id, app.product_rub("bucks_5000")), (mismatch_id, 13.68)):
                invoices[key] = {"id": key, "status": "CONFIRMED", "payload": f"{UID}:bucks_5000",
                                 "paymentDetails": {"amount": amount, "currency": "RUB"}, "paymentMethod": "SBPQR"}
            previous_bucks = user["bucks"]
            await asyncio.gather(app.poll_mini_app_platega_orders({}), callback(legacy_id))
            assert (await (await order_status({"order_id": legacy_id})).json())["status"] == "paid"
            saved = app.load_data()[str(UID)]
            assert saved["bucks"] == previous_bucks + 5000
            assert saved["mini_app_canceled_payments"] == [mismatch_id]
            assert not any(row["invoice_id"] == mismatch_id for row in saved["pending_payments"])

            # A return without any webhook: verify the merchant transaction, coalesce
            # repeated lifecycle events, persist before waiting for a Telegram message.
            creation_fields.update(paymentDetails="12 RUB")
            fast = await (await submit_catalog("bucks_5000", "sbp")).json()
            creation_fields.clear()
            fid = fast["order_id"]
            assert fid in app.recent_platega_orders(app.load_data()[str(UID)])
            invoices[fid].update(status="CONFIRMED", paymentDetails={"amount": 13.68, "currency": "RUB"})
            before_bucks = user["bucks"]
            gate = asyncio.Event()
            with patch.object(app.bot, "send_message", new_callable=AsyncMock) as message:
                async def slow(*args, **kwargs):
                    await gate.wait()
                message.side_effect = slow
                results = await asyncio.wait_for(asyncio.gather(*(order_status(fast) for _ in range(4))), 2)
                gate.set()
                for response in results:
                    assert (await response.json())["status"] == "paid"
                assert message.await_count == 1
            assert provider_gets.count("/transaction/" + fid) == 1
            assert (await callback(fid)).ok
            assert app.load_data()[str(UID)]["bucks"] == before_bucks + 5000
            assert fid not in app.recent_platega_orders(user)
            assert app.payment_receipts(user)[-1]["bucks"] == 5000

            # A legacy order can be restored only with evidence for the difference.
            invoices[mismatch_id]["comission"] = 1.68
            await app.poll_mini_app_platega_orders({})
            assert user["bucks"] == before_bucks + 10000
            assert user["mini_app_canceled_payments"] == []

            # An outage or merchant mismatch must not grant or cancel an order.
            lost = await (await submit_catalog(trial, "sbp")).json()
            lid = lost["order_id"]
            previous_energy = user["energizers"]
            with patch.object(app, "platega_transaction", side_effect=httpx.ReadTimeout("offline")):
                assert (await (await order_status(lost)).json())["status"] == "pending"
            invoices[lid].update(status="CONFIRMED", mechantId="wrong")
            assert (await callback(lid)).status == 503
            assert user["energizers"] == previous_energy
            invoices[lid].update(mechantId=app.PLATEGA_MERCHANT_ID, paymentDetails="2.28 RUB", comission=0.28)
            app._platega_refresh_cooldown.clear()
            await asyncio.gather(order_status(lost), callback(lid), app.poll_mini_app_platega_orders({}))
            assert app.load_data()[str(UID)]["energizers"] == previous_energy + 1
            assert (await (await order_status(lost)).json())["status"] == "paid"

            # A late successful status must win over a previous cancellation even after two days.
            late = await (await submit_catalog(trial, "sbp")).json()
            late_id = late["order_id"]
            invoices[late_id]["status"] = "CANCELED"
            assert (await callback(late_id, status="CANCELED")).ok
            pending = next(row for row in user["pending_payments"] if row["invoice_id"] == late_id)
            pending["canceled_at"] = (app.datetime.now() - app.timedelta(days=4)).isoformat()
            invoices[late_id]["status"] = "CONFIRMED"
            await app.poll_mini_app_platega_orders({})
            assert user["energizers"] == previous_energy + 2
            assert (await callback(late_id)).ok and user["energizers"] == previous_energy + 2

            # A storage failure must not leave a phantom receipt or lose the order.
            retry = await (await submit_catalog(trial, "sbp")).json()
            retry_id = retry["order_id"]
            invoices[retry_id]["status"] = "CONFIRMED"
            with patch.object(app, "save_data", side_effect=[None, OSError("disk full")]):
                assert (await callback(retry_id)).status == 503
            assert retry_id not in user["website_payment_receipts"]
            assert user["energizers"] == previous_energy + 2
            assert (await callback(retry_id)).ok
            assert app.load_data()[str(UID)]["energizers"] == previous_energy + 3

            # Every eligible SKU goes through all three external methods. Read the
            # persisted receipt and inventory after a lost callback, then replay it.
            with patch.object(app, "photo_service", return_value={"available": True}), \
                    patch.object(app.photo_generation, "token", return_value="fixture"):
                products = set(app.mini_app_platega_prices(user, None))
                products.update(["upgrade_to_pro", "upgrade_to_super", "upgrade_to_elite"])
                for sku in sorted(products):
                    for method in app.PLATEGA_MINI_APP_METHODS:
                        source = {"upgrade_to_pro": "standard", "upgrade_to_super": "pro",
                                  "upgrade_to_elite": "super_pro"}.get(sku)
                        user["subscription"] = {"level": source, "active": bool(source), "term_days": 30,
                            "expires_at": (app.datetime.now() + app.timedelta(days=10)).isoformat() if source else None}
                        user.update(style="warm", dead=sku == "defibrillator", energy=0)
                        app.save_data(app.user_data)
                        balances = (user["bucks"], user["energizers"], app.photo_wallet.balance(user),
                                    user.get("portrait_credits", 0), user.get("intim_scenes", 0))
                        response = await submit_catalog(sku, method)
                        assert response.ok, (sku, method, await response.text())
                        order = await response.json()
                        key = order["order_id"]
                        invoices[key]["status"] = "CONFIRMED"
                        assert (await (await order_status(order)).json())["status"] == "paid", (sku, method)
                        assert (await callback(key)).ok
                        saved = app.load_data()[str(UID)]
                        receipt = saved["website_payment_receipts"][key]
                        assert receipt["product"] == sku and receipt["method"] == method
                        if sku in app.BUCKS_PACKS:
                            assert saved["bucks"] == balances[0] + app.BUCKS_PACKS[sku]
                        elif sku in app.ENERGIZER_PACKS or sku == trial:
                            assert saved["energizers"] == balances[1] + (1 if sku == trial else app.ENERGIZER_PACKS[sku]["amount"])
                        elif sku in app.photo_wallet.PACKS:
                            assert app.photo_wallet.balance(saved) == balances[2] + app.photo_wallet.PACKS[sku][0]
                        elif sku == "avatar_generate":
                            assert saved["portrait_credits"] == balances[3] + 1
                        elif sku == "story_scene":
                            assert saved["intim_scenes"] == balances[4] + 1
                        elif sku == "wake_now":
                            assert saved["energy"] == app.ENERGY_MAX
                        elif sku == "defibrillator":
                            assert not saved["dead"]
                        elif source:
                            expected = {"standard": "pro", "pro": "super_pro", "super_pro": "elite"}
                            assert saved["subscription"]["level"] == expected[source]
                        else:
                            assert saved["subscription"]["active"]
                            assert saved["subscription"]["level"] == app.subscription_payload_level(sku)
                print(f"Verified {len(products)} products across {len(app.PLATEGA_MINI_APP_METHODS)} methods.")
            assert app.available_payment_methods(product) == ["stars"]

    print("Website and Mini App checkout passed: catalog eligibility, order ownership, pricing, cancellation, original-price validation, background reconciliation and exactly-once grants.")


asyncio.run(run())

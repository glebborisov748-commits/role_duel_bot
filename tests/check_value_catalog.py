"""Smoke test both catalogs in isolated bot processes without payment calls."""
import os
import subprocess
import sys
import tempfile

for catalog in ('current', 'value-v1'):
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, BOT_TOKEN='123456:TEST_ONLY', PROVOD_API_KEY='mock',
                   DATA_DIR=tmp, RD_PRICE_CATALOG=catalog)
        subprocess.run([sys.executable, '-c', '''
import os
import app, photo_wallet, premium_rules
from datetime import datetime, timedelta
value = os.environ['RD_PRICE_CATALOG']=='value-v1'
assert app.product_stars('defibrillator')==39
assert app.product_rub('defibrillator')==49
assert app.product_stars('wake_now')==19
assert app.product_stars('subscribe_pro_week')==119
assert app.product_stars('subscribe_pro')==359
assert photo_wallet.MONTHLY['elite']==80
assert premium_rules.PHOTO_LIMITS[7]['elite']==18
assert 'photo_100' not in photo_wallet.PACKS
for key,rub in app.plan_economy.PHOTO_PACK_RUB.items():
    assert app.product_rub(key)==rub
for key,(stars,rub) in app.plan_economy.EXTRA_PRICES.items():
    if key not in ('spin_paid_20','spin_paid_webapp'):
        assert app.product_stars(key)==stars and app.product_rub(key)==rub
coupon={'coupon':{'discount':.15,'until':(datetime.now()+timedelta(days=1)).isoformat()}}
for key,rub in app.plan_economy.PHOTO_PACK_RUB.items():
    expected=round(rub*app.product_stars(key,coupon)/app.PRODUCTS[key]['stars'])
    assert app.product_rub(key,coupon)==expected
last = float('inf')
for key,(amount,stars) in photo_wallet.PACKS.items():
    assert app.product_stars(key)==stars and stars/amount<last
    last=stars/amount
    assert photo_wallet.ALL_PACKS[key][0]==amount
    credits=amount*photo_wallet.CREDITS_PER_PHOTO
    for world,cost in (('anime',1),('realism',2)):
        title,description,_=app.product_invoice_texts({'lang':'ru','world':world},key)
        assert title==f'Фотожетоны ×{credits}'
        assert f'({credits//cost} фото для твоего персонажа в 1K)' in description
    title,description,_=app.product_invoice_texts({'lang':'ru'},key)
    assert description==title
for uid,days,quota in ((10001,7,photo_wallet.WEEKLY),(10002,30,photo_wallet.MONTHLY)):
    user=app.get_user(uid)
    before=photo_wallet.available(user)
    app.grant_subscription_days(user,'standard',days)
    available=photo_wallet.available(user)
    assert available==before+quota['standard']*photo_wallet.CREDITS_PER_PHOTO
    app._reset_daily_quota_if_needed(user)
    user['last_daily_reset']='2000-01-01'
    app._reset_daily_quota_if_needed(user)
    assert photo_wallet.available(user)==available
    user['photo_grants'][0]['expires_at']=(datetime.now()-timedelta(days=1)).isoformat()
    assert photo_wallet.available(user)==before
assert not app.SCENES_ENABLED
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from decimal import Decimal
msg = SimpleNamespace(from_user=SimpleNamespace(id=app.MAIN_ADMIN_ID),
                      chat=SimpleNamespace(type='private'), answer=AsyncMock())
models = {app.photo_generation.model_for(world,gender,tier): Decimal('0.035')
          for tier in photo_wallet.MONTHLY
          for world,gender in [('anime','female'),('anime','male'),('realism','female')]}
with patch.object(app.photo_generation,'token',return_value='mock'), patch.object(
        app.photo_generation,'portrait_quotes',new=AsyncMock(return_value=models)):
    asyncio.run(app.photo_prices_cmd(msg))
report = msg.answer.await_args.args[0]
assert len(report)<4096 and 'Сейчас' in report
assert 'Текущие пакеты' in report and ('есть превышение' in report or 'в пределах бюджета' in report)

print('Catalog passed:',os.environ['RD_PRICE_CATALOG'])
'''], env=env, check=True)

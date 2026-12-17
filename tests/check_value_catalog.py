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
value = os.environ['RD_PRICE_CATALOG']=='value-v1'
assert app.product_stars('defibrillator')==(15 if value else 50)
assert app.product_rub('defibrillator')==(18 if value else 60)
assert app.product_stars('wake_now')==(9 if value else 25)
assert app.product_stars('subscribe_pro_week')==(69 if value else 89)
assert app.product_stars('subscribe_pro')==199
assert photo_wallet.MONTHLY['elite']==(90 if value else 40)
assert premium_rules.PHOTO_LIMITS[7]['elite']==(22 if value else 10)
assert ('photo_100' in photo_wallet.PACKS)==value
last = float('inf')
for key,(amount,stars) in photo_wallet.PACKS.items():
    assert app.product_stars(key)==stars and stars/amount<last
    last=stars/amount
    assert photo_wallet.ALL_PACKS[key][0]==amount
    credits=amount*photo_wallet.CREDITS_PER_PHOTO
    for world,cost in (('anime',1),('realism',2)):
        title,description,_=app.product_invoice_texts({'lang':'ru','world':world},key)
        assert title==f'Фотокредиты ×{credits}'
        assert f'({credits//cost} фото для твоего персонажа в 1K)' in description
    title,description,_=app.product_invoice_texts({'lang':'ru'},key)
    assert description==title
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
assert len(report)<4096 and ('Проект' in report)==(not value)
assert 'есть превышение' in report

print('Catalog passed:',os.environ['RD_PRICE_CATALOG'])
'''], env=env, check=True)

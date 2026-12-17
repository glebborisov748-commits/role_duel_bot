import unittest
from datetime import datetime

from plan_economy import SUBSCRIPTION_DISCOUNT_LIMIT, SUBSCRIPTION_PRICES
from test_core import literal, load_functions


class WeekendPrices(unittest.TestCase):
    def test_monthly_sale_matches_in_stars_and_rubles(self):
        ns = {key: literal(key) for key in (
            'SUB_SALE_WEEKDAYS', 'SUB_SALE_PRODUCTS')}
        ns.update(SUBSCRIPTION_PRICES=SUBSCRIPTION_PRICES, BUCKS_PACKS={},
                  SUB_SALE_DISCOUNT=SUBSCRIPTION_DISCOUNT_LIMIT,
                  datetime=datetime, coupon_active=lambda user: False,
                  regular_stars=lambda key: SUBSCRIPTION_PRICES[key][0])
        load_functions({'sub_sale_active', 'product_discount', 'product_stars', 'product_rub'}, ns)
        for day in range(14, 22):
            ns['local_now'] = lambda: datetime(2026, 12, day)
            for key, (stars, rubles) in SUBSCRIPTION_PRICES.items():
                with self.subTest(day=day, product=key):
                    sale = 18 <= day <= 20 and key in ('subscribe_super', 'subscribe_elite')
                    multiplier = 1 - SUBSCRIPTION_DISCOUNT_LIMIT if sale else 1
                    self.assertEqual(ns['product_stars'](key), round(stars * multiplier))
                    self.assertEqual(ns['product_rub'](key), round(rubles * multiplier))

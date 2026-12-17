"""Shared prices, entitlements and premium chat budgets."""
from decimal import Decimal
import os

# Read at import, before the bot loads .env. Set in the process environment.
VALUE_PRICING = os.getenv("RD_PRICE_CATALOG") == "value-v1"

# Values are (Telegram Stars, RUB) before discounts.
SUBSCRIPTION_PRICES = {
    'subscribe_standard': (159, 199),
    'subscribe_standard_week': (49, 59),
    'subscribe_pro': (359, 449),
    'subscribe_pro_week': (119, 139),
    'subscribe_super': (649, 799),
    'subscribe_super_week': (209, 249),
    'subscribe_elite': (1049, 1299),
    'subscribe_elite_week': (329, 399),
}
PRODUCT_BY_TIER = {
    'standard': 'subscribe_standard',
    'pro': 'subscribe_pro',
    'super_pro': 'subscribe_super',
    'elite': 'subscribe_elite',
}
MONTHLY_PHOTOS = {'standard': 10, 'pro': 24, 'super_pro': 48, 'elite': 80}
WEEKLY_PHOTOS = {'standard': 2, 'pro': 6, 'super_pro': 12, 'elite': 18}
# Frozen SKUs remain redeemable for invoices issued before the catalog change.
PREVIOUS_PHOTO_PACKS = {'photo_3': (3, 59), 'photo_8': (8, 149), 'photo_20': (20, 349)}
PHOTO_PACKS = {'photo_credits_8': (4, 49), 'photo_credits_20': (10, 119), 'photo_credits_48': (24, 279)}
PHOTO_PACK_RUB = {'photo_credits_8': 59, 'photo_credits_20': 149, 'photo_credits_48': 349}
ENERGIZER_PRICES = {
    'energizer_2': (25, 35),
    'energizer_6': (65, 89),
    'energizer_15': (149, 199),
    'energizer_35': (329, 429),
}
EXTRA_PRICES = {
    'avatar_generate': (19, 25),
    'wake_now': (19, 25),
    'defibrillator': (39, 49),
    'spin_paid_20': (15, 19),
    'spin_paid_webapp': (15, 19),
    'spin_luck': (25, 35),
    'bucks_5000': (10, 12),
    'bucks_15000': (18, 22),
    'bucks_50000': (35, 42),
}
AVATAR_STARS = 19
WELCOME_PRO_STARS = 349

VALUE_PACKS = {
    'photo_3': (3, 39), 'photo_8': (8, 89), 'photo_20': (20, 199),
    'photo_50': (50, 449), 'photo_100': (100, 849),
}
# Old payloads remain redeemable through VALUE_PACKS. The live catalogue has one price list.


def photo_catalogs():
    yield 'Сейчас', MONTHLY_PHOTOS, WEEKLY_PHOTOS, SUBSCRIPTION_PRICES


def photo_budget(stars, count):
    """Planning ceiling per portrait: 30% of Stars rewards, 15% retries."""
    return Decimal(stars) * Decimal('0.013') * Decimal('0.30') / (Decimal(count) * Decimal('1.15'))


PREMIUM_TURNS = {'super_pro': 10, 'elite': 10}
SUBSCRIPTION_DISCOUNT_LIMIT = .05


def reserve_premium_turn(user, tier, day):
    """Reserve before sending, since a request may be billed even after a timeout."""
    limit = PREMIUM_TURNS[tier]
    budget = user.get('premium_chat_budget') or {}
    used = budget.get('used', 0) if budget.get('day') == day else 0
    if used >= limit:
        return False
    # Share the counter across upgrades so switching plans can't reset usage.
    user['premium_chat_budget'] = {'day': day, 'used': used + 1}
    return True

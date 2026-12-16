"""Shared prices, entitlements and premium chat budgets."""
from decimal import Decimal
import os

# Read at import, before the bot loads .env. Set in the process environment.
VALUE_PRICING = os.getenv("RD_PRICE_CATALOG") == "value-v1"

# Values are (Telegram Stars, RUB) before discounts.
SUBSCRIPTION_PRICES = {
    'subscribe_standard': (99, 119),
    'subscribe_standard_week': (39, 49),
    'subscribe_pro': (199, 259),
    'subscribe_pro_week': (89, 109),
    'subscribe_super': (419, 549),
    'subscribe_super_week': (179, 229),
    'subscribe_elite': (829, 1099),
    'subscribe_elite_week': (349, 449),
}
PRODUCT_BY_TIER = {
    'standard': 'subscribe_standard',
    'pro': 'subscribe_pro',
    'super_pro': 'subscribe_super',
    'elite': 'subscribe_elite',
}
MONTHLY_PHOTOS = {'standard': 5, 'pro': 14, 'super_pro': 27, 'elite': 40}
WEEKLY_PHOTOS = {'standard': 1, 'pro': 3, 'super_pro': 7, 'elite': 10}
# Frozen SKUs remain redeemable for invoices issued before the catalog change.
PREVIOUS_PHOTO_PACKS = {'photo_3': (3, 59), 'photo_8': (8, 149), 'photo_20': (20, 349)}
PHOTO_PACKS = {'photo_credits_8': (4, 55), 'photo_credits_20': (10, 129), 'photo_credits_48': (24, 299)}
AVATAR_STARS = 19
WELCOME_PRO_STARS = 119

VALUE_PACKS = {
    'photo_3': (3, 39), 'photo_8': (8, 89), 'photo_20': (20, 199),
    'photo_50': (50, 449), 'photo_100': (100, 849),
}
VALUE_MONTHLY = {'standard': 8, 'pro': 20, 'super_pro': 45, 'elite': 90}
VALUE_WEEKLY = {'standard': 2, 'pro': 5, 'super_pro': 11, 'elite': 22}
VALUE_SUBSCRIPTIONS = {
    **SUBSCRIPTION_PRICES,
    'subscribe_standard_week': (35, 45),
    'subscribe_pro_week': (69, 89),
    'subscribe_super_week': (149, 189),
    'subscribe_elite_week': (289, 379),
}
if VALUE_PRICING:
    PHOTO_PACKS = VALUE_PACKS
    MONTHLY_PHOTOS = VALUE_MONTHLY
    WEEKLY_PHOTOS = VALUE_WEEKLY
    SUBSCRIPTION_PRICES = VALUE_SUBSCRIPTIONS
    AVATAR_STARS = 15


def photo_catalogs():
    yield 'Сейчас', MONTHLY_PHOTOS, WEEKLY_PHOTOS, SUBSCRIPTION_PRICES
    if not VALUE_PRICING:
        yield 'Проект', VALUE_MONTHLY, VALUE_WEEKLY, VALUE_SUBSCRIPTIONS


def photo_budget(stars, count):
    """Planning ceiling per portrait: 30% of Stars rewards, 15% retries."""
    return Decimal(stars) * Decimal('0.013') * Decimal('0.30') / (Decimal(count) * Decimal('1.15'))


PREMIUM_TURNS = {'super_pro': 8}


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

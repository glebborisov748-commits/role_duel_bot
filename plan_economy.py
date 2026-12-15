"""Shared prices, entitlements and premium chat budgets."""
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
PHOTO_PACKS = {'photo_3': (3, 59), 'photo_8': (8, 149), 'photo_20': (20, 349)}
AVATAR_STARS = 19
WELCOME_PRO_STARS = 119

PREMIUM_TURNS = {'super_pro': 12, 'elite': 5}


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

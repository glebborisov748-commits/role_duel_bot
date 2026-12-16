"""Cost scenarios for regular photo packs. Does not issue invoices."""
from decimal import Decimal as D

from generation_config import read_config
from photo_wallet import ECONOMY

ASSUMPTIONS = read_config('photo_margin.json')


def portrait_cost(quotes, routes, rate):
    """Return worst RUB per credit, including every available ordinary model."""
    expected = []
    missing = set()
    for style, models in routes.items():
        profile = ECONOMY['styles'][style]
        for model in models:
            quoted = quotes.get(model)
            if quoted is None:
                missing.add(model)
            rub = D(str(profile['estimated_provider_rub'])) if quoted is None else quoted * rate
            buffered = rub * (1 + D(ASSUMPTIONS['photo_retry_reserve'])) + D(ASSUMPTIONS['planning_rub_per_photo'])
            expected.append(buffered / profile['credits'])
    return max(expected), sorted(missing)


def contribution(credits, stars, rub, unit_cost, rate, *, card_fee=None, sbp_fee=None):
    gross_stars = D(stars) * D(ASSUMPTIONS['stars_reward_usd']) * rate
    gross_card = D(rub)
    shared = D(ASSUMPTIONS['refund_reserve']) + D(ASSUMPTIONS['tax_reserve'])
    fees = (
        D(ASSUMPTIONS['currency_conversion_reserve']),
        D(ASSUMPTIONS['card_fee']) if card_fee is None else D(card_fee),
        D(ASSUMPTIONS['sbp_fee']) if sbp_fee is None else D(sbp_fee),
        D(ASSUMPTIONS['crypto_fee']),
    )
    cost = credits * unit_cost
    return [(gross, gross * (1 - shared - fee) - cost)
            for gross, fee in zip((gross_stars, gross_card, gross_card, gross_card), fees)]


def text_estimates(rate):
    tokens = ASSUMPTIONS['text_tokens']
    return {model: rate * sum(D(prices[k]) * tokens[k] for k in ('input','output'))
            for model,prices in ASSUMPTIONS['text_usd_per_token'].items()}

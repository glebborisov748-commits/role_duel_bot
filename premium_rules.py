"""Term-preserving upgrades, independent from Telegram handlers."""
from datetime import datetime
import math
NEXT={'standard':('pro','upgrade_to_pro'),'pro':('super_pro','upgrade_to_super'),'super_pro':('elite','upgrade_to_elite')}
from plan_economy import MONTHLY_PHOTOS, WEEKLY_PHOTOS, PRODUCT_BY_TIER, SUBSCRIPTION_PRICES

STAR_PRICES = {days: {tier: SUBSCRIPTION_PRICES[product + suffix][0]
                     for tier, product in PRODUCT_BY_TIER.items()}
               for days, suffix in ((7, '_week'), (30, ''))}
PHOTO_LIMITS = {7: WEEKLY_PHOTOS, 30: MONTHLY_PHOTOS}

def upgrade(user,now=None):
 now=now or datetime.now();sub=user.get('subscription') or {};tier=sub.get('level')
 try:expires=datetime.fromisoformat(sub.get('expires_at',''))
 except (TypeError,ValueError):return None
 if not sub.get('active') or expires<=now or tier not in NEXT:return None
 target,payload=NEXT[tier];term=7 if sub.get('term_days')==7 else 30
 fraction=(expires-now).total_seconds()/86400/term
 suffix = '_week' if term == 7 else ''
 rub_delta = SUBSCRIPTION_PRICES[PRODUCT_BY_TIER[target]+suffix][1] - SUBSCRIPTION_PRICES[PRODUCT_BY_TIER[tier]+suffix][1]
 return dict(rub=max(1,math.ceil(rub_delta*fraction)), payload=payload,source=tier,target=target,expires_at=sub['expires_at'],term_days=term,
             stars=max(1,math.ceil((STAR_PRICES[term][target]-STAR_PRICES[term][tier])*fraction)),
             photos=max(0,math.ceil((PHOTO_LIMITS[term][target]-PHOTO_LIMITS[term][tier])*fraction)))

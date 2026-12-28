"""One shared winter calendar. Moscow dates are supplied by the caller."""
from datetime import date, timedelta

import story_catalog

START = date(2026, 12, 13)
PREVIEW = START - timedelta(days=1)
END = date(2027, 1, 21)
REWARDS = (
    (("bucks", 500),), (("bucks", 550),), (("photos", 1),),
    (("bucks", 650),), (("surprise", 1),), (("bucks", 750),),
    (("cinema", 1),), (("energizers", 3),), (("photos", 1),),
    (("bucks", 900),), (("energizers", 2), ("bucks", 500)),
    (("energizers", 4),), (("bucks", 1200),), (("photos", 2),),
    (("energizers", 3),), (("bucks", 300),), (("museum", 1),),
    (("surprise", 1),), (("bucks", 200),), (("elite", 1),),
)
# Existing saves keep their event key and the final box keeps its original claim ID.
KEY = '2026-12-11'
FINAL_DAY = len(REWARDS)


def claim_id(day):
    return 30 if day == FINAL_DAY else day


def rewards_for(day, catalog=None):
    return REWARDS[day - 1] + story_catalog.calendar_reward(day,catalog)

def snapshot(user, today):
    if not PREVIEW <= today < END:
        return None
    opened = max(0, min((today - START).days + 1, len(REWARDS)))
    history = user.get("winter_claims") or {}
    surprises = user.get("winter_random_rewards") or {}
    claimed = history.get(KEY, [])
    catalog = story_catalog.load()
    return {
        "start": START.isoformat(),
        "last_day": (END - timedelta(days=1)).isoformat(),
        "opened": opened,
        "delivery_day": (today - START).days + 1 if START <= today < START + timedelta(days=len(REWARDS)) else None,
        "rewards": [
            {
                "day": day,
                "final": day == FINAL_DAY,
                "status": "claimed" if claim_id(day) in claimed else "ready" if day <= opened else "waiting",
                "items": None if day == FINAL_DAY or day > opened else surprises.get(str(day), (("surprise", 1),) if reward[0][0] == "surprise" else rewards_for(day,catalog)),
            }
            for day, reward in enumerate(REWARDS, 1)
        ],
    }


def claimable(user, today, day):
    if type(day) is not int or not 1 <= day <= len(REWARDS):
        return False
    if not START + timedelta(days=day - 1) <= today < END:
        return False
    return claim_id(day) not in (user.get("winter_claims") or {}).get(KEY, [])


def record_claim(user, day):
    user.setdefault("winter_claims", {}).setdefault(KEY, []).append(claim_id(day))

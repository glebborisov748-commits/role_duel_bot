"""One shared winter calendar. Moscow dates are supplied by the caller."""
from datetime import date, timedelta

START = date(2026, 12, 11)
PREVIEW = START - timedelta(days=1)
END = date(2027, 1, 21)
REWARDS = (
    (("bucks", 500),), (("energizers", 2),), (("photos", 1),),
    (("bucks", 650),), (("surprise", 1),), (("bucks", 750),),
    (("cinema", 1),), (("energizers", 3),), (("photos", 1),),
    (("bucks", 900),), (("energizers", 2), ("bucks", 500)),
    (("energizers", 4),), (("bucks", 1200),), (("photos", 2),),
    (("energizers", 3),), (("bucks", 750),), (("museum", 1),),
    (("surprise", 1),), (("photos", 1),), (("bucks", 1000),),
    (("pro", 2),), (("photos", 2),), (("bucks", 800),),
    (("circus", 1),), (("bucks", 1000), ("energizers", 2)),
    (("photos", 2),), (("bucks", 1500),), (("energizers", 4),),
    (("photos", 3),), (("elite", 3),),
)
KEY = START.isoformat()


def snapshot(user, today):
    if not PREVIEW <= today < END:
        return None
    opened = max(0, min((today - START).days + 1, len(REWARDS)))
    history = user.get("winter_claims") or {}
    surprises = user.get("winter_random_rewards") or {}
    claimed = history.get(KEY, [])
    return {
        "start": KEY,
        "last_day": (END - timedelta(days=1)).isoformat(),
        "opened": opened,
        "delivery_day": (today - START).days + 1 if START <= today < START + timedelta(days=len(REWARDS)) else None,
        "rewards": [
            {
                "day": day,
                "status": "claimed" if day in claimed else "ready" if day <= opened else "waiting",
                "items": None if day == 30 or day > opened else surprises.get(str(day), (("surprise", 1),) if reward[0][0] == "surprise" else reward),
            }
            for day, reward in enumerate(REWARDS, 1)
        ],
    }


def claimable(user, today, day):
    if type(day) is not int or not 1 <= day <= len(REWARDS):
        return False
    if not START + timedelta(days=day - 1) <= today < END:
        return False
    return day not in (user.get("winter_claims") or {}).get(KEY, [])


def record_claim(user, day):
    user.setdefault("winter_claims", {}).setdefault(KEY, []).append(day)

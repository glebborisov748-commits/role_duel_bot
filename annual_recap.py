from datetime import date


def record_message(user, day):
    daily = user.setdefault("annual_chat_days", {})
    key = day.isoformat()
    daily[key] = daily.get(key, 0) + 1


def record_detail(user, day, kind, key):
    if kind not in ("places", "gifts"):
        return
    by_year = user.setdefault("annual_chat_details", {})
    year = by_year.setdefault(str(day.year), {})
    counts = year.setdefault(kind, {})
    counts[key] = counts.get(key, 0) + 1


def snapshot(user, today, labels=None):
    current = [0] * 12
    previous = [0] * 12
    summaries = {
        today.year: {"year": today.year, "months": current, "days": 0, "first_day": None},
        today.year - 1: {"year": today.year - 1, "months": previous, "days": 0, "first_day": None},
    }
    for key, count in user.get("annual_chat_days", {}).items():
        day = date.fromisoformat(key)
        summary = summaries.get(day.year)
        if summary and day <= today:
            summary["months"][day.month - 1] += count
            summary["days"] += 1
            if not summary["first_day"] or key < summary["first_day"]:
                summary["first_day"] = key
    for summary in summaries.values():
        summary["messages"] = sum(summary["months"])
    details = user.get("annual_chat_details", {})
    labels = labels or {}
    for year, summary in summaries.items():
        recorded = details.get(str(year), {})
        for kind in ("places", "gifts"):
            counters = recorded.get(kind, {})
            ranking = sorted(counters.items(), key=lambda entry: (-entry[1], entry[0]))
            summary[kind + "_total"] = sum(counters.values())
            summary[kind] = [
                {"label": labels.get(kind, {}).get(key, key), "count": count}
                for key, count in ranking[:5]
            ]
    return [summary for year, summary in summaries.items()
            if year == today.year or summary["messages"] or summary["places_total"] or summary["gifts_total"]]

"""Saved presentation modes and shared daily game selection.

Hiding a pool blocks new entries. Existing sessions may still finish.
"""
import hashlib
from datetime import timedelta
import random

MODES = ('daily', 'all', 'hidden')
GAMES = ('chess', 'connect4', 'dice', 'rps', 'cities', 'fleet')


def mode(settings, pool):
    value = settings.get(pool + '_pool', 'daily')
    if pool == 'games':
        return 'hidden' if value == 'hidden' else 'all'
    return value if value in MODES else 'daily'


def daily_games(day):
    games = list(GAMES)
    seed = hashlib.sha256(('role-duel-games:' + str(day.toordinal() // 2)).encode()).digest()
    random.Random(seed).shuffle(games)
    # Three each day, every game appears in a consecutive two-day block.
    return games[:3] if day.toordinal() % 2 == 0 else games[2:]


def games_state(settings, day, reset_at):
    selected = mode(settings, 'games')
    return dict(mode=selected, active=[] if selected == 'hidden' else list(GAMES) if selected == 'all' else daily_games(day),
                all=list(GAMES), next_active=daily_games(day + timedelta(days=1)), reset_at=reset_at)


def game_open(settings, day, game):
    selected = mode(settings, 'games')
    return selected != 'hidden' and game in (GAMES if selected == 'all' else daily_games(day))

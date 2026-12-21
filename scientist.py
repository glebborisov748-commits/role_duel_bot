"""Server-authoritative four-layer sorting puzzles.

Campaign layouts were validated by solving them with the legal move rules.
"""
from copy import deepcopy
from pathlib import Path

CAPACITY = 4
SEDIMENT = 8
LEVELS = (
    # Sorting basics
    ((), (1, 1, 2), (2, 2, 0, 0), (0,), (2, 0, 1, 1)),
    ((1, 1, 1, 0), (), (2, 0, 2, 2), (), (0, 0, 2, 1)),
    ((1, 1, 2, 1), (0, 0, 2, 1), (), (), (0, 0, 2, 2)),
    ((2, 0, 0), (), (1, 2, 1, 2), (1, 0, 2, 1), (0,)),
    # Four colors
    ((0, 3, 2, 2), (3, 3, 0, 1), (), (), (3, 0, 1, 1), (2, 2, 1, 0)),
    ((), (3, 1, 0, 2), (2,), (2, 1, 3, 3), (1, 1, 0, 0), (2, 0, 3)),
    ((), (), (0, 2, 2, 2), (0, 3, 1, 1), (0, 0, 1, 3), (1, 3, 2, 3)),
    ((2, 1, 0, 3), (1, 1, 0, 3), (), (2,), (3, 0, 2, 2), (1, 3, 0)),
    # Hidden bottom colors
    ((2, 2, 3), (3, 1, 1, 2), (0,), (), (1, 1, 3, 2), (SEDIMENT, 3, 0, 0)),
    ((SEDIMENT, 3, 0, 2), (2, 2, 1), (0, 3, 0, 2), (), (1, 1, 1, 3), (3,)),
    ((0, 2, 4, 4), (2, 3, 0, 1), (), (0, 4, 2), (2,), (3, 3, 3, 4), (1, 0, 1, 1)),
    ((1, 1, 3, 3), (0, 4, 0, 2), (3, 4, 2, 4), (SEDIMENT, 1, 1, 0), (2, 2, 3, 4), (), ()),
    # Delayed flasks
    ((2, 0, 0, 2), (1, 2, 1, 1), (0, 0, 3, 1), (), (3, 2, 3, 3), ()),
    ((1, 2, 1, 2), (), (), (0, 3, 3, 4), (3, 0, 3, 4), (2, 0, 0, 1), (4, 4, 2, 1)),
    ((2, 0, 2, 3), (), (4, 0, 3, 3), (0, 0, 2, 4), (1,), (2, 1, 1), (3, 4, 1, 4)),
    ((), (4, 0, 4, 1), (), (SEDIMENT, 2, 1, 1), (2, 0, 3, 3), (0, 4, 1, 2), (3, 3, 4, 2)),
    # Mixed mechanics
    ((3, 0, 1, 4), (2, 3, 1), (2, 2, 4, 0), (4,), (2, 3, 4, 0), (), (SEDIMENT, 1, 3, 1)),
    ((1, 1, 5, 3), (0, 4, 4, 3), (0, 3, 2, 1), (2, 0, 3, 1), (4, 2, 0, 2), (), (5, 5, 5, 4), ()),
    ((0, 1, 3, 3), (1, 2, 4, 5), (5, 5, 3, 1), (SEDIMENT, 2, 0, 5), (2, 4, 4, 4), (0, 1, 2, 3), (), ()),
    ((0, 5, 5, 1), (), (SEDIMENT, 1, 2, 4), (3, 3, 0, 1), (SEDIMENT, 2, 5, 0), (5, 2, 2, 4), (3, 4, 3, 4), ()),
    # Advanced layouts
    ((5, 2, 3, 5), (0,), (), (1, 0, 1), (4, 2, 2, 3), (3, 4, 4, 1), (SEDIMENT, 5, 2, 3), (SEDIMENT, 5, 0, 4)),
    ((1, 5, 2, 3), (2, 5, 3, 3), (5, 1, 4, 4), (), (SEDIMENT, 0, 4, 4), (), (2, 3, 1, 2), (0, 6, 6, 5), (6, 0, 6, 1)),
    ((5, 1, 2, 1), (3, 3, 5, 4), (SEDIMENT, 0, 0, 6), (), (4, 6, 0, 6), (), (SEDIMENT, 3, 2, 5), (2, 6, 4, 4), (1, 5, 3, 2)),
    ((SEDIMENT, 4, 2, 2), (SEDIMENT, 1, 6, 3), (3, 2, 4, 0), (3, 3, 6, 0), (5, 6, 5, 1), (), (6, 0, 1, 4), (), (2, 5, 5, 4)),
)
FLASK_LOCKS = {
    12: {5: 2},
    13: {2: 2},
    14: {1: 3},
    15: {2: 2},
    16: {5: 3},
    17: {7: 3},
    18: {7: 3},
    19: {7: 3},
    20: {2: 4},
    21: {5: 3},
    22: {5: 4},
    23: {7: 5},
}


class PuzzleError(ValueError):
    pass


def is_sorted_flask(tube):
    liquid = tube[1:] if tube and tube[0] == SEDIMENT else tube
    return not liquid or (len(tube) == CAPACITY and len(set(liquid)) == 1)


def sorted_board(board):
    return all(is_sorted_flask(tube) for tube in board)


def remaining_lock_moves(run):
    return {index: moves - run['moves']
            for index, moves in FLASK_LOCKS.get(run['level'], {}).items()
            if moves > run['moves']}


def quantity(board, source, target):
    if source == target or not board[source] or len(board[target]) == CAPACITY:
        return 0
    color = board[source][-1]
    if color == SEDIMENT or (board[target] and board[target][-1] not in (color, SEDIMENT)):
        return 0
    count = 0
    for top in reversed(board[source]):
        if top != color:
            break
        count += 1
    return min(count, CAPACITY - len(board[target]))


def start(level, revision=0):
    return {'level': level, 'board': [list(tube) for tube in LEVELS[level]],
            'moves': 0, 'revision': revision, 'done': False, 'undo': [], 'last': None}


def hidden_colors(level):
    # Every concealed layer completes one of the three-unit colors.
    board = LEVELS[level]
    missing = [c for c in range(SEDIMENT) if sum(t.count(c) for t in board) == CAPACITY - 1]
    return dict(zip((i for i,t in enumerate(board) if t and t[0] == SEDIMENT), missing))


def snapshot(user):
    run = user.get('scientist_run') or start(0)
    result = {**{key: deepcopy(run[key]) for key in ('level', 'board', 'moves', 'revision', 'done', 'last')},
            'awarded': run.get('awarded',0),
            'can_undo': bool(run['undo']) and not run['done'],
            'sediment': SEDIMENT, 'hidden_colors': hidden_colors(run['level']), 'locks': remaining_lock_moves(run),
            'unlocked': min(len(LEVELS), len(user.get('scientist_completed', [])) + 1),
            'total': len(LEVELS), 'completed': len(user.get('scientist_completed', []))}

    reveal_exposed(result['board'], result['hidden_colors'])
    return result


def reveal_exposed(board, colors):
    for index, color in colors.items():
        if board[index] == [SEDIMENT]:
            board[index][0] = color


def action(user, body):
    run = user.get('scientist_run') or start(0)
    command = body.get('action')
    if type(body.get('revision')) is not int or body['revision'] != run['revision']:
        raise PuzzleError('stale')
    if command == 'restart' or command == 'level':
        level = run['level'] if command == 'restart' else body.get('level')
        if type(level) is not int or not (0 <= level < snapshot(user)['unlocked']):
            raise PuzzleError('locked')
        user['scientist_run'] = start(level, run['revision'] + 1)
        return 0
    if run['done']:
        raise PuzzleError('finished')
    reveal_exposed(run['board'], hidden_colors(run['level']))
    if command == 'undo' and run['undo']:
        source, target, count, *revealed = run['undo'].pop()
        if revealed and revealed[0]:
            run['board'][source][0] = SEDIMENT
        run['board'][source].extend(run['board'][target][-count:])
        del run['board'][target][-count:]
        run['moves'] -= 1
        run['last'] = None
    elif command == 'pour':
        source, target = body.get('source'), body.get('target')
        board = run['board']
        if any(type(i) is not int or not (0 <= i < len(board)) for i in (source,target)):
            raise PuzzleError('invalid')
        locked = remaining_lock_moves(run)
        if source in locked or target in locked:
            raise PuzzleError('blocked')
        count = quantity(board,source,target)
        if not count:
            raise PuzzleError('blocked')
        board[target].extend(board[source][-count:])
        del board[source][-count:]
        revealed = board[source] == [SEDIMENT]
        if revealed:
            board[source][0] = hidden_colors(run['level'])[source]
        run['undo'] = (run['undo'] + [[source,target,count,revealed]])[-40:]
        run['moves'] += 1
        run['last'] = [source,target]
        run['done'] = sorted_board(board)
    else:
        raise PuzzleError('invalid')
    run['revision'] += 1
    user['scientist_run'] = run
    won = user.setdefault('scientist_completed', [])
    if run['done'] and run['level'] not in won:
        won.append(run['level'])
        return min(120, 45 + 15 * run['level'])
    return 0


def page():
    return Path(__file__).with_name('scientist.html').read_text(encoding='utf-8')

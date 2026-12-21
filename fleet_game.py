"""Small, saved 7×7 fleet game against a local opponent."""
import random

SIZE = 7
LENGTHS = (3, 3, 2, 2)
CELLS = SIZE * SIZE


def new_board(rng):
    ships = []
    occupied = set()
    for length in LENGTHS:
        choices = []
        for row in range(SIZE):
            for col in range(SIZE):
                for dr, dc in ((0, 1), (1, 0)):
                    if max(row + dr * (length - 1), col + dc * (length - 1)) >= SIZE:
                        continue
                    cells = [(row + i * dr) * SIZE + col + i * dc for i in range(length)]
                    if not occupied.intersection(cells):
                        choices.append(cells)
        ship = rng.choice(choices)
        ships.append(ship)
        occupied.update(ship)
    return ships


def validate_placement(ships):
    if not isinstance(ships, list) or len(ships) != len(LENGTHS):
        return False
    used = set()
    for ship, length in zip(ships, LENGTHS):
        if not isinstance(ship, list) or len(ship) != length:
            return False
        if any(type(cell) is not int or not 0 <= cell < CELLS or cell in used for cell in ship):
            return False
        step = ship[1] - ship[0]
        if step not in (1, SIZE) or (step == 1 and ship[0] % SIZE + length > SIZE):
            return False
        if ship != [ship[0] + i * step for i in range(length)]:
            return False
        used.update(ship)
    return True


def valid_game(game):
    return isinstance(game, dict) and {"own", "enemy", "phase", "revision", "fired", "received"} <= game.keys()


def view(game):
    if not valid_game(game):
        return None
    own, enemy = game["own"], game["enemy"]
    fired, received = set(game["fired"]), set(game["received"])
    enemy_cells = {cell for ship in enemy for cell in ship}
    return {
        "size": SIZE, "phase": game["phase"], "revision": game["revision"],
        "own": own, "fired": [[cell, cell in enemy_cells] for cell in game["fired"]],
        "received": game["received"], "sunk": [ship for ship in enemy if fired.issuperset(ship)],
        "own_lost": sum(received.issuperset(ship) for ship in own),
        "result": game.get("result"),
        "last_round": game.get("last_round"),
    }


def action(user, body, rng=None):
    rng = rng or random.SystemRandom()
    game = user.get("fleet_match")
    if not valid_game(game):
        game = None
    kind = body.get("action")
    if kind == "new":
        if game and game["phase"] != "done":
            return
        revision = (game or {}).get("revision", -1) + 1
        user["fleet_match"] = {
            "phase": "setup", "revision": revision, "own": new_board(rng), "enemy": new_board(rng),
            "fired": [], "received": [],
        }
        return
    if not game or type(body.get("revision")) is not int or body["revision"] != game["revision"]:
        raise ValueError("Партия изменилась. Выбери ход ещё раз.")
    if game["phase"] == "setup" and kind in ("shuffle", "start"):
        if kind == "shuffle":
            game["own"] = new_board(rng)
        else:
            if "ships" in body:
                if not validate_placement(body["ships"]):
                    raise ValueError("Расставь все корабли без пересечений в пределах поля.")
                game["own"] = body["ships"]
            game["phase"] = "playing"
    elif game["phase"] == "playing" and kind == "fire":
        cell = body.get("cell")
        if type(cell) is not int or not 0 <= cell < CELLS or cell in game["fired"]:
            raise ValueError("Выбери ещё не проверенную клетку.")
        game["fired"].append(cell)
        hit_ship = next((ship for ship in game["enemy"] if cell in ship), None)
        last_round = {
            "player": "sunk" if hit_ship and set(hit_ship).issubset(game["fired"]) else "hit" if hit_ship else "miss",
            "opponent": None,
            "opponent_cell": None,
        }
        game["last_round"] = last_round
        if all(set(ship).issubset(game["fired"]) for ship in game["enemy"]):
            game.update(phase="done", result="win")
        while not hit_ship and game["phase"] == "playing":
            hits = set(game["received"])
            afloat = [ship for ship in game["own"] if not hits.issuperset(ship)]
            neighbors = set()
            for ship in afloat:
                for hit in hits.intersection(ship):
                    row, col = divmod(hit, SIZE)
                    neighbors.update(r * SIZE + c for r, c in ((row-1,col),(row+1,col),(row,col-1),(row,col+1))
                                     if 0 <= r < SIZE and 0 <= c < SIZE)
            target = rng.choice(sorted(neighbors - hits) or sorted(set(range(CELLS)) - hits))
            game["received"].append(target)
            target_ship = next((ship for ship in game["own"] if target in ship), None)
            last_round["opponent"] = "sunk" if target_ship and set(target_ship).issubset(game["received"]) else "hit" if target_ship else "miss"
            last_round["opponent_cell"] = target
            last_round.setdefault("opponent_shots", []).append(target)
            if all(set(ship).issubset(game["received"]) for ship in game["own"]):
                game.update(phase="done", result="lose")
            if not target_ship:
                break
    elif game["phase"] == "playing" and kind == "leave":
        game.update(phase="done", result="leave")
    else:
        raise ValueError("Это действие сейчас недоступно.")
    game["revision"] += 1

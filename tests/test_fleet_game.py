import json
import random
import unittest

import fleet_game


class FleetGameTests(unittest.TestCase):
    def setUp(self):
        self.user = {}
        self.rng = random.Random(7)
        fleet_game.action(self.user, {"action": "new"}, self.rng)
        self.game = self.user["fleet_match"]

    def move(self, kind, **values):
        fleet_game.action(self.user, {"action": kind, "revision": self.game["revision"], **values}, self.rng)

    def test_manual_placement(self):
        ships = [[0, 1, 2], [14, 21, 28], [33, 34], [41, 48]]
        for bad in ([6, 7, 8], [0, 1, 3], [0, 7, 14], [True, 2, 3], [47, 48, 49]):
            with self.assertRaises(ValueError):
                self.move("start", ships=[bad, *ships[1:]])
            self.assertEqual(self.game["phase"], "setup")
        self.move("start", ships=ships)
        self.assertEqual(self.game["own"], ships)

    def test_setup_hides_enemy_and_cannot_restart_a_running_match(self):
        ships = fleet_game.view(self.game)["own"]
        self.assertEqual(sorted(map(len, ships)), [2, 2, 3, 3])
        self.assertEqual(len({n for ship in ships for n in ship}), 10)
        self.assertNotIn("enemy", fleet_game.view(self.game))
        self.move("start")
        fleet_game.action(self.user, {"action": "new"}, self.rng)
        self.assertIs(self.user["fleet_match"], self.game)

    def test_same_shot_and_stale_request_do_not_advance_the_opponent(self):
        self.move("start")
        enemy = set(sum(self.game["enemy"], []))
        miss = next(cell for cell in range(fleet_game.CELLS) if cell not in enemy)
        self.move("fire", cell=miss)
        shots = self.game["received"][:]
        self.assertTrue(shots)
        with self.assertRaises(ValueError):
            self.move("fire", cell=miss)
        with self.assertRaises(ValueError):
            fleet_game.action(self.user, {"action": "fire", "revision": 0, "cell": 1})
        self.assertEqual(self.game["received"], shots)
        self.assertEqual(fleet_game.view(json.loads(json.dumps(self.game)))["fired"], fleet_game.view(self.game)["fired"])

    def test_hit_and_sink_keep_the_players_turn(self):
        self.move("start")
        for cell in self.game["enemy"][0]:
            self.move("fire", cell=cell)
            self.assertEqual(self.game["received"], [])
        self.assertEqual(self.game["last_round"]["player"], "sunk")

    def test_all_opponent_ships_down_ends_the_game_before_the_opponent_moves(self):
        self.move("start")
        targets = sum(self.game["enemy"], [])
        self.game["fired"] = targets[:-1]
        self.move("fire", cell=targets[-1])
        self.assertEqual(self.game["result"], "win")
        self.assertEqual(len(fleet_game.view(self.game)["sunk"]), 4)
        self.assertEqual(self.game["received"], [])

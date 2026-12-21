from collections import Counter
import unittest

import scientist as lab


class LabRevealTests(unittest.TestCase):
    def test_hidden_colors_complete_each_set(self):
        for level, board in enumerate(lab.LEVELS):
            colors = lab.hidden_colors(level)
            counts = Counter(colors[i] if c == lab.SEDIMENT else c
                             for i, tube in enumerate(board) for c in tube)
            self.assertEqual(set(counts.values()), {lab.CAPACITY}, level)

    def test_last_cover_reveals_color_and_undo_hides_it(self):
        run = lab.start(8)
        user = {'scientist_run': run}
        run['board'][5] = [lab.SEDIMENT, 3]
        lab.action(user, dict(action='pour', revision=0, source=5, target=3))
        self.assertEqual(run['board'][5], [0])
        self.assertEqual(lab.quantity(run['board'], 5, 2), 1)
        lab.action(user, dict(action='undo', revision=1))
        self.assertEqual(run['board'][5], [lab.SEDIMENT, 3])
        self.assertEqual(run['board'][3], [])

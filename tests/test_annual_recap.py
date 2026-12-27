from datetime import date
import unittest

import annual_recap


class AnnualDetailTests(unittest.TestCase):
    def test_ranks_recorded_places_and_gifts_per_year(self):
        user = {'gift_log': {'flowers': {'count': 99}}}
        current = date(2026, 12, 27)
        annual_recap.record_detail(user, current, 'places', 'park')
        annual_recap.record_detail(user, current, 'places', 'cafe')
        annual_recap.record_detail(user, current, 'places', 'cafe')
        annual_recap.record_detail(user, date(2025, 12, 25), 'gifts', 'sweets')

        summary, previous = annual_recap.snapshot(user, current, {
            'places': {'park': 'Парк', 'cafe': 'Кафе'},
            'gifts': {'sweets': 'Шоколадки'},
        })
        self.assertEqual(summary['places'], [
            {'label': 'Кафе', 'count': 2}, {'label': 'Парк', 'count': 1},
        ])
        self.assertEqual(summary['places_total'], 3)
        self.assertEqual(summary['gifts_total'], 0)
        self.assertEqual(previous['gifts'], [{'label': 'Шоколадки', 'count': 1}])

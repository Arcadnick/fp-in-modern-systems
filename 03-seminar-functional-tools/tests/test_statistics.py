import unittest
from types import SimpleNamespace

from filmoteka.constructors import make_test_catalog
from filmoteka.queries import average_rating_by_genre, most_viewed, total_views


class StatisticsTests(unittest.TestCase):
    def test_empty_queries(self):
        self.assertEqual(average_rating_by_genre([]), {})
        self.assertEqual(total_views([]), 0)
        self.assertIsNone(most_viewed([]))

    def test_zero_views(self):
        stats = make_test_catalog().statistics()
        self.assertIsNone(stats.most_viewed)
        self.assertEqual(stats.total_views, 0)

    def test_first_wins_tie(self):
        films = [SimpleNamespace(views=n) for n in (0, 3, 1, 3)]
        self.assertIs(most_viewed(films), films[1])
        self.assertEqual(total_views(films), 7)

    def test_multiple_genres_and_order(self):
        result = make_test_catalog().statistics().by_genre
        self.assertEqual(list(result), sorted(result))
        self.assertEqual(len(result), 8)
        self.assertEqual(result["Adventure"], 9)
        self.assertEqual(result["Comedy"], 6)
        self.assertEqual(result["Science fiction"], 8)

    def test_watch_preserves_old_catalog(self):
        old = make_test_catalog()
        new, watched = old.watch(old.find_viewer("Мария"), old.film_at(1))
        self.assertIs(new.statistics().most_viewed, watched)
        self.assertEqual(new.statistics().total_views, 1)
        self.assertEqual(old.statistics().total_views, 0)

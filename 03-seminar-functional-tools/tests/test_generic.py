import unittest

from filmoteka.generic import max_by


class MaxByTests(unittest.TestCase):
    def test_empty(self):
        self.assertIsNone(max_by([], len))

    def test_first_longest_word(self):
        self.assertEqual(max_by(iter(["я", "мир", "дом"]), len), "мир")

    def test_key_once_per_item(self):
        visited = []

        def magnitude(number):
            visited.append(number)
            return abs(number)

        self.assertEqual(max_by(iter([1, -8, 2]), magnitude), -8)
        self.assertEqual(visited, [1, -8, 2])

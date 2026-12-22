import itertools
import random
import unittest

from exact import enumerate_optimum, score, solve


class TestOracle(unittest.TestCase):
    def compare(self, sizes, W, L):
        value, groups = solve(sizes, W, L)
        self.assertEqual(score(sizes, groups, W, L), value)
        self.assertEqual(enumerate_optimum(sizes, W, L), value, (sizes, W, L))

    def test_edges(self):
        for sizes, W, L, want in [
            ([], 0, 0, 0),
            ([0] * 8, 0, 0, 8),
            ([60, 60, 40, 40], 100, 3, 13),
            ([13, 12, 0, 1], 13, 0, 5),
            ([11, 11], 11, 10**30, 2 * 10**30 + 3),
        ]:
            self.compare(sizes, W, L)
            self.assertEqual(solve(sizes, W, L)[0], want)

    def test_grid(self):
        for n in range(6):
            for sizes in itertools.product((0, 1, 2, 3), repeat=n):
                for L in (0, 5):
                    self.compare(sizes, 3, L)

    def test_random(self):
        rng = random.Random(991)
        for _ in range(200):
            W = rng.randrange(1, 150)
            self.compare([rng.randrange(W + 1) for _ in range(8)], W, rng.randrange(30))

    def test_reject(self):
        for solver in (solve, enumerate_optimum):
            for args in [([2], 1, 0), ([-1], 1, 1), ([0], -1, 0), ([], 1, -1),
                         ([True], 1, 0), ([1.0], 1, 0)]:
                with self.assertRaises(ValueError):
                    solver(*args)
        for groups in [[], [[]], [[1]], [[0, 0]], [[0.0]], [[False]]]:
            with self.assertRaises(ValueError):
                score([0], groups)
        with self.assertRaises(ValueError):
            score([99, 2], [[0, 1]])


class TestCertificate(unittest.TestCase):
    def test_certificate(self):
        from certify import certify

        for sizes in itertools.product((0, 2, 3), repeat=5):
            value, groups = solve(sizes, W=4, L=0)
            self.assertEqual(certify(sizes, groups, W=4, L=0), value)
            singletons = [[i] for i in range(5)]
            if value < 15:
                with self.assertRaisesRegex(ValueError, "cheaper plan"):
                    certify(sizes, singletons, W=4, L=0)
        self.assertEqual(certify([0, 0], [[0, 1]], W=0), 5)


if __name__ == "__main__":
    unittest.main()

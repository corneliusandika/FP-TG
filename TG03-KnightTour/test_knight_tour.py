import time
import unittest

from knight_tour import find_tour, is_knight_move, validate_tour


class KnightTourTest(unittest.TestCase):
    def assert_tour(self, result, closed):
        self.assertTrue(result.success, msg=result.message)
        valid, message = validate_tour(result.path, result.size, closed)
        self.assertTrue(valid, msg=message)
        self.assertEqual(len(result.path), result.size * result.size)
        self.assertEqual(len(set(result.path)), result.size * result.size)

    def test_open_tour_8x8_corner(self):
        result = find_tour(8, (0, 0), closed=False, time_limit=6.0)
        self.assert_tour(result, closed=False)

    def test_open_tour_8x8_center(self):
        result = find_tour(8, (3, 3), closed=False, time_limit=6.0)
        self.assert_tour(result, closed=False)

    def test_open_tour_5x5(self):
        result = find_tour(5, (0, 0), closed=False, time_limit=6.0)
        self.assert_tour(result, closed=False)

    def test_closed_tour_6x6(self):
        result = find_tour(6, (0, 0), closed=True, time_limit=10.0)
        self.assert_tour(result, closed=True)

    def test_closed_tour_8x8(self):
        result = find_tour(8, (0, 0), closed=True, time_limit=20.0)
        self.assert_tour(result, closed=True)

    def test_odd_closed_is_rejected(self):
        result = find_tour(7, (0, 0), closed=True, time_limit=2.0)
        self.assertFalse(result.success)
        self.assertIn("ganjil", result.message)

    def test_every_start_square(self):
        for closed, sizes in ((False, range(5, 11)), (True, (6, 8, 10))):
            for size in sizes:
                for row in range(size):
                    for col in range(size):
                        with self.subTest(size=size, start=(row, col), closed=closed):
                            result = find_tour(size, (row, col), closed=closed)
                            if size % 2 and (row + col) % 2:
                                self.assertFalse(result.success)
                                self.assertIn("sewarna", result.message)
                                self.assertEqual(result.nodes, 0)
                            else:
                                self.assert_tour(result, closed)
                                self.assertEqual(result.path[0], (row, col))

    def test_4x4_has_no_tour(self):
        result = find_tour(4, (0, 0), closed=False, time_limit=1.0)
        self.assertFalse(result.success)

    def test_knight_move(self):
        self.assertTrue(is_knight_move((0, 0), (2, 1)))
        self.assertTrue(is_knight_move((3, 4), (1, 5)))
        self.assertFalse(is_knight_move((0, 0), (2, 2)))
        self.assertFalse(is_knight_move((0, 0), (0, 1)))

    def test_validate_rejects_bad_path(self):
        valid, _ = validate_tour([(0, 0), (1, 1)], 8, False)
        self.assertFalse(valid)


if __name__ == "__main__":
    started = time.monotonic()
    unittest.main(verbosity=2)
    print(f"Total waktu test: {time.monotonic() - started:.2f} detik")

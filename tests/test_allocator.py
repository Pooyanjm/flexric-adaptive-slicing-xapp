"""Tests that run on a fresh clone without archived emulator logs."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from reference_allocator import solve


class AllocatorTests(unittest.TestCase):
    def test_paper_cases(self):
        self.assertEqual(solve((6, 2, 2)), (6, 2, 2))
        self.assertEqual(solve((8, 2, 2)), (8, 2, 2))
        self.assertEqual(solve((60, 25, 15)), (8, 3, 2))

    def test_moving_demand(self):
        self.assertEqual(solve((2, 8, 2)), (2, 8, 2))
        self.assertEqual(solve((2, 2, 8)), (2, 2, 8))

    def test_zero_demand(self):
        self.assertEqual(solve((0, 0, 0)), (0, 0, 0))

    def test_14_capacity(self):
        self.assertEqual(solve((60, 25, 15), 14), (8, 4, 2))

    def test_reject_negative(self):
        with self.assertRaises(ValueError):
            solve((1, -1, 0))


if __name__ == "__main__":
    unittest.main()

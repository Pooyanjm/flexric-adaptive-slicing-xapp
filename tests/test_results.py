"""Full evidence tests require the archived raw log package."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from extract_results import extract
from reference_allocator import solve

@unittest.skipUnless((ROOT / "experiments/logs/agent_exp022_fixed.log").exists(),
                     "Full emulator logs are not yet published in this repository")
class ArchiveTests(unittest.TestCase):
    def test_six_runs(self):
        rows = list(extract())
        self.assertEqual(len(rows), 6)
        self.assertEqual([r["served"] for r in rows], [8, 10, 8, 12, 13, 13])
        self.assertEqual([r["apply_delay_us"] for r in rows], ["", "6060", "", "5808", "", "7256"])
        for r in rows:
            self.assertEqual(r["processed_reports"], "20")
            if r["policy"] == "dynamic":
                self.assertEqual(solve((r["d0"], r["d2"], r["d5"])), (r["a0"], r["a2"], r["a5"]))
                self.assertEqual(r["successful_controls"], "1")
            else:
                self.assertEqual(r["successful_controls"], "0")

if __name__ == "__main__":
    unittest.main()

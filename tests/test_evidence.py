"""Cross-check preserved emulator logs, paper tables and reference allocators."""
import csv
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from extract_results import extract
from reference_allocator import solve


def table(name):
    with (ROOT / "results" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def vector(row, tag):
    return tuple(int(row[f"{tag}_slice_{i}"]) for i in (0, 2, 5))


class Evidence(unittest.TestCase):
    def test_archive(self):
        manifest = (ROOT / "docs/SHA256SUMS").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(manifest), 16)
        for entry in manifest:
            digest, filename = entry.split()
            self.assertEqual(hashlib.sha256((ROOT / filename).read_bytes()).hexdigest(), digest)

    def test_main_table(self):
        rows = list(extract())
        self.assertEqual(table("summary.csv"), [{k: str(v) for k, v in r.items()} for r in rows])
        self.assertEqual([r["unmet"] for r in rows], [2, 0, 4, 0, 87, 87])
        self.assertEqual([round(r["min_satisfaction_pct"], 2) for r in rows],
                         [66.67, 100, 50, 100, 6.67, 12])
        for r, movement in zip(rows[1::2], [7, 9, 8]):
            self.assertEqual(float(r["lambda_cost"]), 0)
            self.assertAlmostEqual(float(r["switch_cost"]), movement/26, places=6)

    def test_recovery(self):
        rows = table("recovery.csv")
        self.assertEqual([int(r["report"]) for r in rows], list(range(43, 49)))
        self.assertEqual([int(r["served"]) for r in rows], [12, 12, 6, 6, 12, 12])
        for r in rows:
            log = (ROOT / "experiments/logs" / r["source"]).read_text(encoding="utf-8")
            demand = ",".join(map(str, vector(r, "demand")))
            self.assertIn(f"[Load Scenario] report={r['report']} scenario=100 UE=[{demand}]", log)
            self.assertIn(f"[EXP-006 Eval] report={r['report']} scenario=100 "
                          f"served={r['served']} unmet={r['unmet']}", log)

    def test_four_events(self):
        rows = table("adaptation_results.csv")
        self.assertEqual(len(rows), 4)
        for r in rows:
            log = (ROOT / "experiments/logs" / r["source"]).read_text(encoding="utf-8")
            d, a = vector(r, "demand"), vector(r, "allocation")
            self.assertEqual(solve(d), a)
            event = re.search(r"Apply\] scenario=100 start_report=" + r["start_report"] +
                              r" applied_us=\d+ delay_us=(\d+) matched=1", log)
            self.assertIsNotNone(event)
            self.assertEqual(int(event[1]), Decimal(r["apply_ms"])*1000)
            block = log[event.end():].split("[EXP-006 Eval]", 1)[0]
            for sid, load, share in zip((0, 2, 5), d, a):
                self.assertIn(f"slice={sid} load={load} capacity={share}", block)
            self.assertIn(f"Eval] report={r['eval_report']} scenario=100 "
                          f"served={r['served']} unmet={r['unmet']}", log)

    def test_boundary(self):
        self.assertEqual(solve((0, 0, 0)), (0, 0, 0))
        self.assertEqual(solve((0, 4, 10), 0), (0, 0, 0))
        self.assertEqual(solve((60, 25, 15), 14), (8, 4, 2))
        with self.assertRaises(ValueError):
            solve((1, -1, 0))

    @unittest.skipUnless(shutil.which("cc"), "Optional C11 compiler unavailable")
    def test_c_matches_python(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = str(Path(tmp) / "allocator")
            subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                            str(ROOT / "src/allocator.c"), "-o", binary], check=True)
            for d in [(6,2,2), (8,2,2), (60,25,15), (2,8,2), (2,2,8),
                      (16,12,15), (0,0,0), (0,0,99), (12,12,12)]:
                result = subprocess.check_output([binary, *map(str, d)], text=True)
                self.assertEqual(tuple(map(int, result.split())), solve(d))

    def test_dashboard_snapshot(self):
        html = (ROOT / "dashboard/index.html").read_text(encoding="utf-8")
        for n, fixed, dynamic in [(10, 8, 10), (12, 8, 12), (100, 13, 13)]:
            pattern = r"(?<!\d)" + str(n) + r":\{d:\[[^]]+\],f:\[[^]]+\],a:\[[^]]+\],sf:" + str(fixed) + r",sa:" + str(dynamic)
            self.assertRegex(html, pattern)

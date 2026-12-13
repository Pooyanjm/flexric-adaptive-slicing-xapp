# FlexRIC Adaptive Slicing xApp

**UE-aware dynamic resource allocation with exact integer lexicographic max-min fairness**

Pooyan Jahanmanesh — Iran University of Science and Technology (IUST)

This research artifact accompanies the Persian conference-format project report on the design, implementation and evaluation of an adaptive slicing xApp using FlexRIC. It contains the archived experimental C implementation, final logs, reconstructed demand inputs, a reproducible results extractor, and an independent Python reference solver.

## Architecture

```mermaid
flowchart TD
  A[UE-aware xApp] <-->|E42: reports and control| B[FlexRIC Near-RT RIC]
  B <-->|E2: Slice SM 145| C[gNB emulator / E2 agent]
  D[Synthetic demand file] --> C
```

The controller computes a feasible integer allocation for slice IDs 0, 2 and 5, maximizing the sorted satisfaction ratios lexicographically. A new allocation is admitted when the fairness improvement is positive and exceeds the weighted switching cost. Capacity is fixed at 13 abstract units. This is a software-in-the-loop emulator experiment, not a radio testbed or evidence of actual PRB/throughput improvements.

## Recorded results

| Total demand | Fixed served | Dynamic served | Fixed min. satisfaction | Dynamic min. satisfaction | Dynamic apply delay (ms) |
|---:|---:|---:|---:|---:|---:|
| 10 | 8 | 10 | 66.67% | 100% | 6.060 |
| 12 | 8 | 12 | 50% | 100% | 5.808 |
| 100 | 13 | 13 | 6.67% | 12% | 7.256 |

Each policy/load combination has one archived run. The delay is measured inside the emulator from demand-change detection to control application, not UE packet latency. The cost weight is zero for all six final runs. The dashboard is illustrative and does not provide live FlexRIC measurements.

## Reproduce the reported numerical results

Python 3.9+; no third-party packages are needed for offline analysis.

```bash
python3 scripts/extract_results.py
python3 -m unittest discover -s tests -v
python3 scripts/reference_allocator.py 60 25 15
```

The first command rebuilds `results/summary.csv` from the final logs. The test verifies all six recorded runs, service totals, control counts, application delays and agreement of the dynamic allocations with the independent exact solver. No new FlexRIC runs are performed by these commands.

## Repository structure

| Path | Contents |
|---|---|
| `flexric-overlay/` | Six archived C files, in upstream-relative paths |
| `experiments/logs/` | Twelve final agent/xApp logs and one RIC log |
| `experiments/demand/` | Three reconstructed constant-load input files |
| `results/summary.csv` | Extracted and calculated results with log provenance |
| `scripts/` | Offline extractor and independent reference allocator |
| `tests/` | Regression check against archived results |
| `dashboard/` | Original illustrative Streamlit demo |
| `docs/` | Integration guidance, provenance, publication checklist |
| `CITATION.cff` | Software citation metadata |

## Integrate with FlexRIC

This is an overlay, **not a standalone FlexRIC distribution**. The previously recorded baseline is `46af1074` (short commit ID; verify against the original VM). See [integration notes](docs/REPRODUCE.md). The original archive does not include CMake edits, the complete repository, or dependency snapshots; a fresh C build has not been validated in this package. The offline result reproduction is tested.

## Dashboard (optional)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r dashboard/requirements.txt
python3 -m streamlit run dashboard/app.py
```

## Citation and release

Use `CITATION.cff` or GitHub's **Cite this repository** feature. The intended first release tag is `v1.0.0`; create it only after publishing and verifying the repository. No DOI has been assigned. See [publication checklist](docs/PUBLISH.md) before making this repository public.

## Licensing and attribution

The archived C files retain their original `LicenseRef-CSSL-1.0` identifiers. FlexRIC is an upstream dependency developed by its contributors; this repository is not an official FlexRIC distribution. See [licensing notes](docs/LICENSE_NOTES.md). Obtain the applicable upstream LICENSE and NOTICE from the exact checkout before public redistribution. No blanket MIT license is asserted for the combined artifact.

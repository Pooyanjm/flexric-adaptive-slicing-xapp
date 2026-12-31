# FlexRIC Adaptive Slicing xApp

**Pooyan Jahanmanesh** · Iran University of Science and Technology (IUST)

**Research artifact for UE-aware dynamic resource allocation and exact integer lexicographic max-min fairness.**

![Experimental architecture](docs/architecture.svg)

## The problem

A simulated network had capacity for **13 requests** but served only **8 of 10** because resources were assigned to the wrong slices. An adaptive xApp can redistribute the available capacity without increasing the total budget.

This project studies three slice IDs (**0, 2, 5**) and a fixed budget of **13 abstract capacity units**. It compares a fixed allocation with an adaptive allocation computed from per-slice synthetic user counts.

## Recorded experiment results

| Total demand | Fixed served | Adaptive served | Worst-slice satisfaction: fixed | Adaptive | Apply delay |
|---:|---:|---:|---:|---:|---:|
| 10 | 8 | **10** | 66.67% | **100%** | 6.060 ms |
| 12 | 8 | **12** | 50% | **100%** | 5.808 ms |
| 100 | 13 | **13** | 6.67% | **12%** | 7.256 ms |

The fixed shares are **(4, 4, 5)**, in slice order **(0, 2, 5)**. The adaptive allocations are **(6, 2, 2)**, **(8, 2, 2)** and **(8, 3, 2)** for demand vectors **(6, 2, 2)**, **(8, 2, 2)** and **(60, 25, 15)**, respectively.

These are **software-in-the-loop emulator** results, not physical-radio throughput or packet-latency measurements. Each policy/load combination has one archived run; the switching-cost weight was zero.

## Standalone reference allocator

The [C11 implementation](src/allocator.c) independently computes an exact integer lexicographic max-min allocation. It does **not** depend on FlexRIC libraries.

```bash
cc -std=c11 -O2 -Wall -Wextra src/allocator.c -o allocator
./allocator 60 25 15
```

Expected output:

```text
8 3 2
```

The source compares fractions using integer cross-multiplication to avoid floating-point ordering errors.

## Research files currently published

- [Recorded results table](results/summary.csv)
- [All 16 archived emulator logs](experiments/logs/)
- [SHA-256 evidence manifest](docs/SHA256SUMS)
- [Architecture diagram](docs/architecture.svg)
- [Full evidence verification tests](tests/test_evidence.py)
- [Standalone C reference allocator](src/allocator.c)
- [Independent Python reference solver](scripts/reference_allocator.py)
- [Archived-log extractor](scripts/extract_results.py) (requires raw logs)
- [Demand input vectors](experiments/demand/)
- [Interactive six-run dashboard](dashboard/index.html)
- [Adaptation and recovery evidence tables](results/)
- [Standalone verification tests](tests/test_allocator.py)
- [Reproduction guide](docs/REPRODUCE.md)
- [Software citation metadata](CITATION.cff)
- [MIT license](LICENSE) for original standalone software and documentation
- [Upstream license and redistribution notes](docs/LICENSE_NOTES.md)

**Reproducibility status:** All 16 archived emulator logs, the evidence manifest, independent C and Python reference allocators, CSV summaries, dashboard and regression tests are published. Run `python -m unittest discover -s tests -v` from a fresh clone to verify the logs and results. The original FlexRIC integration is excluded pending verification of its upstream licensing terms. Do not treat the standalone reference programs as a complete FlexRIC xApp.

## Research limitations

The capacity units are abstract; the demand comes from synthetic users. There is no claim of real PRB, radio-throughput, or user-packet latency improvement. Control application delay is measured in the emulator between detection of a demand change and application of the control command.

## Citation and attribution

Please use [CITATION.cff](CITATION.cff) to cite this independent academic project. [FlexRIC](https://gitlab.eurecom.fr/mosaic5g/flexric) is an upstream research platform and is not redistributed here. See [license scope](docs/LICENSE_NOTES.md).

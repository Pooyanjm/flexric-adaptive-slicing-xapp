# Reproducing the study

## Offline verification

Use Python 3.9 or later from the project root. On Windows, use the Python launcher
if the command python is unavailable. No package installation is required.

    python scripts/extract_results.py
    python -m unittest discover -s tests -v
    python scripts/reference_allocator.py 60 25 15

The first command writes six rows to results/summary.csv. The second checks the
recorded outcomes and the EXP020 traces. It also builds and checks the standalone
C allocator when a C11 compiler named cc is on PATH. The final command prints
(8, 3, 2) in slice order 0, 2, 5.

### Interpreting the numbers

Each synthetic user needs one unit. With demand d and shares a, each slice
serves min(d, a). The fixed policy keeps (4, 4, 5). For demand (6, 2, 2),
it serves 4 + 2 + 2 = 8. Five reserved units sit idle. The adaptive policy
serves all ten with (6, 2, 2) and leaves three units unassigned.

The Python solver checks feasible allocations, sorts each candidate's three
share-to-demand ratios from smallest to largest and prefers the first larger
ratio. Zero demand has ratio one. A tie favors greater total allocation.
The C solver only checks allocations that use min(13, total demand) units.
Any remaining unit could improve an under-served slice without lowering another
slice's ratio, so this restriction preserves the optimum.

The recorded controller compared the proposed and current sorted share-to-demand
ratios. It used the first positive difference in an improving proposal as gain.
It sent a command when gain exceeded the cost weight times the sum of absolute
share changes divided by 26. The six runs used zero weight. The reference
solvers compute proposals only.

With demand (60, 25, 15), 12% coverage requires rounding each demand times
0.12 upward, giving (8, 3, 2). Raising the common minimum above 12% requires
at least (8, 4, 2), which exceeds the available 13 units.

## Recorded FlexRIC configuration

The experimental notes identify Ubuntu 22.04, GCC 12, FlexRIC v3.0.0-7-g46af1074,
E2AP v2, KPM v2.03 and the PLAIN Slice service model (function ID 145).
The original emulator, near-real-time RIC and xApp communicated over loopback.
The xApp requested a 5 ms reporting period. The application processed the latest
available report with a 10 ms loop pause and stopped after 20 decisions.

An integration rerun requires the original modified agent, xApp and four RIC
buffer-related files, the exact upstream checkout and its CMake target changes.
These are outside the offline package. The recorded environment variables are
listed here to document the experiment.

| Component | Setting | Value |
|---|---|---|
| Agent | UE_AWARE_MODE | FILE |
| Agent | UE_AWARE_LOAD_FILE | Path to one file under experiments/demand |
| xApp | EXP006_POLICY | FIXED or DYNAMIC |
| xApp | EXP008_ITERATIONS | 20 |
| xApp | EXP019_LAMBDA | 0 |

Start the RIC before the agent and xApp. Reset the agent to (4, 4, 5) for each run.
The archived checkout and its exact target definitions have not been rebuilt here.

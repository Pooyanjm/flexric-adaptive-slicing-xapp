# Experiment records

The archived **six main runs** comprise six agent logs and six xApp logs.
A RIC log for EXP024 supplies context. Three additional EXP020 agent logs
document how the controller responded to different demand distributions.
All 16 log files are preserved in the downloadable research archive.
SHA256SUMS lists the log digests.
The three constant input files are reconstructed from the recorded demand vectors.

| Report | Evidence | Interpretation |
|---|---|---|
| Table 3, figures 4–6 | [summary.csv](../results/summary.csv) | EXP023, EXP022 and EXP024, one run per policy and load |
| Tables 4–5 | Same CSV, xApp and agent logs | Cost, gain and time fields. Divide microseconds by 1,000 for milliseconds. |
| Figure 7 | [recovery.csv](../results/recovery.csv) | Reports 43–48 from agent_exp020_debug2.log |
| Figure 8 | [adaptation_results.csv](../results/adaptation_results.csv) | Two events from debug2 followed by one each from debug3 and debug4 |

The extractor reads the last service record in each primary agent log and the
applied allocation from its paired xApp log. The two EXP020 CSV files come
from the report data and are checked independently against the corresponding
events. Empty delay fields indicate that there was no control event.
Free capacity excludes reserved but unused units. Effective utilization is
total served divided by 13. Each slice's reported satisfaction is capped at
100%. The integer switching counter in the xApp is distinct from normalized
switching cost. Consecutive reports are observations within one run.

**Publication note:** The full log archive must be uploaded before the offline
extractor and log-dependent tests can run directly from a Git clone.

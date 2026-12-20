# ThermalEvidence | Choosing a lower-effort recording layout

Open **comparison.html**. Keep TS1 and TS4 selected. Switch among spare inputs, a new recorder and different move costs. Then widen the temperature tolerance. The result changes from a one-move recommendation to no feasible layout. These are simulated dependencies. Do not use this demonstration to authorise plant changes.

## Submission copy

**Can the same five instruments provide a more reliable diagnosis if we change how their readings are collected?**

A maintenance engineer may have five measurements but fewer independent records. If two readings share a recorder, a single reporting problem can affect both. ThermalEvidence tests whether each candidate arrangement still separates full and reduced cooling in our reference data. Where an arrangement fails, the planner finds the least effort option among the allowed assignments or reports that none qualifies.

**Result to show** — At ±0.10 °C and ±0.10 L/min, six of ten hypothetical layouts with exactly one shared pair lost diagnostic separation. In every one of those six, a single reassignment restored separation across all four reference folds when a compatible spare input was assumed. At ±0.15 °C, no grouping of these five measurements passed. The study uses measured hydraulic cooler cycles and hypothetical recording paths. It does not establish field savings, plant safety or attack detection.

## Computation

The earlier audit compared 16 subsets of instruments. This study compares the 52 ways of grouping five instruments. The new audit always uses all five channels. It varies which channels share a source. The original ten arrangements are the four-source partitions. Seven of the 52 partitions separated the reference conditions in all four folds at the tighter bounds.

For each nominal/reduced reference pair, compare the channels outside the union of each pair of possible failed groups. The group removed for the nominal explanation may differ from the group removed for the reduced explanation. Empty removals and equal group removals are included. If the surviving temperatures span at most four times the temperature bound in their differences and the surviving flow is compatible with both references, ambiguity is possible. One unreliable group is assumed. The test is conditional on the finite reference set and model. See [the underlying method](../REPORT.md).

The planner uses a small exact branch-and-bound search. Each changed channel costs an assumed effort amount and each newly used recorder costs four additional units. Ties prefer fewer moves and then fewer new recorders. A separate brute-force loop checked all 30 displayed minimum costs. The search is exponential and this is a five-channel feasibility study. No hitting-set scalability claim is made.

- **Spare inputs** — Four existing recorders with at most two final channels each. One unit per move. No new hardware in the model.
- **New recorder only** — Keep an already passing arrangement. Otherwise a shared input can be assigned to a new independent recorder. One unit per move plus four units per new recorder. These ten starts need at most one new recorder under the tighter bounds.
- **Different move costs** — Moves for TS1 to TS4 and FS2 cost 2, 4, 3, 1 and 5 units respectively. Existing units have room for two channels. Additional units are permitted.

Real labour, signal compatibility, shared upstream power and data paths, change approval and downtime are unmeasured. Different recorder labels do not prove real independence. Adding new sensors is outside the solver. The offline runtime replay uses the original separate-channel model. It does not switch the runtime model to match a newly chosen layout.

## Time checks

The [UCI hydraulic test rig](https://doi.org/10.24432/C5CW21) runs the three cooling conditions in contiguous blocks. The last 20% of the dataset contains 402 stable cycles, all full cooling. The strict rule correctly classifies those 402, but this cannot establish generalisation to later faults. A 70% cutoff leaves no stable full-cooling examples for training.

As a secondary test, use the first half of stable cycles within each of the three cooler settings as references, and score the later half within each setting. This is a blocked within-condition split, not a strictly forward test across the entire rig. Both strict and closest-trimmed rules classify all 725 measured cycles correctly. With one artificial signed offset of 0.6–2.0 native units per channel, one channel at a time, the strict rule returned 3,608 correct, zero wrong and 17 deferrals. Closest trimmed matched all 3,625. These modified copies do not count as independent field observations. The offsets differ from the previous noise experiment.

## What to validate next

Use a second testbed and independently verified acquisition diagrams. The [HAI data project](https://github.com/icsdataset/hai) describes a lab boiler process and hardware-in-the-loop components. Its event detection labels answer a different question from the cooler classes. Define a separate evaluation for that testbed. Do not report it as completed. The prototype does not collect live protocol traffic or infer intent.

## Run

Use the parent project's Python and NumPy environment. From this directory, run `python plan.py`, `python test_plans.py` and `python viewer.py`. The required derived dataset files and certificate.py are in the parent directory. See [all layout results](all_layouts.csv), [candidate plans](plans.csv) and [time split results](time_checks.csv).

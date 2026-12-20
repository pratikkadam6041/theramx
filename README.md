# ThermalEvidence
## OT Sensor Resilience Audit and Commissioning Planner

An independent Army Institute of Technology, Pune, student project for the Thermax InnoMax OT Security theme.

**Can the same five sensors give engineers a more reliable diagnosis if they change how the readings are collected?**

In our hydraulic cooler study, six of ten hypothetical arrangements with one shared recorder could confuse full and reduced cooling. With compatible spare inputs, the planner found a single reassignment for each of those six. At a wider error tolerance, none of the 52 possible groupings separated the reference conditions. Both outcomes matter when deciding whether a layout change is worth testing.

## See the two demos

**[Download the complete demonstration and code](https://github.com/pratikkadam6041/theramx/raw/refs/heads/main/ThermalEvidence_Planning.zip)** and extract the ZIP first. Both HTML pages open offline in a browser. GitHub's file preview shows the source. No Python installation is needed to use the demos.

1. Open `ThermalEvidence/Planning/comparison.html`. Select TS1 and TS4 with spare inputs. Change the temperature tolerance from ±0.10 °C to ±0.15 °C to see the limit of the proposed fix.
2. Open `ThermalEvidence/replay.html`. Compare A, B and C in pair 1. Each displays 5.954 °C. Then compare D and E at 7.945 °C. Reveal the recorded equipment condition after each comparison.

![A hypothetical recording arrangement before and after one reassignment](Figures/04_One_Move_Repair.png)

## Why the TS1 and TS4 pairing can fail

Two stable examples in the [cycle data](ThermalEvidence/cycles.csv) show a concrete ambiguity in the library that excludes 90 bar. All figures in this table are in °C and rounded to six decimals.

| Cycle | Cooler setting | TS2 | TS3 | TS2 minus TS3 |
|---|---:|---:|---:|---:|
| 1769 | 100% | 41.784933 | 39.045550 | 2.739383 |
| 1228 | 20% | 49.124800 | 46.385417 | 2.739383 |

Suppose one explanation discounts the shared TS1 and TS4 recorder. The other discounts the flow recorder. Both explanations must fit TS2 and TS3. The difference between those temperatures agrees exactly to the precision shown. A common shift of about 7.339867 °C aligns them. The remaining readings can each come from the explanation that retains them. One vector can therefore fit opposite cooling states under this model.

The cycles differ in pump and accumulator settings. The audit uses neither as a trusted input. A verified operating mode or a tighter limit on the common shift could change the result. This example is a mathematical ambiguity, not a recorded incident.


## Inspect the evidence

| Question | Method | Results |
|---|---|---|
| Which readings can share a source? | [Commissioning audit](ThermalEvidence/AUDIT.md) | [Ten pairings across four folds](ThermalEvidence/audit_groups.csv) |
| What is the lowest-effort option? | [Planning method](ThermalEvidence/Planning/README.md) | [All 52 groupings](ThermalEvidence/Planning/all_layouts.csv) and [30 plans](ThermalEvidence/Planning/plans.csv) |
| How does a physical loss differ from a measurement error? | [Technical report](ThermalEvidence/REPORT.md) | [Cooling classification](ThermalEvidence/five_channel_summary.csv) and [sensor identification](ThermalEvidence/localization_comparison.csv) |
| Does time order matter? | [Validation design](ThermalEvidence/Planning/README.md#time-checks) | [Time checks](ThermalEvidence/Planning/time_checks.csv) |
| How do I reproduce the experiment? | [Source code](ThermalEvidence/) | [Planner tests](ThermalEvidence/Planning/test_plans.py) and [model checks](ThermalEvidence/verify.py) |

![One-pair commissioning results](Figures/03_Shared_Recorder_Audit.png)

## What the evidence supports

The rig contributed 2,205 measured cycles. Tests with single-channel offsets reused 1,449 stable cycles five ways. The strict review named the wrong channel twice and withheld 411 identifications. A closest-match rule made 68 wrong calls and withheld none. The simpler rule identified more channels correctly. [View all figures](Figures/).

The tolerance assumptions are ±0.10 °C and ±0.10 L/min unless noted. All recorder layouts, permission records and injected errors are hypothetical. Effort units are illustrative. The planner uses hypothetical groups while the replay assumes separate sources. These are offline experiments on one rig. No live plant connections, verified cyber incidents, plant authorisation or certification are involved.

## Reproduce the results

Use Python 3.12 with NumPy 2.4.3. The derived inputs are included. From the repository root run the following commands.

```sh
cd ThermalEvidence
python evaluate.py
python certificate.py
python audit_review.py
python verify.py
python demo.py
cd Planning
python plan.py
python test_plans.py
python viewer.py
```

The [original audit ZIP](ThermalEvidence_Audit.zip) remains available for comparison. Use the complete download above for the planner.

## Data attribution

Cycle means adapted from Helwig, Pignanelli and Schütze, [Condition Monitoring of Hydraulic Systems](https://doi.org/10.24432/C5CW21), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The project computes cycle means and introduces synthetic errors in replay copies. The experiment is independent of Thermax and uses no proprietary plant measurements.

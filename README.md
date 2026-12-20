# ThermalEvidence
**Sensor resilience audit for industrial cooling systems**

Modbus Rider · Army Institute of Technology, Pune · Thermax InnoMax 2.0 · OT Security

Five instruments feed four recorders. One recorder may still be sending plausible but incorrect values. **Can an engineer tell full cooling from reduced cooling without knowing which recorder to ignore?**

On one hydraulic rig, **0 of 10** simulated layouts allowed both explanations when the unreliable recorder was identified independently. With its identity unknown, **6 of 10** allowed both. Each of those six had a one-input change that restored separation in the model. [Check all four folds](ThermalEvidence/Review/Review_Results.txt).

**[Download the offline kit](https://github.com/pratikkadam6041/theramx/raw/refs/heads/main/ThermalEvidence_Planning.zip)** · [Check the slides against the evidence](ThermalEvidence/Review/README.md) · [Reproduce the study](ThermalEvidence/Review/README.md#reproduce)

## Try the decision

TS1 and TS4 share recorder R1. Where would you place TS4 if the three available inputs each took the same effort to use?

| Destination | Already records | At ±0.10 °C | At ±0.11 °C |
|---|---|---|---|
| R2 | TS2, temperature | Pass | **Pass** |
| R3 | TS3, temperature | Pass | Ambiguous |
| R4 | FS2, flow | Ambiguous | Ambiguous |

**Only R2 passes at ±0.11 °C.** At ±0.10 °C, two moves tie. The planner minimises effort. This separate comparison shows how much individual temperature error each arrangement can tolerate. [See all 36 candidate moves](ThermalEvidence/Review/Move_Comparison.csv).

A pass means no full and reduced reference conditions could produce the same record under the assumptions. The default test allows one unknown unreliable recorder, an unrestricted common temperature shift, ±0.10 °C individual temperature error and ±0.10 L/min flow error. Spare inputs are assumed compatible.

## Run the demonstration in a minute

Extract the [ZIP](https://github.com/pratikkadam6041/theramx/raw/refs/heads/main/ThermalEvidence_Planning.zip) and open **ThermalEvidence/START_HERE.html** in a browser. It works offline without Python. GitHub’s HTML preview displays source code.

1. Change **Faulty recorder** to **Identified independently**. The ambiguous count falls from six to zero.
2. Reset. Set **Individual temperature error** to **±0.11 °C**. Compare R2 and R3.
3. Reset. Set **Common shift** to **±3 °C**. All ten layouts now pass, even with the source unknown. A realistic site bound could remove the need for any change.

[![Preview of the offline recorder comparison](Figures/08_Recorder_Explorer.png)](https://github.com/pratikkadam6041/theramx/raw/refs/heads/main/ThermalEvidence_Planning.zip)

Two other pages are included. Open `ThermalEvidence/Planning/comparison.html` for capacity and effort policies, or `ThermalEvidence/replay.html` for the separate five-case display demonstration. The replay assumes independent channels and does not apply the planner’s layout.

## Why the TS1 and TS4 pairing can fail

These two [measured cycles](ThermalEvidence/Review/Matched_Cycles.csv) have the same valve setting, pump code and accumulator pressure. Their absolute temperatures differ by about 8.60 °C at TS2 and TS3.

| Cycle | Cooler setting | TS2 − TS3 | TS1 − TS3 |
|---|---:|---:|---:|
| 1795 | 100% full | 2.734717 °C | −2.857367 °C |
| 1063 | 20% reduced | 2.734717 °C | −2.219400 °C |

Imagine a record with the temperatures of cycle 1063 and flow of cycle 1795. One explanation discounts the shared recorder. The other discounts flow. Both must accept TS2 and TS3. An unrestricted common shift lets both fit.

When TS4 joins TS2 instead, the corresponding comparison retains TS1 and TS3. Their differences disagree by 0.638 °C, beyond the 0.40 °C overlap limit. The audit tests all opposing reference pairs and permitted source exclusions. [Follow the calculation](ThermalEvidence/Review/README.md#why-one-move-can-change-the-answer).

## What to verify

| Question | Evidence |
|---|---|
| Does identifying the failed source change the result? | [Known and unknown by fold](ThermalEvidence/audit_groups.csv) · [Shift sensitivity](ThermalEvidence/Review/Shift_Sensitivity.csv) |
| How many layouts work? | [All 52 groupings](ThermalEvidence/Planning/all_layouts.csv) · [16 instrument subsets](ThermalEvidence/reference_margins.csv) |
| How were the minimum costs checked? | [30 plans](ThermalEvidence/Planning/plans.csv) · [Exhaustive test](ThermalEvidence/Planning/test_plans.py) |
| Did the strict rule outperform the simpler rule? | [Equal review workload](ThermalEvidence/Review/Equal_Workload.csv) · [Cooling classification](ThermalEvidence/five_channel_summary.csv) |
| Where is the implementation? | [Source audit](ThermalEvidence/audit_review.py) · [Planner](ThermalEvidence/Planning/plan.py) · [Additional checks](ThermalEvidence/Review/review.py) |

## What remains unproven

We used 1,449 stable cycles from 2,205 measured cycles. Cooling settings occurred in separate time blocks. Layouts, errors and work records were simulated. The strict replay made two wrong channel calls. A simpler retrospective comparison made zero at the same 411 deferrals. The contribution is the commissioning decision. No attack detection, field savings or installation safety has been established.

Next, test a second rig with independently verified recording paths, site-specific error bounds and unseen runs covering both cooling states. [Study limits](ThermalEvidence/REPORT.md) · [Time checks](ThermalEvidence/Planning/README.md#time-checks) · [Original audit archive](ThermalEvidence_Audit.zip).

Cycle means adapted from Helwig, Pignanelli and Schütze, [Condition Monitoring of Hydraulic Systems](https://doi.org/10.24432/C5CW21), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The project introduces synthetic changes in replay copies and uses no proprietary Thermax plant data.

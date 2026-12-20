# Can five records separate a real cooling loss from a bad reading?

**Measured hydraulic cooler data with synthetic record errors · Offline feasibility study**

Open **replay.html**. Choose pair 1 and switch between A, B and C. The display reads 5.954 °C in every case. A uses measured reduced cooling from cycle 611. B uses full cooling from cycle 2075 with an artificial offset on TS4. C reuses 2075 with an altered display alone. D shows how a normal-looking display can coexist with genuinely reduced cooling. The original rig records have no cybersecurity labels.

## What changed

The previous binary alarm simulation could defer without resolving ambiguity. This experiment uses real process measurements from a separate rig. It tests whether the available sensors could distinguish competing explanations even if one measurement is unreliable. It separates three engineering questions.

1. Does the local physical pattern support full or reduced cooling?
2. Must a particular local measurement be excluded for the data to fit?
3. Does the displayed difference agree with the local record? If a documented change accounts for the gap, does it match recorded permission?

The first two questions are evaluated on real measurements and modified copies. The third uses illustrative work records. A discrepancy indicates a need for review. Authorisation, cause, intent and physical safety cannot be inferred from temperatures.

## Data, attribution and limits

Derived cycle means from Helwig, Pignanelli and Schütze, [Condition Monitoring of Hydraulic Systems](https://doi.org/10.24432/C5CW21), ZeMA / UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The included cycles.csv and flow.csv reproduce the mean of 60 temperature readings per channel and 600 flow readings per 60-second cycle. The numbered replay cases include artificial changes described below. No live acquisition, boiler or Thermax data, incident log or attack data were used. The physical label is the rig's cooler setting, with 3% and 20% combined as reduced and 100% as full. It does not independently identify fouling, equipment wear or tampering. The secondary witness FS2 is a distinct flow measurement. Independence of its failure path from the other channels is assumed for the model and unverified on any plant.

The 2,205 measured records include 1,449 stable and 756 potentially unsettled cycles. In four folds every reference template from the held-out accumulator setting (90, 100, 115 or 130 bar) is excluded. Stable templates from the other three settings are used. No cycle number, operating profile or cooler label enters a query. Labels define the reference library and the scoring. The three cooler settings occur in contiguous blocks on one rig, so operating order and temperature can be confounded. The channels and margins were selected after exploratory inspection. This is not a blinded external validation. The pairing reuses healthy cycles. Counts across tests are not independent samples.

## A finite separation check

For each reference vector, subtract its four temperatures from the test readings. A common shift is allowed across temperature channels. The retained residuals must fit inside a band of width 2ε. Flow must be within η of the reference unless it is the channel being omitted. Try omitting each one of the five channels in turn. Report the cooling class only if all feasible explanations agree. Name a suspect channel only if exactly one omission fits and the intact vector does not. No feasible explanation and multiple feasible classes both route to review.

We used illustrative ε = 0.10 °C and η = 0.10 L/min. These are research assumptions rather than sensor specifications. To check an entire reference library, consider any full/reduced pair and every set of m−2 shared channels in a panel of m. Two competing explanations could each omit a different source. For both to fit the same record, the shared temperature differences must have span ≤4ε, since each template allows its own common offset and ±ε noise. Shared flow, if present, must differ by ≤2η. If either check fails on every shared subset and every pair, the two bounded classes cannot overlap. This argument assumes a finite reference library, arbitrary per-case common shift and at most one bad channel. It does not imply every new observation belongs to that library.

**Result** — Of 16 possible panels of three to five channels, only the full five separated all opposite-class templates in each fold at these tolerances. The smallest temperature limit across folds was approximately 0.12713 °C, exclusive, at fixed η. At 0.15 °C the separation guarantee is lost. Different priors or a bounded common shift could make a smaller panel sufficient. Existing [secure state estimation work](https://cnls.lanl.gov/external/gsslides2019/Tabuada.pdf#page=34) already relates correcting one unknown error to losing two measurements. This project applies related reasoning to shifted thermal templates and produces an auditable channel selection result. No first-in-the-world claim is supported.

## Comparisons

| Replay | Strict review correct / wrong / defer | Closest trimmed match correct / wrong | Flow alone correct / wrong |
|---|---:|---:|---:|
| Measured stable | 1,449 / 0 / 0 | 1,449 / 0 | 1,449 / 0 |
| Measured potentially unsettled | 677 / 1 / 78 | 742 / 14 | 735 / 21 |
| One temperature offset | 1,403 / 0 / 46 | 1,449 / 0 | 1,449 / 0 |
| One of five channels shifted, plus noise and common temperature shift | 7,056 / 0 / 189 | 7,245 / 0 | 6,568 / 677 |
| Two temperature offsets | 70 / 21 / 1,358 | 1,121 / 328 | 1,449 / 0 |

The closest trimmed comparison uses the same five channels and normalized interval residuals after omitting one channel, always selecting the closest class. The strict version gives up coverage. Flow alone is perfect when its own measurements are intact in the stable data. The advantage of the full geometry is conditional evidence for which channel to check and a quantitative test of whether alternative explanations overlap. There is no general accuracy advantage.

The 7,245 tests reuse 1,449 stable records five ways. Each includes uniform noise within ±0.06 in the corresponding units, a common shift within ±10 °C, and an additional signed offset of magnitude 0.6 to 2.0 in one channel. The strict rule correctly named the affected channel 6,832 times, named a wrong one twice, and supplied no unique localisation in the other 411. Correct class and correct channel are distinct metrics. The tolerance sweep in the CSV refers to the flow-offset subset only. The separate two-offset test exceeds the model assumptions and changes two temperature channels while leaving flow intact.

## Matched cases and work records

For each stable reduced cycle, choose a stable full cycle at matching accumulator, valve and pump conditions. The display in the experiment is a constructed TS3 minus TS4 difference. Three views share the same scalar by construction. One uses real reduced temperatures, another uses full cooling with a modified TS4, and the third uses full cooling with a different display alone. A fourth view pairs reduced measurements with a full-looking display. Temperature-only review at ε = 0.10 deferred all 960 probe cases (sensitivity.csv). Five-channel review at ε = 0.10 resolved them and pointed to TS4. This comparison uses the same temperature tolerance. The original four-channel default of 0.15 also deferred all 960. These overlays have known origins because the experiment created them.

The record check compares aggregate local and displayed differences, the separately supplied event, asset, field, timing, magnitude and completeness of the permit list. The 4,800 constructed work-record fixtures are deterministic software checks spanning five categories. They are not 4,800 security incidents. Missing evidence, a shared origin, or an incomplete register cannot establish an unauthorised change. An out-of-scope record still does not prove malicious activity. No claim is made about tampering with physical control settings.

## Reproduction

Python 3.12 and NumPy 2.4.3 were used. The two derived input CSVs are included. If regenerating them from scratch, download the [UCI zip](https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip) as hydraulic.zip into this folder and run prepare.py first.

```text
python evaluate.py
python certificate.py
python verify.py
python demo.py
```

Use five_channel_summary.csv for all methods and reference_margins.csv for the panel search. The reference panel codes 1–4 represent TS1–TS4 and 5 represents FS2. The older temperature-only comparison is in comparison.csv. The scripts are offline. They do not connect to devices, change settings, or authorise maintenance.

For a credible next test, set sensor tolerances from calibration records before looking at the test set. Hold out an entire independent test rig or site and include actual approved work, clock offsets, sensor replacements, and shared data paths. Compare with flow alone and the forced nearest rule. Report wrong referrals and deferrals separately. The hydraulic result cannot be transferred directly to a boiler.

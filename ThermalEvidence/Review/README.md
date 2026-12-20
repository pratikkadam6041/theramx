# How to check the presentation

All results below use one public [UCI hydraulic rig](https://doi.org/10.24432/C5CW21). Four temperature channels (TS1–TS4) and flow (FS2) come from 60-second cycle averages. Of 2,205 cycles, 1,449 were stable. The study labels 100% cooling as full and 3% or 20% as reduced. Recorder assignments are hypothetical. A source may report arbitrary values on its own channels. The model tests whether the remaining evidence distinguishes the two classes. It cannot establish that a particular device is compromised.

## Evidence by slide

| Slide | Claim and denominator | Inspect |
|---|---|---|
| 1 | 16 subsets of three to five instruments, each checked in four reference libraries | [Panel limits](../reference_margins.csv) |
| 2 | Two measured cycles, matched on valve, pump and accumulator settings | [Matched cycles with flow and differences](Matched_Cycles.csv) |
| 3 | Ten shared pairs. Zero ambiguous if the unreliable source is identified, six if it is unknown, with the original free common shift | [Original audit extended with known-source results](../audit_groups.csv) and [independent interval check](Source_Knowledge.csv) |
| 3 | Each explanation can shift all temperatures together by at most B | [Shift sweep](Shift_Sensitivity.csv) |
| 4 | TS4 can join TS2 in the model. Compare all ten starting pairs and three capacity or effort policies | [All 30 plans](../Planning/plans.csv) and [enumeration test](../Planning/test_plans.py) |
| 5 | Three equal-effort destinations for TS4. Filter the first column to TS1+TS4 and the second to TS4 | [All 36 moves](Move_Comparison.csv) |
| 6 | The current demo runs offline. Bench testing is proposed. No field installation cost has been measured | [Software and test instructions](#reproduce) |
| 7 | Across all 52 ways to group the inputs, 7, 5 and 0 pass at ±0.10, ±0.11 and ±0.15 °C, respectively | [Exclusive limits](../Planning/all_layouts.csv) and [review log](Review_Results.txt) |
| Speaker notes | Same review allowance in the separate channel-identification test | [Equal workload](Equal_Workload.csv) and [original row-level decisions](../localization_comparison.csv) |

## Why source identity matters

In each fold, omit one accumulator setting (90, 100, 115 or 130 bar) and use stable records at the other three settings as the reference library. The folds share observations. A pass describes separation within these finite libraries, not accuracy on a new site.

A full-cooling explanation can discount one unreliable recorder. A reduced-cooling explanation can do the same. Discard their combined suspect channels for the comparison.

- **Identified independently.** Both explanations must discount the same source. Test every possible identity, including no failure. The program assumes someone has supplied the correct identity. It does not discover it.
- **Unknown.** Each explanation can discount a different source. Allow equal and empty exclusions too. If just one permitted comparison overlaps in any fold, the layout is ambiguous.

For the main ten-pair result in [audit_groups.csv](../audit_groups.csv), select named pairs with q = 1. The column separated uses an unknown source. The column separated_if_source_known uses the known case. False means ambiguity is possible. Rows named none use five separate recorders and are outside this count. The four folds are repetitions of the comparison, not forty distinct designs.

## Two different temperature allowances

For a retained temperature, let d be the reduced reference value minus the full reference value. Both explanations allow an individual error ε, so the common relative shift must fall in [d − 2ε, d + 2ε]. Intersect these intervals across retained temperatures. Also enforce [−2B, +2B] if each explanation has an absolute common shift limit B. When flow is retained, the two reference flows must be within 0.20 L/min, twice the individual flow error. If all these conditions hold, one record could fit both references.

At ε = 0.10 °C, all ten pairings pass at B = 3 °C. Six are ambiguous at B = 4 °C. These are example settings. The exact threshold is not implied. The measured pair on slide 2 illustrates the unrestricted model, not the transition at 4 °C. Restricting B could also exclude genuine future observations. Calibration and tests on unseen runs must precede a site decision.

[Source_Knowledge.csv](Source_Knowledge.csv) contains 840 rows (4 folds × 10 pairs × 3 individual error values × 7 common shift settings). Each row reports both source-identity assumptions. The [explorer](../START_HERE.html) uses a subset of these precomputed results. It counts each pair once if any fold fails. The original planner uses the unrestricted shift.

## Why one move can change the answer

In the initial layout, TS1 and TS4 share R1. Suppose the full explanation sets aside R1 and the reduced explanation sets aside the flow recorder R4. Both must accept TS2 and TS3. In the [two matched records](Matched_Cycles.csv), TS2 − TS3 agrees to six decimal places. A shift of about 8.60 °C aligns those two channels. A constructed observation using the temperatures of cycle 1063 and flow of cycle 1795 can fit both explanations.

Now TS4 joins TS2. Discounting that new shared source and flow leaves TS1 and TS3. The reported differences disagree by about 0.638 °C, above the 4ε = 0.40 °C overlap limit. That eliminates this particular overlap. The program must still check every other possible failure combination and opposite-class pair.

For each of six ambiguous starts, either member of the pair can move to any of the other three recorders. There are 36 such moves, of which 16 pass. Some reach the same grouping. The cost model assigns one effort unit per move with compatible spare inputs. The solver does not maximise the margin or estimate actual labour prices. See [planning assumptions](../Planning/README.md).

## Replay comparison

The separate replay assumes individual channels. It scores five variants of each stable cycle. For each omitted channel, take the smallest normalised residual across references. The closest rule names the best candidate. We ranked the gaps between the two best scores and deferred the 411 least decisive cases, matching the strict rule's review workload. The script first verifies each of the 7,245 original closest-channel choices.

| Channel identification | Correct | Wrong | Deferred |
|---|---:|---:|---:|
| Closest, always answer | 7,177 | 68 | 0 |
| Strict | 6,832 | 2 | 411 |
| Closest with retrospective deferrals | 6,834 | 0 | 411 |

The last row uses the full batch to set the review budget. A future threshold needs independent calibration. No superiority claim for strict review follows. These are channel identifications. The [cooling classification scores](../five_channel_summary.csv) answer a different question.

## Reproduce

The extracted package contains all inputs. Run from the folder containing START_HERE.html, using Python 3.12 and NumPy. A clean virtual environment is recommended. The supplementary checks were tested with NumPy 2.3.5. Run without Python optimisation flags so assertions are active.

```sh
python -m pip install numpy==2.3.5
python verify.py
python Planning/test_plans.py
python Review/review.py
python Review/build.py
```

The review uses the included cycle means, original audit, layout limits and replay decisions. It independently computes the source-identity comparison by interval intersection, cross-checks the original audit, writes five CSV files and prints the results. Compare with [Review_Results.txt](Review_Results.txt). The build step regenerates START_HERE.html. In a Git checkout, add the --zip option to refresh the archive using tracked project files.

To rebuild the entire original study first, run the following commands in the same folder on a working copy. They overwrite derived files. The original [methods and dataset attribution](../REPORT.md) explain how to reconstruct the cycle means from UCI.

```sh
python evaluate.py
python certificate.py
python audit_review.py
python demo.py
python Planning/plan.py
python Planning/viewer.py
```

## Next test

Obtain an independently reviewed acquisition map, establish credible bounds by operating mode and reserve entire operating runs on another rig. Compare the planner with retaining the original arrangement and keeping flow separate. Record the actual effort, infeasible recommendations, wrong calls and manual review volume. No field savings, attack detection or safety certification have been established.

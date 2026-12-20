# ThermalEvidence | Commissioning audit and follow-up tests

**Pitch** — Can an engineer tell whether a cooling fault is still distinguishable from bad telemetry when two measurements share one failure point?

### The decision

Review the evidence map before relying on alarms. Five instruments can feed fewer than five independent sources. Two tags may be exported by the same recorder. This study asks whether a single unreliable source could make nominal and reduced cooling indistinguishable. It assumes an error in a source can affect any of its associated readings. A passing result is conditional on the reference library and stated tolerances. It does not certify plant safety.

### What we ran

The [UCI hydraulic rig](https://doi.org/10.24432/C5CW21) contains labelled physical cooler conditions. We used means from four temperature channels and one flow channel, grouped by held-out accumulator pressure. Errors, grouping and display discrepancies are hypothetical. No information about the rig's actual security architecture is assumed. The data have no verified attacks. See REPORT.md for assumptions and provenance.

For each of the ten ways to let exactly two channels share a failure source while the other three stay separate, audit all full/reduced reference pairs. A failure of a shared source can affect both readings together. Each explanation may attribute the problem to a different source. Compare them on channels outside both proposed failures. If those remaining measurements could agree under the error bounds, the design loses its guarantee. The calculation is specific to bounded temperature and flow errors, a common temperature shift and a finite library. It is related to [secure state estimation](https://cnls.lanl.gov/external/gsslides2019/Tabuada.pdf#page=34).

| Assumed grouping | Result in all four folds |
|---|---|
| Five separate channels, up to one unreliable | Separated |
| Five separate channels, up to two unreliable | Ambiguity possible |
| TS1 + TS2, TS1 + TS3, TS2 + TS4 or TS3 + TS4 share one source | Separated |
| TS1 + TS4 or TS2 + TS3 share one source | Ambiguity possible |
| FS2 shares one source with any one temperature | Ambiguity possible |

**Each listed pair represents a separate layout.** Only one pair is grouped per trial. Six of ten layouts failed at ±0.10 °C and ±0.10 L/min. This fraction is not the probability of failure in industry. Even a passing panel can encounter an out-of-library observation, a wrong dependency map or simultaneous failures. There is no general rule that five channels cannot tolerate two errors. For this model, two candidate explanations can each discard two of the five channels and leave just one temperature. With a free common temperature shift that remaining temperature cannot separate the two classes.

### Runtime cross-check

We also let the existing closest trimmed match return its omitted channel. It minimises the worst scaled residual after dropping one input. This is different from averaging after trimming. There were no ties in the omitted channel scores to 1e-10. Each of 1,449 stable cycles was replayed five times with one deliberately offset channel, a common temperature shift and small noise.

| Channel localisation rule | Correct channel | Wrong channel | No unique channel |
|---|---:|---:|---:|
| Closest trimmed match | 7,177 | 68 | 0 |
| Strict verifier | 6,832 | 2 | 411 |

The strict policy made 66 fewer wrong identifications while giving up 345 correct ones. Its value depends on the cost of inspecting the wrong instrument versus escalating an uncertain result. Both methods made zero wrong cooler-class calls in this particular test. The strict verifier deferred 189 cooler classifications. The 411 cases above concern identifying the specific channel, a separate task. Two-error stress results are in REPORT.md.

### Reproduce

Run python audit_review.py from this directory after installing NumPy as described in REPORT.md. It uses cycles.csv and flow.csv and writes audit_groups.csv and localization_comparison.csv. The new analysis concerns commissioning. The runtime demo replay.html still assumes separate sources. It cannot determine intent, identify a malicious actor, or prove a real network is secure.

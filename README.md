# ThermalEvidence

An independent student research prototype for the Thermax InnoMax OT Security theme.

**Can a cooling fault still be distinguished from bad readings when two sensors share a data source?**

The commissioning audit compares sensor configurations and shared failure paths. The offline replay shows how identical display readings can come from different physical conditions, instrument errors or reporting discrepancies.

## Explore the project

- [Commissioning audit and results](ThermalEvidence/AUDIT.md)
- [Method, assumptions and experimental limitations](ThermalEvidence/REPORT.md)
- [Python implementation and data](ThermalEvidence/)
- [Download the complete experiment](ThermalEvidence_Audit.zip)

To run the demo, extract the ZIP and open `ThermalEvidence/replay.html` locally. Select pair 1 and switch between cases A, B and C. The displayed difference stays at 5.954 °C. Check which evidence changes.

## Reproduce the audit

From the repository root, with Python 3.12 and NumPy installed, run the following commands.

```sh
cd ThermalEvidence
python evaluate.py
python certificate.py
python audit_review.py
python verify.py
python demo.py
```

The included CSV files contain derived measurements from Helwig, Pignanelli and Schütze, [Condition Monitoring of Hydraulic Systems](https://doi.org/10.24432/C5CW21), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We computed cycle means and added simulated errors in the replay tests.

The source measurements come from a hydraulic test rig. Security scenarios and shared failure paths are hypothetical. This prototype has no live plant connection and cannot determine malicious intent or certify equipment safety.

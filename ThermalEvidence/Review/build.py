"""Build the offline explorer from the fold-level checks. Pass --zip in a checkout to package it."""
import argparse
import csv
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def render():
    with (HERE / "Source_Knowledge.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    results = {}
    for mode in ("known", "unknown"):
        results[mode] = {}
        for shift in ("free", "4", "3"):
            results[mode][shift] = {}
            for error in ("0.10", "0.11", "0.15"):
                group = [r for r in rows if r["shift_C"] == shift and r["error_C"] == error]
                assert len({(r["pair"], r["holdout_bar"]) for r in group}) == len(group) == 40
                assert all(r[mode] in ("Pass", "Ambiguous") for r in group)
                failures = sorted({r["pair"] for r in group if r[mode] == "Ambiguous"})
                results[mode][shift][error] = failures
    template = (HERE / "explorer.template.html").read_text(encoding="utf8")
    assert template.count("__AUDIT_DATA__") == 1
    page = template.replace("__AUDIT_DATA__", json.dumps(results, separators=(",", ":")))
    (ROOT / "START_HERE.html").write_text(page, encoding="utf8", newline="\n")


def package():
    # Only tracked ThermalEvidence files belong in the public bundle.
    from subprocess import check_output
    names = check_output(["git", "ls-files", "-z", "--", "ThermalEvidence/"], cwd=ROOT.parent)
    paths = sorted(x.decode("utf8") for x in names.split(b"\0") if x)
    assert "ThermalEvidence/START_HERE.html" in paths
    with ZipFile(ROOT.parent / "ThermalEvidence_Planning.zip", "w") as z:
        for name in paths:
            f = ROOT.parent / name
            assert f.resolve().is_relative_to(ROOT) and f.is_file()
            entry = ZipInfo(name, date_time=(2026, 12, 20, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, f.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    print("Packaged", len(paths), "project files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", action="store_true", help="Use tracked paths to update the repository ZIP")
    args = parser.parse_args()
    render()
    if args.zip:
        package()

"""Reproduce the recording-layout and equal-workload checks using offline CSVs.

Run with Python 3.12 and NumPy, without -O. The browser example uses only
the tables produced here. No external service or connected device is needed.
"""
import csv
import itertools
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
TAGS = ("TS1", "TS2", "TS3", "TS4", "FS2")
FOLDS = (90, 100, 115, 130)
BOUNDS = (0, 1, 2, 3, 4, 5, np.inf)
ERRORS = (.10, .11, .15)
FLOW_ERROR = .10
PAIR_IDS = list(itertools.combinations(range(5), 2))


def read(name):
    with (ROOT / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (OUT / name).open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def name(pair):
    return "+".join(TAGS[k] for k in sorted(pair))


def threshold(diffs, gaps, keep, eps):
    """Smallest B permitting a common observation for any opposing pair.

    Relative shift belongs to [-2B,2B]. Each retained temperature restricts
    that shift to [difference - 2 eps, difference + 2 eps]. Intersect them
    and check compatibility of retained flow. Infinity means impossible.
    """
    lo = np.full(gaps.shape, -np.inf)
    hi = np.full(gaps.shape, np.inf)
    for k in keep:
        if k != 4:
            lo = np.maximum(lo, diffs[:, :, k] - 2 * eps)
            hi = np.minimum(hi, diffs[:, :, k] + 2 * eps)
    possible = lo <= hi
    if 4 in keep:
        possible &= gaps <= 2 * FLOW_ERROR
    return np.min(np.maximum(0, np.maximum(lo, -hi))[possible], initial=np.inf) / 2


def compare_sources(raw, flow, stable):
    published = {(int(r["fold"]), r["group"]): r for r in read("audit_groups.csv")}
    rows = []
    for fold in FOLDS:
        train = stable & (raw[:, 4] != fold)
        full = train & (raw[:, 1] == 100)
        low = train & (raw[:, 1] != 100)
        diffs = raw[low, 6:][None, :, :] - raw[full, 6:][:, None, :]
        gaps = abs(flow[full, None] - flow[None, low])
        for eps in ERRORS:
            cache = {}
            for pair in PAIR_IDS:
                groups = [set(pair)] + [{j} for j in range(5) if j not in pair] + [set()]
                limit = {"known": np.inf, "unknown": np.inf}
                for g, h in itertools.product(groups, repeat=2):
                    keep = frozenset(range(5)) - g - h
                    if keep not in cache:
                        cache[keep] = threshold(diffs, gaps, keep, eps)
                    limit["unknown"] = min(limit["unknown"], cache[keep])
                    if g == h:
                        limit["known"] = min(limit["known"], cache[keep])
                for bound in BOUNDS:
                    row = dict(holdout_bar=fold, pair=name(pair), error_C=f"{eps:.2f}",
                               shift_C="free" if np.isinf(bound) else str(bound))
                    for mode in ("known", "unknown"):
                        v = limit[mode]
                        row[mode] = "Ambiguous" if np.isfinite(v) and v <= bound else "Pass"
                    if row["known"] == "Ambiguous":
                        assert row["unknown"] == "Ambiguous"
                    if eps == .10 and np.isinf(bound):
                        prev = published[fold, name(pair)]
                        assert str(row["known"] == "Pass") == prev["separated_if_source_known"]
                        assert str(row["unknown"] == "Pass") == prev["separated"]
                    rows.append(row)
    write("Source_Knowledge.csv", rows)
    summary = []
    for bound in ("0", "1", "2", "3", "4", "5", "free"):
        selected = [r for r in rows if r["shift_C"] == bound and r["error_C"] == "0.10"]
        assert len(selected) == 40
        fail = {m: len({r["pair"] for r in selected if r[m] == "Ambiguous"})
                for m in ("known", "unknown")}
        summary.append(dict(shift_C=bound, known_ambiguous=fail["known"],
                            unknown_ambiguous=fail["unknown"], pairs=10))
    assert [r["unknown_ambiguous"] for r in summary] == [0, 0, 0, 0, 6, 6, 6]
    assert not any(r["known_ambiguous"] for r in summary)
    for fold in FOLDS:
        subset = [r for r in rows if r["holdout_bar"] == fold and
                  r["shift_C"] == "free" and r["error_C"] == "0.10"]
        print("Held out", fold, "bar. Ambiguous pairs out of ten (known, unknown):",
              *[sum(r[m] == "Ambiguous" for r in subset) for m in ("known", "unknown")])
    write("Shift_Sensitivity.csv", summary)
    return rows


def moves(rows):
    layouts = read("Planning/all_layouts.csv")
    assert len(layouts) == 52
    counts = [sum(float(r["limit_exclusive_C"]) > e for r in layouts) for e in ERRORS]
    assert counts == [7, 5, 0]
    print("Passing layouts at 0.10, 0.11 and 0.15 C:", counts)
    limits = {next(g for g in r["layout"].split(" / ") if "+" in g):
              float(r["limit_exclusive_C"]) for r in layouts if r["groups"] == "4"}
    assert len(limits) == 10
    for r in rows:
        if r["shift_C"] == "free":
            assert (limits[r["pair"]] > float(r["error_C"])) == (r["unknown"] == "Pass")
    options = []
    for pair in PAIR_IDS:
        if limits[name(pair)] > .10:
            continue
        for moved, dest in itertools.product(pair, range(5)):
            if dest in pair:
                continue
            after = name((moved, dest))
            limit = limits[after]
            options.append(dict(start=name(pair), moved=TAGS[moved], beside=TAGS[dest],
                                after=after, limit_exclusive_C=limit,
                                pass_010=limit > .10, pass_011=limit > .11))
    successes = [r for r in options if r["pass_010"]]
    assert (len(options), len(successes), len({r["start"] for r in successes})) == (36, 16, 6)
    write("Move_Comparison.csv", options)
    print("16/36 split moves pass. Each of six starts has a one-move solution.")


def example(raw, flow):
    selected = raw[[1794, 1062]]
    assert np.array_equal(selected[:, 0], [1795, 1063])
    assert np.array_equal(selected[:, 1], [100, 20])
    assert np.array_equal(selected[0, 2:6], selected[1, 2:6])
    assert selected[0, 5] == 0
    result = []
    for row in selected:
        cycle = int(row[0])
        result.append(dict(cycle=cycle, cooler_pct=int(row[1]), valve_pct=int(row[2]),
                           pump=int(row[3]), accumulator_bar=int(row[4]),
                           TS1_C=row[6], TS2_C=row[7], TS3_C=row[8], TS4_C=row[9],
                           FS2_L_min=flow[cycle - 1], TS2_minus_TS3_C=row[7]-row[8],
                           TS1_minus_TS3_C=row[6]-row[8]))
        print("Cycle %d: TS2-TS3 %.6f C, TS1-TS3 %.6f C" %
              (cycle, row[7] - row[8], row[6] - row[8]))
    assert abs(result[0]["TS2_minus_TS3_C"] - result[1]["TS2_minus_TS3_C"]) < 1e-9
    assert abs(result[0]["TS1_minus_TS3_C"] - result[1]["TS1_minus_TS3_C"]) > 4 * .10
    write("Matched_Cycles.csv", result)


def workload(raw, flow, stable):
    """Match the original 7,245 nearest-channel calls before deferring any."""
    rng = np.random.default_rng(6007)
    logged = read("localization_comparison.csv")
    gaps, mistakes = [], []
    for fold in FOLDS:
        train = stable & (raw[:, 4] != fold)
        ref = raw[train, 6:]
        for i in np.flatnonzero(stable & (raw[:, 4] == fold)):
            noise = rng.uniform(-.06, .06, 5)
            baseline = np.r_[raw[i, 6:] + rng.uniform(-10, 10), flow[i]] + noise
            for j in range(5):
                v = baseline.copy()
                v[j] += rng.choice([-1., 1.]) * rng.uniform(.6, 2.)
                d = (ref - v[:4]).T
                fc = abs(flow[train] - v[4]) / FLOW_ERROR
                scores = [np.maximum(np.ptp(np.delete(d, k, axis=0), axis=0) / .20, fc).min()
                          for k in range(4)]
                scores.append((np.ptp(d, axis=0) / .20).min())
                best, second = np.argsort(scores)[:2]
                row = logged[len(gaps)]
                assert (int(row["cycle"]), row["offset"], row["nearest"]) == (i+1, TAGS[j], TAGS[best])
                gaps.append(scores[second] - scores[best])
                mistakes.append(int(best != j))
    reviews = sum(r["strict"] not in TAGS for r in logged)
    wrong = sum(r["strict"] in TAGS and r["strict"] != r["offset"] for r in logged)
    rank = np.argsort(gaps)
    assert len(gaps) == len(logged) == 7245 and gaps[rank[reviews-1]] < gaps[rank[reviews]]
    remaining = sum(mistakes[i] for i in rank[reviews:])
    assert (sum(mistakes), reviews, wrong, remaining) == (68, 411, 2, 0)
    rows = [dict(method=m, correct=len(logged)-e-r, wrong=e, deferred=r) for m, e, r in
            [("Closest trimmed", sum(mistakes), 0), ("Strict", wrong, reviews),
             ("Closest with retrospective deferrals", remaining, reviews)]]
    write("Equal_Workload.csv", rows)
    for row in rows:
        print(row["method"], "correct / wrong / deferred:", row["correct"], row["wrong"], row["deferred"])
    print("The gap ranking uses the whole replay batch. No prospective threshold was tested.")


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so validation is enabled.")
    raw = np.loadtxt(ROOT / "cycles.csv", delimiter=",", skiprows=1)
    flow = np.loadtxt(ROOT / "flow.csv", skiprows=1)
    stable = raw[:, 5] == 0
    assert len(raw) == len(flow) == 2205 and sum(stable) == 1449
    print("ThermalEvidence | UCI hydraulic rig | simulated recorder groups")
    print("One unreliable recorder. Flow bound +/-0.10 L/min. Base case: +/-0.10 C, free common shift.")
    rows = compare_sources(raw, flow, stable)
    moves(rows)
    example(raw, flow)
    workload(raw, flow, stable)


if __name__ == "__main__":
    main()

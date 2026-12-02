"""Recompute the published BD table and the selected direct method comparisons from RD tuples."""
import argparse
import csv
import io
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "scripts"))
from bugfix20 import panel
from ts_fixed_analyze import workbook_bdrate
from ts_results_ledger import BD, CLASSES, METRICS

QPS = [str(qp) for qp in panel.QPS]
SEQUENCES = list(panel.SEQUENCES)
SCOPES = {seq: [seq] for seq in SEQUENCES}
SCOPES.update({group: [seq for seq in SEQUENCES if CLASSES[seq] in group] for group in ("C", "E", "CE")})
PAIRS = [("R13-2", "R13-1"), ("R13-2", "Fixed-NoPred"), ("R13-2", "R6-2"),
         ("R7-1", "R2-2"), ("R7-2", "R3-1"), ("R7-2", "R7-1"),
         ("R6-3", "R2-2"), ("R6-5", "R3-1"), ("Fixed-Directional", "Fixed-NoPred")]


def read_rows(filename):
    with (HERE / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def read_curves():
    methods = {name: {seq: {} for seq in SEQUENCES} for name in panel.MODES}
    current = {seq: {} for seq in SEQUENCES}
    for row in read_rows("rd_points.csv"):
        name, seq, qp = (row[k] for k in ("experiment", "sequence", "qp"))
        anchor = tuple(float(row["anchor_" + k]) for k in METRICS)
        if current[seq].setdefault(qp, anchor) != anchor or qp in methods[name][seq]:
            raise ValueError(f"Inconsistent reference or duplicate RD point: {name}/{seq}/{qp}")
        test = tuple(float(row["test_" + k]) for k in METRICS) if row["status"] == "pass" else None
        methods[name][seq][qp] = test
    if any(set(points) != set(QPS) for curves in methods.values() for points in curves.values()):
        raise ValueError("Incorrect QP coverage")
    return methods, current


def score(anchor, test, which="四点"):
    selected = [test[q] if which in ("四点", q) else anchor[q] for q in QPS]
    if None in selected:
        return None
    values = [workbook_bdrate([(anchor[q][c], anchor[q][0]) for q in QPS],
                             [(point[c], point[0]) for point in selected]) for c in (1, 2, 3)]
    y, u, v = values
    return (*values, (6 * y + u + v) / 8)


def check_bd(methods, current):
    table = read_rows("bdrate.csv")
    index = {(r["experiment"], r["scope"], r["qp_or_curve"]): r for r in table}
    expected = len(methods) * len(SCOPES) * (1 + len(QPS))
    if len(index) != len(table) or len(table) != expected:
        raise ValueError("Incorrect BD table size")
    valid, largest = 0, 0.0
    for method, curves in methods.items():
        for which in ("四点", *QPS):
            scores = {s: score(current[s], curves[s], which) for s in SEQUENCES}
            for scope, sequences in SCOPES.items():
                row = index[method, scope, which]
                names = [s for s in sequences if scores[s] is not None]
                if (row["valid_sequence_names"], int(row["valid_sequences"]), int(row["expected_sequences"])) != (
                        ";".join(names), len(names), len(sequences)):
                    raise ValueError(f"Coverage mismatch: {method}/{scope}/{which}")
                if len(names) < len(sequences):
                    if any(row[k] for k in BD) or row["status"] == "可计算":
                        raise ValueError(f"Incomplete result marked available: {method}/{scope}/{which}")
                    continue
                if row["status"] != "可计算":
                    raise ValueError(f"Complete result marked unavailable: {method}/{scope}/{which}")
                gaps = [abs(mean(scores[s][i] for s in names) - float(row[k])) for i, k in enumerate(BD)]
                if max(gaps) > 1e-8:
                    raise ValueError(f"BD mismatch: {method}/{scope}/{which}")
                largest = max(largest, *gaps)
                valid += 1
    return valid, expected, largest


def direct_pairs(methods):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["test", "reference", "equal_rd_points", "improved_sequences",
                     "ce_y_pct", "ce_u_pct", "ce_v_pct", "c_pct", "e_pct", "ce_pct", *SEQUENCES])
    for test, base in PAIRS:
        target, ref = methods[test], methods[base]
        if any(curves[s][q] is None for curves in (ref, target) for s in SEQUENCES for q in QPS):
            raise ValueError(f"Direct comparison requires two full CE curves: {test}/{base}")
        scores = {s: score(ref[s], target[s]) for s in SEQUENCES}
        equal = sum(ref[s][q] == target[s][q] for s in SEQUENCES for q in QPS)
        wins = sum(scores[s][-1] < -1e-10 for s in SEQUENCES)
        results = [*(mean(v[i] for v in scores.values()) for i in range(3)),
                   *(mean(scores[s][-1] for s in SCOPES[g]) for g in ("C", "E", "CE")),
                   *(scores[s][-1] for s in SEQUENCES)]
        writer.writerow([test, base, equal, wins, *(f"{value:.10f}" for value in results)])
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-pairs", action="store_true", help="regenerate paired_methods.csv")
    args = parser.parse_args()
    methods, current = read_curves()
    valid, total, largest = check_bd(methods, current)
    output = HERE / "paired_methods.csv"
    data = direct_pairs(methods)
    if args.write_pairs:
        output.write_text(data, encoding="utf-8")
    elif output.read_text(encoding="utf-8") != data:
        raise ValueError("Direct comparison table differs from the archived result")
    print(f"{valid}/{total} BD rows calculated, {total-valid} empty, max gap {largest:.3g} pp; "
          f"{len(PAIRS)} full direct comparisons verified.")

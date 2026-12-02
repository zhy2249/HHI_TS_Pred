"""Verify returned Bugfix20 reports and export a ledger against the repaired Current."""
import argparse
from collections import Counter
import itertools
import json
import math
from pathlib import Path
import statistics

from bugfix20 import panel
from summarize_bugfix20_LB_CE import (FIXED_RD_SHA256, KEYS, Point, bd_rows, read_chart,
                                      reference_digest, timing_ratio)
from ts_fixed_analyze import sheet_values
from ts_results_ledger import BD, CLASSES, METRICS, csv_text, sequence_result

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "experiments/test_bugfix20_LB_CE/reports"
OUT = ROOT / "docs/experiments/results/bugfix20_lb_ce"
ANCHOR = (ROOT.parent / "HHI_baseline_fixed_2/experiments/anchors/anchor_bugfix_20261201"
          / "anchor_bugfix_20261201.csv")


def table(path, sheet, columns, key_indexes):
    cells = sheet_values(path, sheet)
    rows = {}
    for address in cells:
        if not address.startswith("A") or not address[1:].isdigit() or address == "A1":
            continue
        if cells[address] in (None, ""):
            continue
        number = address[1:]
        values = tuple(cells.get(c + number) for c in columns)
        key = tuple(values[i] for i in key_indexes)
        if key in rows:
            raise ValueError(f"{path.name}/{sheet}: duplicate {key}")
        rows[key] = (number, values)
    return rows


def workbook_points(path, sheet):
    cells = sheet_values(path, sheet)
    points = {}
    for addr, key in cells.items():
        if not addr.startswith("A") or not addr[1:].isdigit() or not isinstance(key, str):
            continue
        key = key.replace(".*.", ".ecm.")
        if key in KEYS:
            if key in points:
                raise ValueError(f"{path.name}/{sheet}: duplicate {key}")
            row = addr[1:]
            points[key] = (row, Point.parse([cells.get(c + row) for c in "BCDEFGHIJK"]))
    if points.keys() != KEYS.keys():
        raise ValueError(f"{path.name}/{sheet}: incomplete LB CE key set")
    return points


def compare_row(actual, expected, key):
    if len(actual) != len(expected):
        raise ValueError(f"{key}: unexpected row width")
    for a, e in zip(actual, expected):
        if a == e:
            continue
        if isinstance(a, (float, int)) and isinstance(e, (float, int)) and math.isclose(a, e, rel_tol=0, abs_tol=1e-9):
            continue
        raise ValueError(f"{key}: received {a!r}, recomputed {e!r}")


def comparisons(curves):
    # The panel predefines four C and three E contents. Resample whole sequences within class.
    current = "Current"
    pairs = [(m, current) for m in panel.MODES]
    pairs += [("R6-2", "R3-1"), ("R6-2", "Fixed-NoPred"), ("R3-2", "R3-1")]
    results = []
    for test, base in pairs:
        seq_bd = {}
        for seq in panel.SEQUENCES:
            t, a = curves[test][seq], curves[base][seq]
            if any(p.status != "pass" for p in (*t, *a)):
                break
            rows = []
            for qp, tp, ap in zip(panel.QPS, t, a):
                row = dict(qp=qp, status="measured", anchor_record_status=ap.status)
                for prefix, point in (("anchor_", ap), ("test_", tp)):
                    row.update(zip((prefix + k for k in METRICS), point.values[:4]))
                rows.append(row)
            result = sequence_result(rows)
            if result["status"] != "complete":
                break
            seq_bd[seq] = result["bd_611_pct"]
        if len(seq_bd) != len(panel.SEQUENCES):
            continue
        by_class = [[v for s, v in seq_bd.items() if CLASSES[s] == g] for g in ("C", "E")]
        totals = [[sum(sample) for sample in itertools.product(values, repeat=len(values))] for values in by_class]
        means = [(c + e) / len(seq_bd) for c, e in itertools.product(*totals)]
        quantiles = statistics.quantiles(means, n=40, method="inclusive")
        loo = [statistics.mean(v for s, v in seq_bd.items() if s != drop) for drop in seq_bd]
        results.append(dict(test=test, reference=base, c_pct=statistics.mean(by_class[0]),
                            e_pct=statistics.mean(by_class[1]), ce_pct=statistics.mean(seq_bd.values()),
                            improved_sequences=sum(v < -1e-10 for v in seq_bd.values()),
                            median_pct=statistics.median(seq_bd.values()), loo_min_pct=min(loo), loo_max_pct=max(loo),
                            bootstrap_p025_pct=quantiles[0], bootstrap_p975_pct=quantiles[-1], **seq_bd))
    return results


def extract(reports, anchor_csv):
    anchor, anchor_sha = read_chart(anchor_csv)
    if anchor_sha != panel.ANCHOR or reference_digest(anchor) != FIXED_RD_SHA256:
        raise ValueError("Expected the registered repaired Current CSV")
    summary = reports / "汇总.xlsx"
    hashes = {summary.name: panel.digest(summary)}
    notes = table(summary, "口径", "AB", (0,))
    for field, expected in (("Reference RD SHA256", FIXED_RD_SHA256),
                            ("修复版原始 anchor CSV SHA256", anchor_sha)):
        if notes[field,][1][1] != expected:
            raise ValueError(f"{summary.name}/{field}: repaired Current identity mismatch")
    overview = table(summary, "总览", "ABCDEFGHIJKLMNOPQRST", (0,))
    detail = table(summary, "逐点结果", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", (0, 2, 3))
    server_bd = table(summary, "BD-rate", "ABCDEFGHIJKL", (0, 2, 3))
    if set(overview) != {(n,) for n in panel.MODES}:
        raise ValueError("Unexpected method catalog in summary")
    points, rates, provenance, curves = [], [], [], {}
    curves["Current"] = {s: [anchor[f"{s}.Q{q}.ecm.lb"] for q in panel.QPS] for s in panel.SEQUENCES}
    for name, mode in panel.MODES.items():
        _, info = overview[name,]
        filename = info[15]
        if filename not in (name + ".xlsm", name + "_未完成.xlsm"):
            raise ValueError(f"{name}: unexpected report name {filename}")
        path = reports / filename
        hashes[path.name] = panel.digest(path)
        test, ref = workbook_points(path, "Test"), workbook_points(path, "Reference")
        source = {}
        for key, (seq, qp) in KEYS.items():
            number, row = detail.pop((name, seq, qp))
            tp, ap = Point.parse(row[6:16]), Point.parse(row[16:26])
            test_row, actual = test[key]
            ref_row, expected = ref[key]
            if (row[1] != CLASSES[seq] or row[5] != key or row[4] != tp.status
                    or tp.test_values() != actual.values or ap.values != expected.values
                    or ap.values[:4] != anchor[key].values[:4] or ap.status != "pass"):
                raise ValueError(f"{name}:{key}: detail, Test or repaired Reference mismatch")
            source[key] = tp
            record = dict(experiment=name, mode=mode, configuration="LB", class_name=CLASSES[seq],
                          sequence=seq, qp=qp, status=tp.status)
            for prefix, point in (("test_", tp), ("anchor_", ap)):
                record.update(zip((prefix + k for k in (*METRICS, "enc_seconds", "dec_seconds")), point.values[:6]))
            points.append(dict(record, workbook=filename, test_cell=f"Test!B{test_row}:K{test_row}",
                               anchor_cell=f"Reference!B{ref_row}:K{ref_row}", summary_row=number))
        counts = Counter(p.status for p in source.values())
        done = counts["pass"] == len(KEYS)
        if filename != name + ("" if done else "_未完成") + ".xlsm" or (info[1] == "完整") != done:
            raise ValueError(f"{name}: stale completion label")
        curves[name] = {s: [source[f"{s}.Q{q}.ecm.lb"] for q in panel.QPS] for s in panel.SEQUENCES}
        rows = []
        reference = {k: p for k, (_, p) in ref.items()}
        ref_label = "修复版 Current（28个RD点匹配）"
        if info[19] != ref_label or reference_digest(reference) != FIXED_RD_SHA256:
            raise ValueError(f"{name}: wrong Reference identity")
        classes, ce = bd_rows(name, source, reference, ref_label, rows)
        times = [timing_ratio(source, reference, i) if done else None for i in (4, 5)]
        compare_row(info[2:15], (counts["pass"], len(KEYS), counts["缺失"] + counts["待确认"],
                    counts["失败"], counts["无效RD"], *classes, *ce, *times), name)
        valid = {(r[2], r[3]) for r in rows if r[2] in panel.SEQUENCES and r[4] == 1}
        for row in rows:
            _, received = server_bd.pop((name, row[2], row[3]))
            compare_row(received, row, (name, row[2], row[3]))
            members = [row[2]] if row[2] in panel.SEQUENCES else [s for s in panel.SEQUENCES if CLASSES[s] in row[2]]
            record = dict(zip(("experiment", "class_name", "scope", "qp_or_curve", "valid_sequences",
                               "expected_sequences", "status", *BD), row[:-1]))
            record["valid_sequence_names"] = ";".join(s for s in members if (s, row[3]) in valid)
            rates.append(record)
        provenance.append(dict(experiment=name, mode=mode, workbook=filename, point_status=dict(counts),
                               server_csv=info[16], server_identity_label=info[17], server_csv_sha256=info[18]))
    if detail or server_bd or any(panel.digest(reports / f) != sha for f, sha in hashes.items()):
        raise ValueError("Unexpected summary rows or source files changed during audit")
    audit = dict(anchor_csv_sha256=anchor_sha, anchor_rd_sha256=FIXED_RD_SHA256, local_workbooks_sha256=hashes,
                 panel=provenance, remote_binaries_frames_and_hashes_verified=False)
    files = {"rd_points.csv": csv_text(points), "bdrate.csv": csv_text(rates),
             "sources.json": json.dumps(audit, indent=2, ensure_ascii=False) + "\n"}
    comparisons_full = comparisons(curves)
    comparison_fields = ("test", "reference", "c_pct", "e_pct", "ce_pct", "improved_sequences", "median_pct",
                         "loo_min_pct", "loo_max_pct", "bootstrap_p025_pct", "bootstrap_p975_pct", *panel.SEQUENCES)
    files["direct_comparisons.csv"] = (csv_text(comparisons_full) if comparisons_full
                                       else ",".join(comparison_fields) + "\n")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=REPORTS)
    parser.add_argument("--anchor-csv", type=Path, default=ANCHOR)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = extract(args.reports, args.anchor_csv)
    for name, contents in files.items():
        path = args.out / name
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != contents:
                parser.exit(1, f"Ledger differs: {path}\n")
        else:
            args.out.mkdir(parents=True, exist_ok=True)
            path.write_text(contents, encoding="utf-8")
    print(f"{'Checked' if args.check else 'Generated'} {len(files)} files in {args.out}")


if __name__ == "__main__":
    main()

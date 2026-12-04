"""Reproduce the December 4 LB B estimate using the registered Current RD points."""
import argparse
import csv
import io
import json
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "bugfix_20261203"
sys.path.insert(0, str(PREVIOUS))
from analyze import B, CE, calculate, grid_rows, read_csv, store
from verify_next10 import ANCHOR, ANCHOR_CSV, REPORTS, digest, extract, require
from summarize_bugfix20_LB_CE import Point
from ts_r14_partial_analysis import bd3
from ts_results_ledger import BD, METRICS, QPS, csv_text, qp_result, sequence_result

METHODS = ("R13-2", "Fixed-NoPred")
NEW_CE = ("R14-5", "R8-9")
MISSING = {(s, 22) for s in ("MarketPlace", "BasketballDrive", "BQTerrace")}
SCOPES = {**{s: (s,) for s in (*B, *CE)}, "B": B, "C": CE[:4], "E": CE[4:], "CE": CE, "BCE": (*B, *CE)}


def read_intake(reports, anchor):
    files = extract(reports, anchor)
    rows = list(csv.DictReader(io.StringIO(files["rd_points.csv"])))
    previous = {(r["run_id"], r["sequence"], r["qp"]): r for r in read_csv(PREVIOUS / "next10/rd_points.csv")}
    fields = ["status", "anchor_status", "server_log_sha256", "server_hash_frame_checks"]
    fields += [p+m for p in ("anchor_", "test_") for m in (*METRICS, "enc_seconds", "dec_seconds")]
    for r in rows:
        old = previous.pop((r["run_id"], r["sequence"], r["qp"]))
        if old["status"] == "pass":
            require(all(old[k] == r[k] for k in fields), f"Previously measured point changed: {r['run_id']}/{r['sequence']}/{r['qp']}")
    require(not previous, "Missing rows in new intake")
    selected = [r for r in rows if r["class_name"] == "B" or r["experiment"] in NEW_CE]
    keys = {f"{s}.Q{q}.ecm.lb": (s,q) for s in B for q in QPS}
    registered, lines = {}, {}
    with anchor.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        for row in reader:
            key = row[0].strip().replace(".*.", ".ecm.") if row else ""
            if key in keys:
                require(key not in registered, f"Duplicate registered anchor row: {key}")
                registered[key], lines[key] = Point.parse(row[1:]), reader.line_num
    require(set(registered) == set(keys) and digest(anchor) == ANCHOR_CSV, "Wrong registered B anchor")
    current = json.loads((reports / "plans-and-sources.json").read_text())["methods"]["B_Current"]["evidence"]
    reference = []
    for k, (s,q) in keys.items():
        point, ev = registered[k], current[k]
        require(point.status == "pass" and bool(ev) == ((s,q) not in MISSING), f"Unexpected anchor coverage: {k}")
        reference.append(dict(sequence=s, qp=q, registered_status=point.status, csv_row=lines[k],
                              run_status="pass" if ev else "缺失", run_log_sha256=ev.get("log_sha256", ""),
                              run_hash_frame_checks=ev.get("hash_count", ""), **dict(zip(METRICS, point.values[:4]))))
    return {"intake_points.csv": csv_text(selected), "current_b.csv": csv_text(reference), "sources.json": files["sources.json"]}


def build_b_grid(name, raw, refs):
    grid = grid_rows([r for r in raw if r["run_id"] == "B_"+name])
    used, filled = [], {}
    require(set(grid) == set(refs), f"Wrong B grid: {name}")
    for (seq, q), row in grid.items():
        ref = refs[seq, q]
        missing = (seq, q) in MISSING
        expected_run = "缺失" if missing else "pass"
        expected_test = "missing" if missing else "measured"
        require(ref["registered_status"] == "pass" and row["anchor_record_status"] == ref["run_status"] == expected_run
                and row["status"] == expected_test,
                f"Unexpected coverage: {name}/{seq}/{q}")
        for metric in METRICS:
            val = float(ref[metric])
            if missing:
                require(row["anchor_"+metric] is None and row["test_"+metric] is None, "Unexpected value at missing point")
                row["anchor_"+metric] = val
            else:
                require(row["anchor_"+metric] == val, f"Independent Current mismatch: {name}/{seq}/{q}/{metric}")
        row["anchor_record_status"] = "pass"
        # Only the four-point scenario receives a test tuple. Single-QP analysis sees the missing target.
        mix = row.copy()
        if missing:
            mix.update({"test_"+m: row["anchor_"+m] for m in METRICS})
            mix["status"] = "anchor_imputed"
        filled[seq,q] = mix
        used.append(dict(experiment=name, sequence=seq, qp=q, actual_test_status=row["test_record_status"],
                         current_run_status=ref["run_status"], registered_csv_row=ref["csv_row"],
                         reference_source="registered_only" if missing else "current_run_matches_registered",
                         four_point_test_source=mix["status"], **{p+m: mix[p+m] for p in ("test_", "anchor_") for m in METRICS}))
    return grid, filled, used


def tables():
    raw = read_csv(HERE / "intake_points.csv")
    refs = {(r["sequence"], int(r["qp"])): r for r in read_csv(HERE / "current_b.csv")}
    previous_ce = read_csv(PREVIOUS / "bugfix20/rd_points.csv")
    combined, used, sensitivity = [], [], []
    for name in METHODS:
        actual, filled, points = build_b_grid(name, raw, refs)
        used.extend(points)
        ce = grid_rows([r for r in previous_ce if r["experiment"] == name])
        require(len(ce) == 28 and all(r["status"] == "measured" and r["anchor_record_status"] == "pass"
                                     for r in ce.values()), f"Wrong CE source: {name}")
        scores = {}
        for seq in (*B, *CE):
            base = actual if seq in B else ce
            mixed = filled if seq in B else ce
            rows = [base[seq, q] for q in QPS]
            scenario = [mixed[seq, q] for q in QPS]
            scores[seq, "four_point_measured"] = sequence_result(rows)
            scores[seq, "four_point_estimate"] = sequence_result(scenario)
            for q in QPS:
                scores[seq, q] = qp_result(rows, q)
            if seq in B:
                rd = [{q: tuple(base[seq,q][p+m] for m in METRICS) for q in QPS if q != 22}
                      for p in ("anchor_", "test_")]
                values = bd3(*rd)
                sensitivity.append(dict(experiment=name, scope=seq, qps="27/32/37", sequences=1, **dict(zip(BD,values))))
        three = [r for r in sensitivity if r["experiment"] == name]
        sensitivity.append(dict(experiment=name, scope="B", qps="27/32/37", sequences=len(three),
                                **{k: mean(r[k] for r in three) for k in BD}))
        for scope, members in SCOPES.items():
            for label in ("four_point_measured", "four_point_estimate", *QPS):
                valid = [s for s in members if scores[s,label]["status"] in ("complete", "imputed", "calculated")]
                imputed = sum(scores[s,label].get("imputed_points", 0) for s in valid)
                values = {k: mean(scores[s,label][k] for s in valid) if valid else "" for k in BD}
                combined.append(dict(experiment=name, scope=scope, curve_or_qp=label,
                                     coverage="all" if len(valid)==len(members) else "subset" if valid else "missing",
                                     used_sequences=len(valid), expected_sequences=len(members),
                                     measured_test_points_used=(4 if isinstance(label,str) else 1)*len(valid)-imputed,
                                     imputed_test_points_used=imputed,
                                     registered_only_anchor_points_used=sum((s,22) in MISSING for s in valid),
                                     **values, valid_sequence_names="|".join(valid)))
    ce_rows = [row for n in NEW_CE for row in calculate(n, "CE", [r for r in raw if r["run_id"] == "CE_"+n])]
    return {"b_estimate_inputs.csv": csv_text(used), "b_bce_bdrate.csv": csv_text(combined),
            "b_qp27_37.csv": csv_text(sensitivity), "ce_completed_bdrate.csv": csv_text(ce_rows)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-intake", action="store_true", help="also check the original spreadsheets and anchor CSV")
    parser.add_argument("--reports", type=Path, default=REPORTS)
    parser.add_argument("--anchor-csv", type=Path, default=ANCHOR)
    parser.add_argument("--write", action="store_true", help="write the derived tables instead of checking them")
    args = parser.parse_args()
    if args.verify_intake:
        for filename, contents in read_intake(args.reports, args.anchor_csv).items():
            store(HERE/filename, contents, args.write)
    for filename, contents in tables().items():
        store(HERE/filename, contents, args.write)
    print("Verified December 4 B estimates, measured subsets, single-QP results and completed CE curves.")

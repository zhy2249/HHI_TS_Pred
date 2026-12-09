"""Verify the December 9 RE3 workbook intake and all updates to outstanding B jobs."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "re1_re2_20261208"
PLAN = HERE.parent / "ts_re3_design"
sys.path.insert(0, str(PREV))
from verify_sources import (NEXT10, RE2, REPORTS, CE, METRICS, audit, check_earlier,
                            crosscheck_rd_export, csv_text, digest, history, read_csv, require,
                            store, unpack, verified)

DESIGN = "aba4a75899b9e56e5b4d89a9faf6521d79fb7354"
PAIR_SHA = "76af268d3edcba49add99c1185b9141e49c56ff2817f00e3f3d1c2ba14f545c6"
RE3 = RE2.parent / "test_ts_re3_LB_CE_B"


def previous_ce():
    curves = history()
    archived = read_csv(PREV / "rd_points.csv")
    for name in {r["experiment"] for r in archived if r["sequence"] in CE}:
        curves[name] = [r for r in archived if r["experiment"] == name and r["sequence"] in CE]
    return curves


def key(row):
    return row["run_id"], row["sequence"], row["qp"]


def verify_prior_jobs(reports, manifests, latest):
    previous = {key(r): r for r in read_csv(PLAN / "existing_b_pending.csv")}
    archive = {key(r): r for r in read_csv(PREV / "b_imputed_points.csv")}
    require(previous.keys() == archive.keys(), "Earlier fill list differs from the frozen jobs")
    for r in read_csv(reports / "prior-receipts.csv"):
        k = key(r)
        frozen = previous.pop(k)
        require(all(r[f] == v for f, v in frozen.items()), f"Frozen job metadata differs: {k}")
        owner = manifests[r["round"]]["methods"][r["method"]]
        target = latest[k]
        evidence = owner["evidence"][f"{k[1]}.Q{k[2]}.ecm.lb"]
        require(r["experiment"] == target["experiment"] and r["runtime"] == target["mode"]
                and r["scope"] == target["class_name"] == "B"
                and r["round"] == {"RE1": REPORTS.name, "RE2": RE2.name}[target["round"]]
                and r["job_id"] == str(owner["receipts"][f"{k[1]}_Q{k[2]}"]["id"])
                and r["log_sha256"] == target["server_log_sha256"] == evidence.get("log_sha256", "")
                and r["status"] == ("通过" if target["status"] == "pass" else "等待回调"),
                f"Invalid forwarded job: {k}")
    require(not previous, "Missing forwarded jobs")


def verify(next10, re1, re2, re3):
    old = verified(next10, re1, re2, re3 / "anchor_bugfix_20261201.csv")
    archived = read_csv(PREV / "rd_points.csv")
    latest = unpack(old["rd_points.csv"])
    stable = check_earlier(archived, latest)
    require({key(r) for r in archived} == {key(r) for r in latest}, "Earlier planned points changed")
    for f, expected in (("catalog.csv", PLAN / "catalog.csv"), ("sequence_matrix.csv", PLAN / "sequence_matrix.csv"),
                        ("existing_b_pending.csv", PLAN / "existing_b_pending.csv"), ("current_b.csv", PREV / "current_b.csv")):
        require(digest(re3 / f) == digest(expected), f"Frozen input changed: {f}")
    for row in read_csv(re3 / "paired_ce.csv"):
        commit, file, line = row["source"].split(":")
        src = archived[int(line) - 2]
        require(commit == DESIGN[:8] and file == "docs/experiments/results/re1_re2_20261208/rd_points.csv"
                and row["experiment"] == src["experiment"] and row["key"] == f"{src['sequence']}.Q{src['qp']}.ecm.lb",
                f"Paired CE row locator differs: {row['source']}")
    new = audit(re3, catalog=PLAN / "catalog.csv", design=DESIGN, previous=previous_ce(),
                runtime_directories=True, paired_sha=PAIR_SHA)
    crosscheck_rd_export(re3)
    require(old["current_b.csv"] == new["current_b_received.csv"] == (PREV / "current_b.csv").read_text(),
            "Shared Current rows changed")
    manifests = {name: json.loads((path / "plans-and-sources.json").read_text())
                 for name, path in ((NEXT10.name,next10), (REPORTS.name,re1), (RE2.name,re2), (RE3.name,re3))}
    ref = manifests[NEXT10.name]["methods"]["B_Current"]
    reuse = manifests[RE3.name]["reference_method"]
    require(all(ref[k] == reuse[k] for k in ("receipts","evidence","csv_sha256","plan")), "RE3 reference differs")
    jobs = [str(r["id"]) for j in manifests.values() for m in j["methods"].values() for r in m["receipts"].values()]
    require(len(set(jobs)) == len(jobs), "Independent rounds share job IDs")
    by_id = {key(r): r for r in latest}
    verify_prior_jobs(re3, manifests, by_id)
    fields = tuple(latest[0])
    points = [r for r in latest if r["class_name"] == "B"]
    for r in unpack(new["rd_points.csv"]):
        points.append({k: "RE3" if k == "round" else r[k] for k in fields})
    require(len({key(r) for r in points}) == len(points) == 480, "Duplicate or unexpected result rows")
    previous_report = json.loads(old["sources.json"])
    previous_report["rounds"]["RE3"] = json.loads(new["sources.json"])
    previous_report.update(stable_dec8_measured=stable, re3_forwarded_jobs=18,
                           re3_export_sha256={name: digest(re3 / name) for name in (
                               "rd-points.csv","prior-receipts.csv","current_b.csv","sequence_matrix.csv",
                               "existing_b_pending.csv","anchor_bugfix_20261201.csv")})
    return {"rd_points.csv": csv_text(points), "sources.json": json.dumps(previous_report, ensure_ascii=False, indent=2)+"\n"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag, default in (("next10",NEXT10), ("re1",REPORTS), ("re2",RE2), ("re3",RE3)):
        parser.add_argument("--"+flag, type=Path, default=default)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for file, data in verify(args.next10, args.re1, args.re2, args.re3).items():
        store(HERE / file, data, args.write)
    print("All four intakes, Current, paired CE and 18 forwarded B jobs verified.")

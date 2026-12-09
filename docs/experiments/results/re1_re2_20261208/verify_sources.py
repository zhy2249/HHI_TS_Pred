"""Check the three December intakes, including the prior callbacks carried in RE2."""
import argparse
import csv
from io import StringIO
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DEC4 = HERE.parent/"ts_re1_20261204"
sys.path.insert(0,str(DEC4))
from re1_results import CE, METRICS, csv_text, history, read_csv, store
from verify_intake import POINT_COLUMNS, REPORTS, audit
from verify_next10 import ANCHOR, REPORTS as NEXT10, compare_row, digest, extract, require, table

RE2 = REPORTS.parent/"test_ts_re2_LB_CE_B"
CATALOG2 = HERE.parent/"ts_re2_design/catalog.csv"
DESIGN2 = "91c2a15a46330d4f2a16cc6c186ec38e60f99d7f"
PAIR2 = "42e9c6a1f9dba9662a1f39e2869d3dcc1297ced727b08adefef9068a07e93e74"


def unpack(text):
    return list(csv.DictReader(StringIO(text)))


def check_earlier(old, latest):
    index = {(r["run_id"],r["sequence"],r["qp"]):r for r in latest}
    measured = [r for r in old if r["status"]=="pass"]
    for row in measured:
        new = index[row["run_id"],row["sequence"],row["qp"]]
        require(all(new[k]==row[k] for k in ("mode","status","anchor_status","server_log_sha256",
                    "server_hash_frame_checks",*("test_"+m for m in METRICS),*("anchor_"+m for m in METRICS))),
                f"Previously measured point changed: {row['run_id']}/{row['sequence']}/{row['qp']}")
    return len(measured)


def crosscheck_rd_export(reports):
    sheet = table(reports/"汇总.xlsx","逐点结果",POINT_COLUMNS,(0,2,3))
    with (reports/"rd-points.csv").open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            k = r["方法"],r["序列"],int(r["QP"])
            _, original = sheet.pop(k)
            require(len(r)==len(original),f"RD export column count differs: {k}")
            fields = [float(v) if isinstance(w,(float,int)) else v or None for v,w in zip(r.values(),original)]
            compare_row(fields,original,k)
    require(not sheet, "Incomplete RD CSV export")


def crosscheck_exports(re2, sources):
    crosscheck_rd_export(re2)
    receipts = read_csv(re2/"prior-receipts.csv")
    seen = set()
    for row in receipts:
        round_id, run, s, q = (row[k] for k in ("round","method","sequence","qp"))
        k = (round_id,run,s,q)
        require(k not in seen, f"Duplicate prior receipt: {k}")
        seen.add(k)
        d = sources[round_id]["methods"][run]
        ev = d["evidence"][f"{s}.Q{q}.ecm.lb"]
        require(row["status"]==("通过" if ev else "等待回调") and row["job_id"]==str(d["receipts"][f"{s}_Q{q}"]["id"])
                and row["log_sha256"]==ev.get("log_sha256",""), f"Forwarded receipt mismatch: {k}")
    expected = {(batch,r["run_id"],r["sequence"],r["qp"])
                for batch,file in ((REPORTS.name,DEC4/"rd_points.csv"),
                                   (NEXT10.name,HERE.parent/"bugfix_b_20261204/intake_points.csv"))
                for r in read_csv(file) if r["status"]=="缺失"}
    expected.update((NEXT10.name,"B_Current",r["sequence"],r["qp"])
                    for r in read_csv(DEC4/"current_b_received.csv") if r["run_status"]=="缺失")
    require(seen==expected,"Forwarded receipts differ from the previous outstanding job list")
    require(digest(re2/"b_anchor_provenance.csv")==digest(CATALOG2.with_name("b_anchor_provenance.csv")),
            "Frozen B reference provenance changed")
    return len(receipts)


def verified(next10, re1, re2, anchor):
    manifests = {}
    for p in (next10,re1,re2):
        manifests[p] = json.loads((p/"plans-and-sources.json").read_text())
    reference = manifests[next10]["methods"]["B_Current"]
    for p in (re1,re2):
        other = manifests[p]["reference_method"]
        require(all(reference[k]==other[k] for k in ("receipts","evidence","csv_sha256","plan")),
                "B_Current was not the same reference run")
    require(all(e and e["ok"] for e in reference["evidence"].values()) and len(reference["evidence"])==20,
            "Incomplete shared Current")
    ids = set()
    for p in (next10,re1,re2):
        for d in manifests[p]["methods"].values():
            for receipt in d["receipts"].values():
                jid = str(receipt["id"])
                require(jid not in ids, f"Job ID reused across rounds: {jid}")
                ids.add(jid)
    n = extract(next10,anchor)
    one = audit(re1)
    old_ce = history()
    previous_re1 = read_csv(DEC4/"rd_points.csv")
    for spec in read_csv(CATALOG2):
        if spec["scope"]=="B":
            name = spec["experiment"]
            old_ce[name] = [r for r in previous_re1 if r["sequence"] in CE and r["experiment"]==name]
    two = audit(re2,catalog=CATALOG2,design=DESIGN2,paired_sha=PAIR2,previous=old_ce,runtime_directories=True)
    previous_count = crosscheck_exports(re2,{NEXT10.name:manifests[next10],REPORTS.name:manifests[re1]})
    old_full, first, second = (unpack(x["rd_points.csv"]) for x in (n,one,two))
    dec4_next = read_csv(HERE.parent/"bugfix_b_20261204/intake_points.csv")
    # The other eight CE methods had already passed in the December 3 archive.
    stable = dict(re1_dec4=check_earlier(previous_re1,first),
                  next10_dec4=check_earlier(dec4_next,old_full),
                  next10_dec3=check_earlier(read_csv(HERE.parent/"bugfix_20261203/next10/rd_points.csv"),old_full))
    require(one["current_b_received.csv"]==two["current_b_received.csv"], "B reference rows disagree")
    rows = []
    for batch, data in (("Next10",[r for r in old_full if r["class_name"]=="B"]),("RE1",first),("RE2",second)):
        for r in data:
            rows.append(dict(round=batch,**{k:r[k] for k in ("run_id","experiment","mode","configuration","class_name",
                "sequence","qp","status","anchor_status","planned_frames","server_hash_frame_checks","server_log_sha256",
                *("test_"+m for m in METRICS),*("anchor_"+m for m in METRICS),"workbook","test_cell","anchor_cell","summary_row")}))
    note = dict(previous_points_verified=stable,forwarded_receipts_verified=previous_count,
                re2_extra_exports_sha256={k:digest(re2/k) for k in ("rd-points.csv","prior-receipts.csv","b_anchor_provenance.csv")},
                rounds={k:json.loads(v["sources.json"]) for k,v in (("Next10",n),("RE1",one),("RE2",two))})
    return {"rd_points.csv":csv_text(rows),"current_b.csv":one["current_b_received.csv"],
            "sources.json":json.dumps(note,ensure_ascii=False,indent=2)+"\n"}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag, default in (("next10",NEXT10),("re1",REPORTS),("re2",RE2),("anchor-csv",ANCHOR)):
        parser.add_argument("--"+flag,type=Path,default=default)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    for name,data in verified(args.next10,args.re1,args.re2,args.anchor_csv).items():
        store(HERE/name,data,args.write)
    print("Verified Next10, RE1, RE2 workbooks, manifests, shared Current and RE2 exports.")

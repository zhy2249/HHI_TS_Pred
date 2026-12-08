"""Read-only checks of the RE1 reports against the frozen plan and independent RD records."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from re1_results import B, BD, CATALOG, CE, HERE, METRICS, PREV, QPS, history, panel, read_csv, store
from verify_next10 import ANCHOR_CSV, DESIGN as OLD_DESIGN, FRAMES, Point, compare_row, digest, require, table, tuples
from ts_results_ledger import CLASSES, csv_text

REPORTS = HERE.parents[3]/"experiments/test_ts_re1_LB_CE_B"
DESIGN = "f29ddc4424afaa0de73cdec24ed66788ec6868c1"
EXPECTED_TREE = "5a50bf2ee738dec2e1b90a95384b4bed9e98558ad75eeb363f4986a51b4d1b48"
POINT_COLUMNS = [*"ABCDEFGHIJKLMNOPQRSTUVWXYZ", "AA","AB","AC","AD","AE","AF","AG"]


def audit(reports, *, catalog=CATALOG, design=DESIGN, previous=None, runtime_directories=False,
          paired_sha="aaa03cb350b28d799891285e5f61bb283b9ab96eb49303a7c643c9d9c91d9ca9"):
    workbook, manifest = reports/"汇总.xlsx", reports/"plans-and-sources.json"
    j = json.loads(manifest.read_text())
    hashes = {f.name:digest(f) for f in (manifest,workbook,reports/"catalog.csv",reports/"paired_ce.csv")}
    specs = {r["row_id"]:r for r in read_csv(catalog)}
    directories = {run:(r["runtime"] if runtime_directories else run) for run,r in specs.items()}
    prev_b = HERE.parent/"bugfix_b_20261204"
    old = json.loads((prev_b/"sources.json").read_text())
    choice = j["b_reference"]
    require({r["round_id"] for r in specs.values()}=={j["protocol"]} and j["design"]==design
            and len(set(directories.values()))==len(specs) and set(directories.values())==set(j["methods"])
            and hashes["catalog.csv"]==digest(catalog) and j["ce_csv_sha256"]==ANCHOR_CSV
            and j["ce_rd_sha256"]==old["anchor_rd_sha256"] and choice["reuse"] is True, "Unexpected design/reference")
    require(j["paired_ce_sha256"]==hashes["paired_ce.csv"]==paired_sha,
            "Wrong frozen CE source for B comparisons")
    if previous is None:
        previous = history()
    key = lambda s,q: f"{s}.Q{q}.ecm.lb"
    ce_ref = {key(r["sequence"],r["qp"]):r for r in previous["R13-2"]}
    controls = [r["experiment"] for r in specs.values() if r["scope"]=="B"]
    frozen = {(n,key(r["sequence"],r["qp"])):r for n in controls for r in previous[n]}
    for row in read_csv(reports/"paired_ce.csv"):
        src = frozen.pop((row["experiment"],row["key"]))
        require(row["runtime"]==src["mode"] and src["status"]=="pass", "Invalid paired CE identity")
        for field, metric in zip(("rate","Y","U","V"),METRICS):
            require(float(row[field])==float(src["test_"+metric]) and float(row["anchor_"+field])==float(src["anchor_"+metric]),
                    f"Paired CE source mismatch: {row['key']}")
    require(not frozen, "Incomplete paired CE references")
    registered_b = {key(r["sequence"],r["qp"]):r for r in read_csv(prev_b/"current_b.csv")}
    info = table(workbook,"总览","ABCDEFGHIJKLMNOPQRS",(0,))
    detail = table(workbook,"逐点结果",POINT_COLUMNS,(0,2,3))
    bd = table(workbook,"BD-rate","ABCDEFGHIJKL",(0,2,3))
    current = j["reference_method"]
    ref_cond = current["plan"]["identity"]["conditions"].copy()
    ref_cond["source"] = j["source"]
    require(ref_cond==choice["conditions"], "B Current differs from the planned B conditions")
    methods = {"B_Current":current, **{run:j["methods"][path] for run,path in sorted(directories.items())}}
    nodes = sorted({e["node"] for m in methods.values() for e in m["evidence"].values() if e})
    aliases = {node:f"N{i}" for i,node in enumerate(nodes,1)}
    points, evidence, ids, references = [], {}, set(), {}
    for run, data in methods.items():
        is_ref = run=="B_Current"
        identity = data["plan"]["identity"]
        build, cond = identity["build"], identity["conditions"]
        spec = specs.get(run)
        directory = directories.get(run,run)
        if runtime_directories and not is_ref:
            require(data["row_id"]==run and data["experiment"]==spec["experiment"], f"Wrong runtime directory: {run}")
        name, scope, mode = ("Current","B","current") if is_ref else (spec["experiment"],spec["scope"],spec["runtime"])
        seqs = CE if scope=="CE" else B
        grid = {key(s,q):(s,q) for s in seqs for q in QPS}
        jobs = {f"{s}_Q{q}" for s,q in grid.values()}
        require(identity["method"]==build["method"]==directory and identity["mode"]==build["mode"]==mode
                and identity["lane"]==("LBeu1" if is_ref else "LBeu2")
                and build["source_tree_sha256"]==cond["source_tree_sha256"]==EXPECTED_TREE
                and build["source"]==cond["source"] and set(data["evidence"])==set(grid)
                and set(data["receipts"])==set(data["plan"]["jobs"])==jobs, f"Identity/grid mismatch: {run}")
        require(cond["frames"]=={s:FRAMES[s] for s in seqs} and cond["qps"]==list(QPS)
                and (cond["encoderRuns"],cond["decoderRuns"])==(1,10) and set(cond["inputs"])==set(seqs)
                and ("per-class/classB_lowdelay.cfg" in cond["cfg"])==(scope=="B"), f"Wrong conditions: {run}")
        require(set(build["sha256"])=={"EncoderApp","DecoderApp","parcat"}
                and all(re.fullmatch("[0-9a-f]{64}",s) for s in build["sha256"].values()), f"Binary identity: {run}")
        if is_ref:
            require(identity["design"]==OLD_DESIGN and cond["source"]==old["source"]
                    and identity["catalog"]==old["catalog_sha256"] and build["sha256"]==old["run_evidence"][run]["server_program_sha256"]
                    and build["macro"]==old["run_evidence"][run]["macro"], "Reused Current build differs")
        else:
            require(identity["design"]==design and identity["catalog"]==hashes["catalog.csv"]
                    and cond["source"]==spec["source_head"]==j["source"]
                    and cond==choice["ce_conditions" if scope=="CE" else "conditions"]
                    and build["macro"]=={spec["macro"]:int(spec["macro_value"])}
                    and build["options"]=="R36_EXACT_OPT=1;R12_EXACT_OPT=1;R10_CACHE=0;stats/trace/shadow=0",
                    f"Plan/build differs from the frozen method: {run}")
            for app in ("EncoderApp","DecoderApp"):
                require(f"EXPERIMENT: TS_FIXED_PREDICTOR={mode}; syntax=experimental-v1" in build["startup"][app],
                        f"Wrong startup: {run}/{app}")
            overview = info[run,][1]
            filename = run+("" if overview[6]=="完整" else "_未完成")+".xlsm"
            book = reports/filename
            hashes[filename] = digest(book)
            test_sheet, ref_sheet = (tuples(book,s,set(grid)) for s in ("Test","Reference"))
        counts = Counter()
        for k,(s,q) in grid.items():
            job = f"{s}_Q{q}"
            receipt, ev = data["receipts"][job], data["evidence"][k]
            jid = str(receipt["id"])
            require(jid.isdigit() and jid not in ids and receipt["state"]=="accepted"
                    and receipt["job"]==data["plan"]["jobs"][job]["job"], f"Job mismatch: {run}/{k}")
            ids.add(jid)
            if ev:
                require(ev["ok"] is True and not ev["reason"] and ev["simulator_rc"]==0 and ev["runtime"]==mode
                        and str(ev["job_id"])==jid and ev["node"] and ev["frames"]==FRAMES[s]
                        and ev["hash_count"]==10*FRAMES[s] and re.fullmatch("[0-9a-f]{64}",ev["log_sha256"]),
                        f"Invalid callback: {run}/{k}")
                if not is_ref:
                    require(ev["allocated_cpus"]==ev["affinity_cpus"]==1, f"CPU allocation: {run}/{k}")
                counts.update(passed=1, frames=ev["frames"], hash_checks=ev["hash_count"])
            if is_ref:
                continue
            line, r = detail.pop((run,s,q))
            t, a = Point.parse(r[12:22]), Point.parse(r[22:32])
            require(r[1]==scope and r[4]==FRAMES[s] and r[11]==k and r[5]==t.status==("pass" if ev else "缺失")
                    and r[32]==a.status, f"Point status: {run}/{k}")
            compare_row(r[6:11],tuple(ev.get(f) for f in ("node","allocated_cpus","affinity_cpus","job_id","hash_count")), (run,k,"callback"))
            compare_row(test_sheet[k][0].values,t.test_values(),(run,k,"Test"))
            compare_row(ref_sheet[k][0].values,a.test_values(),(run,k,"Reference"))
            if scope=="CE":
                require(a.status=="pass" and a.values[:4]==tuple(float(ce_ref[k]["anchor_"+m]) for m in METRICS), f"CE anchor: {k}")
            else:
                prev, ref_ev = registered_b[k], current["evidence"][k]
                require(a.status==("pass" if ref_ev else "缺失"), f"B reference state: {k}")
                if prev["run_status"]=="pass":
                    require(ref_ev and prev["run_log_sha256"]==ref_ev["log_sha256"], f"Earlier B callback mismatch: {k}")
                if ref_ev:
                    require(a.values[:4]==tuple(float(prev[m]) for m in METRICS), f"B reference tuple mismatch: {k}")
                references[k] = dict(sequence=s,qp=q,previous_run_status=prev["run_status"],run_status=a.status,
                                     log_sha256=ref_ev.get("log_sha256"), **dict(zip(METRICS,a.values[:4])))
            point = dict(run_id=run,experiment=name,mode=mode,configuration="LB",class_name=CLASSES[s],sequence=s,qp=q,
                         status=t.status,anchor_status=a.status,planned_frames=FRAMES[s],node_group=aliases.get(ev.get("node")),
                         allocated_cpus=ev.get("allocated_cpus"),affinity_cpus=ev.get("affinity_cpus"),
                         server_hash_frame_checks=ev.get("hash_count"),server_log_sha256=ev.get("log_sha256"))
            for prefix,obj in (("test_",t),("anchor_",a)):
                point.update(zip((prefix+m for m in (*METRICS,"enc_seconds","dec_seconds")),obj.values[:6]))
            points.append(dict(point,workbook=filename,test_cell=test_sheet[k][1],anchor_cell=ref_sheet[k][1],summary_row=line))
        evidence[run] = dict(mode=mode,macro=build["macro"],binary_sha256=build["sha256"],server_csv_sha256=data["csv_sha256"],
                             receipts=len(jobs),passed=counts["passed"],frames=counts["frames"],hash_checks=counts["hash_checks"])
    rates, overview_rows = panel(points,catalog,previous)
    for r in rates:
        run = r["run_id"]
        label = (design[:8]+" paired_ce.csv" if r["basis"]=="reused_ce" else "同方法修复版 CE7 + B5" if r["scope"]=="BCE"
                 else "Current CE "+j["ce_rd_sha256"][:12] if specs[run]["scope"]=="CE" else "Current B "+choice["path"])
        k = (run,r["scope"],r["qp_or_curve"])
        compare_row(bd.pop(k)[1],(*[run,r["class_name"],r["scope"],r["qp_or_curve"],r["valid_sequences"],
                                   r["expected_sequences"],r["status"]],*(r[m] for m in BD),label),k)
    for r in overview_rows:
        run=r["run_id"]
        block=[p for p in points if p["run_id"]==run]
        spec=specs[run]
        nref=sum(p["anchor_status"]=="pass" for p in block)
        complete=r["measured_points"]==nref==len(block)
        label="Current CE "+j["ce_rd_sha256"][:12] if spec["scope"]=="CE" else "Current B "+choice["path"]
        compare_row(info.pop((run,))[1],(run,spec["scope"],r["measured_points"],len(block),nref,0,"完整" if complete else "未完成",
                    *(r[k] for k in BD),r["enc_ratio_pct"],r["dec_ratio_pct"],block[0]["workbook"],directories[run]+"/AJ2017_2.csv",
                    spec["runtime"],evidence[run]["server_csv_sha256"],label,spec["experiment"]),run)
    require(not info and not detail and not bd and len(references)==20 and all(digest(reports/k)==h for k,h in hashes.items()),
            "Unexpected extra rows, missing B reference or intake changed")
    note = dict(protocol=j["protocol"],design=design,source=j["source"],source_tree_sha256=EXPECTED_TREE,
                ce_anchor_csv_sha256=ANCHOR_CSV,ce_rd_sha256=j["ce_rd_sha256"],template_sha256=j["workbook_sha256"],
                local_source_sha256=hashes,methods=evidence)
    return {"rd_points.csv":csv_text(points),"current_b_received.csv":csv_text(list(references.values())),
            "sources.json":json.dumps(note,ensure_ascii=False,indent=2)+"\n"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=REPORTS)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for file,contents in audit(args.reports).items():
        store(HERE/file,contents,args.write)
    print("RE1 workbooks, callback evidence, independent references and reported BD rows verified.")

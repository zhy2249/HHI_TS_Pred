"""Read-only intake check for the December 3 Next10 reports and callback manifest."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from analyze import B, CE, HERE, ROOT, calculate, read_csv, store
from bugfix20_results_ledger import ANCHOR, compare_row, table
from summarize_bugfix20_LB_CE import FIXED_RD_SHA256, Point, read_chart, reference_digest
from ts_fixed_analyze import sheet_values
from ts_results_ledger import BD, CLASSES, METRICS, QPS, csv_text

REPORTS = ROOT / "experiments/test_bugfix10CE_2B_20261202"
CATALOG = HERE.parent / "bugfix_next10ce_2b_20261202/catalog.csv"
DESIGN = "69fb4cda6281df3e21d9faa3a6c4a54bdd9c2df9"
ANCHOR_CSV = "416731989ceb81ff8c84307ea0f38d2e1967c5f7d6d16f2292b40a19e39bb408"
FRAMES = dict(zip((*CE, *B), (250,300,250,150,300,300,300,300,300,250,250,300)))
DETAIL_COLS = [*"ABCDEFGHIJKLMNOPQRSTUVWXYZ", "AA", "AB", "AC", "AD", "AE"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tuples(path, sheet, keys):
    cells = sheet_values(path, sheet)
    out = {}
    for address, value in cells.items():
        if not re.fullmatch(r"A\d+", address) or not isinstance(value,str):
            continue
        key = value.replace(".*.", ".ecm.")
        if key not in keys:
            continue
        row = address[1:]
        require(key not in out, f"Duplicate {path.name}/{sheet}/{key}")
        out[key] = (Point.parse([cells.get(c+row) for c in "BCDEFGHIJK"]), f"{sheet}!B{row}:K{row}")
    require(set(out)==keys, f"Wrong grid in {path.name}/{sheet}")
    return out


def extract(reports, anchor_csv):
    source = reports / "plans-and-sources.json"
    summary = reports / "汇总.xlsx"
    hashes = {p.name:digest(p) for p in (source, summary)}
    manifest = json.loads(source.read_text(encoding="utf-8"))
    catalog = {r["run_id"]:r for r in read_csv(CATALOG)}
    anchor, sha = read_chart(anchor_csv)
    require(sha==manifest["ce_csv_sha256"]==ANCHOR_CSV and reference_digest(anchor)==manifest["ce_rd_sha256"]==FIXED_RD_SHA256,
            "CE anchor fingerprint mismatch")
    require(manifest["design"]==DESIGN and manifest["b_reference"]["reuse"] is False, "Unexpected design/B reference")
    overview = table(summary,"总览","ABCDEFGHIJK",(0,))
    detail = table(summary,"逐点结果",DETAIL_COLS,(0,2,3))
    server_bd = table(summary,"BD-rate","ABCDEFGHIJKL",(0,2,3))
    require(set(overview)=={(k,) for k in catalog} and set(manifest["methods"])==set(catalog)|{"B_Current"}, "Catalog mismatch")
    provenance, points, rates, conditions, ids = {}, [], [], {}, set()
    current_b = manifest["methods"]["B_Current"]
    catalog_sha = digest(CATALOG)
    hosts = sorted({e["node"] for method in manifest["methods"].values() for e in method["evidence"].values() if e})
    node_groups = {host:f"N{i}" for i,host in enumerate(hosts,1)}
    for run in ("B_Current", *catalog):
        reference = run=="B_Current"
        spec = (dict(experiment="Current", scope="B", runtime="current", macro="JVET_BJUT_TS_FIXED_NOPRED",
                     macro_value="0", source_commit=manifest["source"]) if reference else catalog[run])
        scope, name = spec["scope"], spec["experiment"]
        data = manifest["methods"][run]
        plan = data["plan"]
        identity = plan["identity"]
        build = identity["build"]
        cond = identity["conditions"]
        seqs = CE if scope=="CE" else B
        keys = {f"{s}.Q{q}.ecm.lb":(s,q) for s in seqs for q in QPS}
        jobs = {f"{s}_Q{q}" for s,q in keys.values()}
        require(identity["design"]==DESIGN and identity["catalog"]==catalog_sha and identity["method"]==build["method"]==run
                and identity["mode"]==build["mode"]==spec["runtime"] and identity["lane"]==("LBeu1" if reference else "LBeu2")
                and build["macro"]=={spec["macro"]:int(spec["macro_value"])} and build["source"]==cond["source"]==spec["source_commit"]==manifest["source"]
                and build["source_tree_sha256"]==cond["source_tree_sha256"], f"Plan/build mismatch: {run}")
        require(set(build["sha256"])=={"EncoderApp","DecoderApp","parcat"} and all(re.fullmatch(r"[0-9a-f]{64}",v) for v in build["sha256"].values()),
                f"Invalid binary fingerprints: {run}")
        require(cond["frames"]=={s:FRAMES[s] for s in seqs} and list(QPS)==cond["qps"] and
                (cond["encoderRuns"],cond["decoderRuns"])==(1,10) and set(cond["inputs"])==set(seqs)
                and ("per-class/classB_lowdelay.cfg" in cond["cfg"])==(scope=="B")
                and conditions.setdefault(scope,cond)==cond, f"Conditions mismatch: {run}")
        require(set(plan["jobs"])==set(data["receipts"])==jobs and set(data["evidence"])==set(keys), f"Wrong job grid: {run}")
        summary_rows, current_status = [], []
        if not reference:
            _, info = overview.pop((run,))
            filename = run + ("" if info[6]=="完整" else "_未完成") + ".xlsm"
            book = reports / filename
            hashes[filename] = digest(book)
            test, ref = tuples(book,"Test",set(keys)), tuples(book,"Reference",set(keys))
        successful = frames = checks = 0
        nodes = set()
        for k,(seq,qp) in keys.items():
            job = f"{seq}_Q{qp}"
            receipt = data["receipts"][job]
            job_id = str(receipt["id"])
            require(receipt["state"]=="accepted" and job_id.isdigit() and job_id not in ids and
                    receipt["job"]==plan["jobs"][job]["job"], f"Receipt mismatch: {run}/{k}")
            ids.add(job_id)
            ev = data["evidence"][k]
            if ev:
                require(ev["ok"] is True and not ev["reason"] and ev["simulator_rc"]==0 and ev["runtime"]==spec["runtime"]
                        and str(ev["job_id"])==job_id and bool(ev["node"]) and ev["frames"]==FRAMES[seq]
                        and ev["hash_count"]==10*FRAMES[seq] and re.fullmatch(r"[0-9a-f]{64}",ev["log_sha256"]),
                        f"Invalid callback evidence: {run}/{k}")
                successful += 1
                frames += ev["frames"]
                checks += ev["hash_count"]
                nodes.add(ev["node"])
            if reference:
                continue
            number, row = detail.pop((run,seq,qp))
            target, baseline = Point.parse(row[10:20]), Point.parse(row[20:30])
            require(row[1]==scope and row[4]==FRAMES[seq] and row[9]==k and
                    row[5]==target.status==("pass" if ev else "缺失") and row[30]==baseline.status, f"Point status: {run}/{k}")
            compare_row(row[6:9], (ev.get("node"), ev.get("job_id"), ev.get("hash_count")), (run,k,"callback"))
            compare_row(test[k][0].values, target.test_values(), (run,k,"Test"))
            compare_row(ref[k][0].values, baseline.test_values(), (run,k,"Reference"))
            if scope=="CE":
                compare_row(baseline.values,anchor[k].values,(run,k,"independent Current"))
            else:
                require(baseline.status==("pass" if current_b["evidence"][k] else "缺失"), f"B reference coverage: {k}")
            if ev:
                require(all(isinstance(t,float) and t>0 for t in target.values[4:6]), f"Timing missing: {run}/{k}")
            rec = dict(experiment=name, run_id=run, mode=spec["runtime"], configuration="LB", class_name=CLASSES[seq],
                       sequence=seq, qp=qp, status=target.status, anchor_status=baseline.status, planned_frames=FRAMES[seq],
                       accepted_receipt=True, node_group=node_groups.get(ev.get("node")),
                       server_hash_frame_checks=ev.get("hash_count"), server_log_sha256=ev.get("log_sha256"))
            for prefix,p in (("test_",target),("anchor_",baseline)):
                rec.update(zip((prefix+m for m in (*METRICS,"enc_seconds","dec_seconds")), p.values[:6]))
            summary_rows.append(dict(rec, workbook=filename, test_cell=test[k][1], anchor_cell=ref[k][1], summary_row=number))
            current_status.append(baseline.status)
        provenance[run] = dict(mode=spec["runtime"], macro=build["macro"], server_program_sha256=build["sha256"],
                               server_csv_sha256=data["csv_sha256"], accepted=len(jobs), passed=successful,
                               verified_frames_reported=frames, hash_frame_checks_reported=checks, distinct_nodes=len(nodes))
        if reference:
            require(cond==manifest["b_reference"]["conditions"], "B Current conditions mismatch")
            continue
        calc = calculate(name,scope,summary_rows)
        for r in calc:
            _, reported = server_bd.pop((run,r["scope"],r["qp_or_curve"]))
            label = "Current CE "+FIXED_RD_SHA256[:12] if scope=="CE" else "Current B LBeu1"
            compare_row(reported,(run,r["class_name"],r["scope"],r["qp_or_curve"],r["valid_sequences"],r["expected_sequences"],
                                  r["status"],*(r[k] for k in BD),label), (run,r["scope"],r["qp_or_curve"]))
        totals = next(r for r in calc if (r["scope"],r["qp_or_curve"])==(scope,"四点"))
        nref = current_status.count("pass")
        complete = successful==nref==len(keys)
        compare_row(info,(run,scope,successful,len(keys),nref,0,"完整" if complete else "未完成",*(totals[k] for k in BD)),run)
        points.extend(summary_rows)
        rates.extend(calc)
    require(not overview and not detail and not server_bd, "Unexpected unconsumed summary rows")
    require(all(digest(reports/k)==v for k,v in hashes.items()), "Intake changed while reading")
    note = dict(design=DESIGN, source=manifest["source"], catalog_sha256=catalog_sha, anchor_csv_sha256=sha,
                anchor_rd_sha256=FIXED_RD_SHA256, source_tree_sha256=conditions["CE"]["source_tree_sha256"],
                local_files_sha256=hashes, server_template_sha256=manifest["workbook_sha256"], run_evidence=provenance)
    return {"rd_points.csv":csv_text(points), "bdrate.csv":csv_text(rates),
            "sources.json":json.dumps(note,ensure_ascii=False,indent=2)+"\n"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports",type=Path,default=REPORTS)
    parser.add_argument("--anchor-csv",type=Path,default=ANCHOR)
    parser.add_argument("--write",action="store_true",help="record the derived snapshot")
    args = parser.parse_args()
    for file, contents in extract(args.reports,args.anchor_csv).items():
        store(HERE/"next10"/file, contents, args.write)
    print("Next10 workbooks, job evidence, references and BD results verified.")

"""Recalculate the RE1 intake from archived RD tuples and the registered controls."""
import argparse
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "bugfix_20261203"
CATALOG = HERE.parent / "ts_re1_design/catalog.csv"
sys.path.insert(0, str(PREV))
from analyze import B, CE, calculate, grid_rows, read_csv, sensitivity, store
from ts_results_ledger import BD, METRICS, QPS, csv_text, qp_result, sequence_result

# Each comparison integrates the test curve against the named control.
PAIRS = (
    ("R14-4","R14-3"), ("R14-2","R14-1"), ("R14-3","R14-1"), ("R14-4","R14-2"),
    ("R8-11","R8-12"), ("R8-11","R14-3"), ("R8-16","R8-15"), ("R8-15","R7-1"),
    ("R8-12","R8-10"), ("R8-10","R7-1"), ("R8-10","R6-4"), ("R6-4","R6-3"),
    ("R4-4","R3-1"), ("R9-13","R9-3"), ("R8-11","R8-16"), ("R8-16","R6-4"),
)
GROUPS = {"C": CE[:4], "E": CE[4:], "CE": CE}
BOUNDS = [f"{c}_overlap_{edge}_db" for c in "yuv" for edge in ("low","high")] + ["max_vba_gap_pp"]


def history():
    out = {}
    for path in (PREV/"bugfix20/rd_points.csv", PREV/"next10/rd_points.csv",
                 HERE.parent/"bugfix_b_20261204/intake_points.csv"):
        batch = defaultdict(list)
        for row in read_csv(path):
            if row["sequence"] in CE:
                batch[row["experiment"]].append(row)
        out.update(batch)
    return out


def scores(run, method, scope, points, basis):
    grid = grid_rows(points)
    rows = calculate(method, scope, points)
    for row in rows:
        row.update(run_id=run, basis=basis)
        seq, label = row["scope"], row["qp_or_curve"]
        info = {}
        if (seq,QPS[0]) in grid:
            curve = [grid[seq,q] for q in QPS]
            info = sequence_result(curve) if label == "四点" else qp_result(curve,label)
        row.update({k: info.get(k) for k in BOUNDS})
    return rows


def panel(points, catalog=CATALOG, prior=None):
    if prior is None:
        prior = history()
    by_run = defaultdict(list)
    for row in points:
        by_run[row["run_id"]].append(row)
    rates, overview = [], []
    for spec in read_csv(catalog):
        run, name, scope = spec["row_id"], spec["experiment"], spec["scope"]
        records = by_run[run]
        result = scores(run,name,scope,records,"new")
        rates.extend(result)
        indexed = {(r["scope"],r["qp_or_curve"]): r for r in result}
        full = indexed[scope,"四点"]
        seqs = CE if scope == "CE" else B
        valid = {s: indexed[s,"四点"]["bd_611_pct"] for s in seqs if indexed[s,"四点"]["valid_sequences"]}
        passed = [r for r in records if r["status"] == "pass"]
        ceiling = min(-.04, (-1.2-7*full["bd_611_pct"])/5) if scope == "CE" and len(valid)==7 else None
        overview.append(dict(run_id=run, experiment=name, scope=scope, measured_points=len(passed),
                             planned_points=len(records), complete_curves=len(valid),
                             improved_curves=sum(v < 0 for v in valid.values()),
                             available_curve_mean_pct=mean(valid.values()) if valid else None,
                             **{k:full[k] for k in BD},
                             c_pct=indexed.get(("C","四点"),{}).get("bd_611_pct"),
                             e_pct=indexed.get(("E","四点"),{}).get("bd_611_pct"),
                             **{f"q{q}_pct":indexed[scope,q]["bd_611_pct"] for q in QPS}, **sensitivity(valid),
                             omit_two_largest_savings_pct=mean(sorted(valid.values())[2:]) if len(valid)==7 else None,
                             required_b_pct=ceiling,
                             **{f"{op}_ratio_pct":100*sum(float(r["test_"+op+"_seconds"]) for r in records)
                                /sum(float(r["anchor_"+op+"_seconds"]) for r in records)
                                if len(valid)==len(seqs) else None for op in ("enc","dec")}))
        if scope == "B":
            reused = scores(run,name,"CE",prior[name],"reused_ce")
            rates.extend(reused)
            ce = {r["qp_or_curve"]: r for r in reused if r["scope"]=="CE"}
            for q in ("四点", *QPS):
                b, c = indexed["B",q], ce[q]
                count = b["valid_sequences"] + c["valid_sequences"]
                rates.append(dict(b, class_name="BCE", scope="BCE", basis="new_b_and_reused_ce",
                                  expected_sequences=12, valid_sequences=count,
                                  valid_sequence_names=";".join(filter(None,(b["valid_sequence_names"],c["valid_sequence_names"]))),
                                  status="可计算" if count==12 else "有效序列不足",
                                  **{k:(5*b[k]+7*c[k])/12 if count==12 else None for k in BD}))
    return rates, overview


def comparisons(points):
    curves = history()
    new = defaultdict(list)
    for row in points:
        if row["sequence"] in CE:
            new[row["experiment"]].append(row)
    curves.update(new)
    out = []
    for method, control in PAIRS:
        rows = curves[method]
        ref = {(r["sequence"],int(r["qp"])):r for r in curves[control]}
        grid = grid_rows(rows,reference=ref)
        vals = {}
        for seq in CE:
            result = sequence_result([grid[seq,q] for q in QPS])
            if result["status"] == "complete":
                vals[seq] = result
        common, equal, timings = 0, 0, []
        for r in rows:
            other = ref[r["sequence"],int(r["qp"])]
            if r["status"] != "pass" or other["status"] != "pass":
                continue
            if any(float(r["anchor_"+k]) != float(other["anchor_"+k]) for k in METRICS):
                raise ValueError(f"Current differs in control {method}/{control}")
            common += 1
            equal += all(float(r["test_"+k])==float(other["test_"+k]) for k in METRICS)
            if method in new and control in new and all(r[k] and r[k]==other[k] for k in
                                                       ("node_group","allocated_cpus","affinity_cpus")):
                timings.append((r,other))
        weighted = {s:r["bd_611_pct"] for s,r in vals.items()}
        out.append(dict(test=method, control=control, common_points=common, equal_rd_points=equal,
                        complete_curves=len(vals), improved_curves=sum(v<0 for v in weighted.values()),
                        available_curve_mean_pct=mean(weighted.values()) if weighted else None,
                        **{key.lower()+"_pct":mean(weighted[s] for s in seqs) if all(s in vals for s in seqs) else None
                           for key,seqs in GROUPS.items()},
                        **{k:mean(r[k] for r in vals.values()) if len(vals)==7 else None for k in BD[:3]},
                        **sensitivity(weighted), **{s:weighted.get(s) for s in CE},
                        same_node_points=len(timings) if control in new and method in new else None,
                        **{f"matched_{op}_ratio_pct":100*sum(float(l["test_"+op+"_seconds"]) for l,r in timings)
                           /sum(float(r["test_"+op+"_seconds"]) for l,r in timings) if timings else None for op in ("enc","dec")}))
    return out


def plot_sequences(rates, overview):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    runs = [r for r in overview if r["scope"]=="CE" and r["measured_points"]]
    values = {(r["run_id"],r["scope"]):r["bd_611_pct"] for r in rates if r["basis"]=="new" and r["qp_or_curve"]=="四点"}
    cells = [[values[r["run_id"],s] for s in CE] for r in runs]
    palette = LinearSegmentedColormap.from_list("bd", ["#096565","#fafafa","#a23d32"])
    palette.set_bad("#d9dde0")
    fig, ax = plt.subplots(figsize=(10,5.2), layout="constrained")
    ax.imshow([[v if v is not None else float("nan") for v in row] for row in cells],
              cmap=palette, vmin=-0.60, vmax=0.60, aspect="auto")
    ax.set_xticks(range(7), ["Basketball\nDrill","BQMall","PartyScene","RaceHorsesC","FourPeople","Johnny","Kristen\nAndSara"])
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(runs)),[f"{r['run_id']}   {r['experiment']}" for r in runs])
    ax.tick_params(length=0, pad=5)
    ax.axvline(3.5,color="#999999",lw=1)
    for i,row in enumerate(cells):
        for j,v in enumerate(row):
            ax.text(j,i,"—" if v is None else f"{v:+.3f}",ha="center",va="center",
                    color="white" if v is not None and abs(v)>.38 else "#152327",fontsize=9)
    ax.set_title("LB CE sequence BD-rate vs repaired Current (%)",pad=12)
    fig.savefig(HERE/"sequence_bdrate.png",dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--plot", action="store_true", help="render the sequence figure (Matplotlib)")
    args = parser.parse_args()
    points = read_csv(HERE/"rd_points.csv")
    rates, overview = panel(points)
    for filename, rows in (("bdrate.csv",rates), ("overview.csv",overview), ("paired.csv",comparisons(points))):
        store(HERE/filename, csv_text(rows), args.write)
    if args.plot:
        plot_sequences(rates,overview)
    print(f"Verified {len(points)} planned points, {len(rates)} BD rows and {len(PAIRS)} direct comparisons.")

"""Recalculate RE3, update earlier B curves and backtest their remaining authorized fills."""
import argparse
from collections import defaultdict
from statistics import mean

from intake import HERE, PREV, PLAN, CE, csv_text, previous_ce, read_csv, require, store
from recalculate import B, BD, QPS, ce_results, estimates, grid_rows, sequence_result, use_anchor

# The first pairs follow the frozen CE controls. R9-5 is also compared with the CE leaders.
PAIRS = {
    "R8-2": ("R8-1","R8-3"), "R8-5": ("R8-4","R8-6","R8-2"),
    "R8-13": ("R8-1","R8-14"), "R8-14": ("R8-4","R6-5","R8-13"),
    "R9-4": ("R8-1","R8-12"), "R9-5": ("R8-12","R9-3","R9-13","R8-11","R8-17"),
    "R9-6": ("R8-12","R9-7"), "R4-1": ("R3-1","R4-2"), "R4-2": ("R3-1","R4-1"),
    "R12-11": ("R8-17","R8-11","R6-7"),
}


def change_table(old, current, names):
    changes = []
    for name in names:
        for scope in (*B,"B","BCE"):
            before, now = old[name,scope,"anchor_fill4"], current[name,scope,"anchor_fill4"]
            changes.append(dict(experiment=name,scope=scope,
                                previous_measured=int(before["measured_test_points"]),
                                latest_measured=now["measured_test_points"],
                                previous_filled=int(before["imputed_test_points"]),latest_filled=now["imputed_test_points"],
                                previous_bd_611_pct=float(before["bd_611_pct"]),latest_bd_611_pct=now["bd_611_pct"],
                                latest_minus_previous_pp=now["bd_611_pct"]-float(before["bd_611_pct"])))
    return changes


def backtest(missing, curves, index):
    output = []
    for name, rows in curves.items():
        if not all(r["status"]=="pass" for r in rows):
            continue
        actual_b = index[name,"B","measured4"]["bd_611_pct"]
        grid = grid_rows(rows)
        for candidate, mask in missing.items():
            if not mask:
                continue
            sequences = []
            for s in B:
                pts = [use_anchor(grid[s,q]) if (s,q) in mask else grid[s,q] for q in QPS]
                sequences.append(sequence_result(pts)["bd_611_pct"])
            error = mean(sequences)-actual_b
            output.append(dict(complete_control=name,missing_like=candidate,masked_points=len(mask),
                               actual_b_pct=actual_b,masked_b_pct=mean(sequences),
                               masked_minus_actual_b_pp=error,masked_minus_actual_bce_pp=5*error/12))
    return output


def plot_changes(changes):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.lines import Line2D

    changed = sorted((r for r in changes if r["scope"]=="BCE" and r["previous_filled"]),
                     key=lambda r: r["latest_bd_611_pct"])
    fig, ax = plt.subplots(figsize=(7.8,3.3),layout="constrained")
    for i, r in enumerate(changed):
        before, after = r["previous_bd_611_pct"],r["latest_bd_611_pct"]
        ax.plot([before,after],[i,i],color="#81909d",linewidth=2)
        ax.plot(before,i,marker="|",color="#414750",markersize=15)
        ax.plot(after,i,marker="o",markeredgecolor="#115458",
                markerfacecolor="white" if r["latest_filled"] else "#115458",markersize=7)
        ax.text(-.032,i,f"{after:+.5f}",va="center",ha="right",fontsize=9)
    ax.axvline(-.1,color="#a6603b",linestyle="--",linewidth=1)
    ax.axvline(-.08,color="#acb4bc",linestyle=":",linewidth=1)
    ax.set(yticks=range(len(changed)),yticklabels=[r["experiment"] for r in changed],xlim=(-.105,-.03),
           xlabel="BCE BD-rate vs repaired Current (%)")
    ax.set_ylim(len(changed)-.55,-.65)
    ax.spines[["top","right","left"]].set_visible(False)
    ax.tick_params(axis="y",length=0)
    markers=[Line2D([],[],linestyle="none",marker=m,markersize=10 if m=="|" else 6,
                    markeredgecolor=c,markerfacecolor=f,label=t)
             for m,c,f,t in (("|","#414750","#414750","Dec 8 estimate"),("o","#115458","#115458","Dec 9 measured"),
                             ("o","#115458","white","Dec 9 estimate"))]
    ax.legend(handles=markers,loc="lower left",bbox_to_anchor=(0,1),ncol=3,frameon=False)
    fig.savefig(HERE/"bce_changes.png",dpi=150)
    plt.close(fig)


def calculate():
    raw = read_csv(HERE/"rd_points.csv")
    archived = read_csv(PREV/"rd_points.csv")
    ce, rounds = previous_ce(), {r["experiment"]:r["round"] for r in read_csv(PREV/"ce_ranking.csv")}
    new_ce, b_curves = defaultdict(list), defaultdict(list)
    for row in raw:
        (new_ce if row["sequence"] in CE else b_curves)[row["experiment"]].append(row)
    require(not (ce.keys() & new_ce.keys()) and new_ce.keys()==PAIRS.keys(), "Unexpected new CE panel")
    ce.update(new_ce)
    rounds.update({n:"RE3" for n in new_ce})
    pairs = [(n,c) for n,controls in PAIRS.items() for c in controls]
    ce_rates, ranking, direct = ce_results(ce,rounds,detail_rounds=("RE3",),comparisons=pairs)
    prior_ranks = {r["experiment"]:r for r in read_csv(PREV/"ce_ranking.csv")}
    for r in ranking:
        if r["experiment"] in prior_ranks:
            require(all(str(v)==prior_ranks[r["experiment"]][k] for k,v in r.items()),"Historical CE result changed")
    current = {(r["sequence"],int(r["qp"])):r for r in read_csv(PREV/"current_b.csv")}
    allowed = defaultdict(set)
    old_status = {}
    for row in archived:
        if row["class_name"]=="B":
            key = row["experiment"],row["sequence"],int(row["qp"])
            old_status[key] = row["status"]
            if row["status"]=="缺失":
                allowed[key[0]].add(key[1:])
    old_names = list(dict.fromkeys(k[0] for k in old_status))
    require({(r["experiment"],r["sequence"],int(r["qp"])) for r in read_csv(PLAN/"existing_b_pending.csv")} ==
            {k for k,v in old_status.items() if v=="缺失"}, "Previously authorized B positions differ")
    tables, fills, three, outstanding = [], [], [], {}
    change_points = []
    for name, records in b_curves.items():
        previous = name in old_names
        if previous:
            missing = {(r["sequence"],int(r["qp"])) for r in records if r["status"]=="缺失"}
            require(missing <= allowed[name], f"Unauthorized B fill: {name}")
            outstanding[name] = missing
            for r in records:
                s, q = r["sequence"],int(r["qp"])
                if (s,q) in allowed[name]:
                    fields = ("run_id","experiment","sequence","qp","status","server_log_sha256",
                              "test_rate_kbps","test_psnr_y_db","test_psnr_u_db","test_psnr_v_db",
                              "anchor_rate_kbps","anchor_psnr_y_db","anchor_psnr_u_db","anchor_psnr_v_db",
                              "workbook","test_cell","anchor_cell")
                    change_points.append({k:r[k] for k in fields})
        rates, used, diag = estimates(name,records,ce[name],current,measured_only=not previous,
                                      fill_keys=outstanding.get(name))
        tables.extend(rates)
        fills.extend(used)
        three.extend(diag)
    def index(rows):
        return {(r["experiment"],r["scope"],r["curve_or_qp"]):r for r in rows}
    old, latest = index(read_csv(PREV/"b_bce_bdrate.csv")), index(tables)
    summary = []
    for name, records in b_curves.items():
        label = "anchor_fill4" if name in old_names else "measured4"
        group, bce = latest[name,"B",label],latest[name,"BCE",label]
        ce_score = latest[name,"CE","measured4"]["bd_611_pct"]
        summary.append(dict(experiment=name,run_id=records[0]["run_id"],ce_pct=ce_score,
                            b_measured=group["measured_test_points"],b_imputed=group["imputed_test_points"],
                            b_complete_measured_sequences=latest[name,"B","measured4"]["valid_sequences"],
                            status=("实测" if group["measured_test_points"]==20 else "暂估" if label=="anchor_fill4" else "缺点"),
                            **{f"{scope}_{k}":row[k] for scope,row in (("b",group),("bce",bce)) for k in BD},
                            b_required_pct=min(-.04,(-1.2-7*ce_score)/5)))
    return {"ce_bdrate.csv":ce_rates,"ce_ranking.csv":ranking,"ce_direct.csv":direct,
            "b_bce_bdrate.csv":tables,"b_summary.csv":summary,"b_qp27_37.csv":three,
            "previous_18_points.csv":change_points,"b_imputed_points.csv":fills,
            "changes_since_dec8.csv":change_table(old,latest,old_names),
            "b_mask_backtest.csv":backtest(outstanding,b_curves,latest)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--plot",action="store_true",help="render the BCE update figure with Matplotlib")
    args = parser.parse_args()
    tables = calculate()
    for file, rows in tables.items():
        store(HERE/file,csv_text(rows),args.write)
    if args.plot:
        plot_changes(tables["changes_since_dec8.csv"])
    print("Verified 70 CE methods, 10 B methods, QP, previous estimates and the remaining fills.")

"""Reproduce the CE curves, authorized B estimates, measured QP analysis and masking checks."""
import argparse
from collections import defaultdict
from statistics import mean

from verify_sources import HERE, METRICS, csv_text, history, read_csv, require, store
from re1_results import B, BD, CE, QPS, grid_rows, qp_result, scores, sensitivity, sequence_result
from ts_r14_partial_analysis import bd3

MARKET, DRIVE, TERRACE = "MarketPlace","BasketballDrive","BQTerrace"
THREE_22 = {(s,22) for s in (MARKET,DRIVE,TERRACE)}
FILL = {"R13-2":set(),"Fixed-NoPred":set(),"R14-3":THREE_22,"R8-12":{(MARKET,22),(DRIVE,22)},
        "R8-11":THREE_22,"R8-16":THREE_22|{("Cactus",22),(MARKET,27)},
        "R6-4":THREE_22|{(TERRACE,27),(DRIVE,27)}}
GROUPS = {**{s:(s,) for s in B},"B":B,"C":CE[:4],"E":CE[4:],"CE":CE,"BCE":(*B,*CE)}
PAIRS = (("R8-17","R8-1"),("R8-18","R8-16"),("R8-18","R8-17"),("R8-16","R8-1"),
         ("R8-1","R7-1"),("R8-12","R8-1"),("R8-10","R7-1"),("R8-12","R8-10"),("R8-16","R8-15"),
         ("R8-3","R8-1"),("R8-6","R8-3"),("R8-4","R8-1"),("R8-6","R8-4"),("R8-7","R8-8"),
         ("R9-2","R9-1"),("R9-1","R8-12"),("R9-2","R8-16"),("R9-7","R9-3"),("R9-13","R9-3"),
         ("R6-7","R6-6"),("R6-7","R6-5"),("R15-4","R15-3"),("R8-17","R8-11"))


def use_anchor(row):
    require(row["anchor_record_status"]=="pass" and all(row["anchor_"+m] is not None for m in METRICS),
            "A passing, complete reference tuple is required")
    return dict(row,status="anchor_imputed",**{"test_"+m:row["anchor_"+m] for m in METRICS})


def ce_results(curves, rounds, *, detail_rounds=("RE1","RE2"), comparisons=PAIRS):
    rates,summary,pairs = [],[],[]
    for name, records in curves.items():
        run = records[0]["run_id"] if rounds[name]!="prior" else ""
        table = scores(run,name,"CE",records,"measured")
        vals = {(r["scope"],r["qp_or_curve"]):r for r in table}
        values = {s:vals[s,"四点"]["bd_611_pct"] for s in CE}
        require(all(v is not None for v in values.values()), f"Partial CE: {name}")
        full = vals["CE","四点"]
        summary.append(dict(round=rounds[name],run_id=run,experiment=name,measured_points=28,
                            improved_sequences=sum(v<0 for v in values.values()),
                            equal_to_current_points=sum(all(float(r["test_"+m])==float(r["anchor_"+m]) for m in METRICS) for r in records),
                            c_pct=vals["C","四点"]["bd_611_pct"],e_pct=vals["E","四点"]["bd_611_pct"],**{k:full[k] for k in BD},
                            **{f"qp{q}_pct":vals["CE",q]["bd_611_pct"] for q in QPS},**sensitivity(values),
                            leave_two_best_out_pct=mean(sorted(values.values())[2:]),
                            b_required_pct=min(-.04,(-1.2-7*full["bd_611_pct"])/5)))
        if rounds[name] in detail_rounds:
            rates.extend(dict(round=rounds[name],**r) for r in table)
    for name,control in comparisons:
        ref = {(r["sequence"],int(r["qp"])):r for r in curves[control]}
        for r in curves[name]:
            other=ref[r["sequence"],int(r["qp"])]
            require(all(float(r["anchor_"+m])==float(other["anchor_"+m]) for m in METRICS),"Different control anchors")
        grid=grid_rows(curves[name],reference=ref)
        vals={s:sequence_result([grid[s,q] for q in QPS]) for s in CE}
        require(all(r["status"]=="complete" for r in vals.values()),"Incomplete direct comparison")
        w={s:r["bd_611_pct"] for s,r in vals.items()}
        pairs.append(dict(test=name,control=control,improved_sequences=sum(v<0 for v in w.values()),
                          c_pct=mean(w[s] for s in CE[:4]),e_pct=mean(w[s] for s in CE[4:]),
                          **{k:mean(r[k] for r in vals.values()) for k in BD},**w))
    return rates,sorted(summary,key=lambda r:r["bd_611_pct"]),pairs


def estimates(name, records, ce, current, *, fill_keys=None, measured_only=False):
    actual = grid_rows(records)
    missing = {k for k,r in actual.items() if r["status"]=="missing"}
    require(set(actual)==set(current), f"Unexpected B grid: {name}")
    if measured_only:
        require(fill_keys is None,"Measured-only results cannot request imputation")
        fill_keys = set()
    else:
        if fill_keys is None:
            fill_keys = FILL[name]
        require(missing==fill_keys, f"Unexpected B imputation scope: {name}")
    mixed, log = {}, []
    for r in records:
        k = (r["sequence"],int(r["qp"]))
        a = actual[k]
        require(a["anchor_record_status"]==current[k]["run_status"]=="pass" and
                all(a["anchor_"+m]==float(current[k][m]) for m in METRICS),f"Current mismatch: {name}/{k}")
        if k in fill_keys:
            require(r["status"]=="缺失" and all(a["test_"+m] is None for m in METRICS),f"Nonempty missing point: {k}")
            mixed[k]=use_anchor(a)
            log.append(dict(run_id=r["run_id"],experiment=name,sequence=k[0],qp=k[1],raw_status=r["status"],
                            source="B_Current",current_log_sha256=current[k]["log_sha256"],workbook=r["workbook"],
                            empty_test_cell=r["test_cell"],reference_cell=r["anchor_cell"],**{m:a["anchor_"+m] for m in METRICS}))
        else:
            mixed[k]=a
    ce_grid=grid_rows(ce)
    cache = {}
    for s in (*B,*CE):
        base=[(actual if s in B else ce_grid)[s,q] for q in QPS]
        cache[s,"measured4"]=sequence_result(base)
        if not measured_only:
            fill=[(mixed if s in B else ce_grid)[s,q] for q in QPS]
            cache[s,"anchor_fill4"]=sequence_result(fill)
        for q in QPS:
            cache[s,q]=qp_result(base,q)
    result=[]
    for scope,seqs in GROUPS.items():
        labels = ("measured4",*QPS) if measured_only else ("measured4","anchor_fill4",*QPS)
        for label in labels:
            good=[s for s in seqs if cache[s,label]["status"] in ("complete","imputed","calculated")]
            missing_count=sum(s in seqs and (isinstance(label,str) or label==q) for s,q in missing)
            total=len(seqs)*(4 if isinstance(label,str) else 1)
            vals={k:mean(cache[s,label][k] for s in good) if good else None for k in BD}
            result.append(dict(experiment=name,run_id=records[0]["run_id"],scope=scope,curve_or_qp=label,
                               valid_sequences=len(good),planned_sequences=len(seqs),available_sequences="|".join(good),
                               measured_test_points=total-missing_count,imputed_test_points=missing_count if label=="anchor_fill4" else 0,
                               **{k:v if len(good)==len(seqs) else None for k,v in vals.items()},
                               **{"subset_"+k:v if len(good)<len(seqs) else None for k,v in vals.items()}))
    diag=[]
    for s in B:
        vals=None
        if all(actual[s,q]["status"]=="measured" for q in QPS[1:]):
            vals=bd3(*[{q:[actual[s,q][p+m] for m in METRICS] for q in QPS[1:]} for p in ("anchor_","test_")])
        diag.append(dict(experiment=name,scope=s,valid_sequences=int(vals is not None),planned_sequences=1,
                         valid_names=s if vals else "",**dict(zip(BD,vals or [None]*4))))
    good=[r for r in diag if r["valid_sequences"]]
    diag.append(dict(experiment=name,scope="B" if len(good)==5 else "available_B_subset",
                     valid_sequences=len(good),planned_sequences=5,valid_names="|".join(r["scope"] for r in good),
                     **{k:mean(r[k] for r in good) if good else None for k in BD}))
    return result,log,diag


def masking_check(b_curves, results):
    out=[]
    for ctrl in ("R13-2","Fixed-NoPred"):
        grid=grid_rows(b_curves[ctrl])
        actual=next(r for r in results if r["experiment"]==ctrl and r["scope"]=="B" and r["curve_or_qp"]=="measured4")
        for target,mask in FILL.items():
            if not mask:
                continue
            seq=[]
            for s in B:
                rows=[use_anchor(grid[s,q]) if (s,q) in mask else grid[s,q] for q in QPS]
                seq.append(sequence_result(rows)["bd_611_pct"])
            error=mean(seq)-actual["bd_611_pct"]
            out.append(dict(complete_control=ctrl,masked_like=target,hidden_points=len(mask),actual_b_pct=actual["bd_611_pct"],
                            masked_b_pct=mean(seq),masked_minus_actual_b_pp=error,masked_minus_actual_bce_pp=error*5/12))
    return out


def compare_front_runners(b_curves, ce_curves):
    test, control = "R8-11", "R14-3"
    require(FILL[test]==FILL[control],"Direct comparison assumes the same missing positions")
    values={}
    for seqs,data in ((B,b_curves),(CE,ce_curves)):
        left,right=grid_rows(data[test]),grid_rows(data[control])
        for s in seqs:
            points=[]
            for q in QPS:
                t,r=left[s,q],right[s,q]
                if (s,q) in FILL[test]:
                    t,r=use_anchor(t),use_anchor(r)
                require(t["status"]==r["status"] and t["status"] in ("measured","anchor_imputed"),
                        "Unmatched direct comparison endpoint")
                points.append(dict(t,**{"anchor_"+m:r["test_"+m] for m in METRICS}))
            values[s]=sequence_result(points)
    groups={**{s:(s,) for s in (*B,*CE)}, "B":B,"CE":CE,"BCE":(*B,*CE)}
    return [dict(test=test,control=control,scope=scope,matched_qps_filled_on_both_sides=sum(s in members for s,q in FILL[test]),
                 **{k:mean(values[s][k] for s in members) for k in BD}) for scope,members in groups.items()]


def calculate():
    raw=read_csv(HERE/"rd_points.csv")
    curves=history()
    rounds={name:"prior" for name in curves}
    new_ce,b_curves=defaultdict(list),defaultdict(list)
    current={(r["sequence"],int(r["qp"])):r for r in read_csv(HERE/"current_b.csv")}
    for r in raw:
        if r["sequence"] in CE:
            new_ce[r["experiment"]].append(r)
            rounds[r["experiment"]]=r["round"]
        else:
            b_curves[r["experiment"]].append(r)
    require(not (curves.keys() & new_ce.keys()) and set(b_curves)==set(FILL),"Wrong panel")
    curves.update(new_ce)
    ce_rates,ranking,pairs=ce_results(curves,rounds)
    all_rates,points,diag=[],[],[]
    for name,records in b_curves.items():
        rates,log,three=estimates(name,records,curves[name],current)
        all_rates.extend(rates)
        points.extend(log)
        diag.extend(three)
    return {"ce_bdrate.csv":ce_rates,"ce_ranking.csv":ranking,"ce_pairs.csv":pairs,
            "b_bce_bdrate.csv":all_rates,"b_imputed_points.csv":points,"b_qp27_37.csv":diag,
            "imputation_backtest.csv":masking_check(b_curves,all_rates),
            "r8_11_vs_r14_3.csv":compare_front_runners(b_curves,curves)}


def plot_b(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    data={(r["experiment"],r["scope"]):r for r in rows if r["curve_or_qp"]=="anchor_fill4"}
    methods=("R14-3","R8-11","R8-16","R8-12","R6-4","R13-2","Fixed-NoPred")
    cols=(*B,"B")
    values=[[data[n,s]["bd_611_pct"] for s in cols] for n in methods]
    fig,ax=plt.subplots(figsize=(8.9,4.5),layout="constrained")
    cmap=LinearSegmentedColormap.from_list("delta",["#096565","#fafafa","#9f3229"])
    ax.imshow(values,cmap=cmap,vmin=-.55,vmax=.55,aspect="auto")
    ax.set_xticks(range(6),["MarketPlace","RitualDance","Cactus","Basketball\nDrive","BQTerrace","B mean"])
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(methods)),methods)
    ax.tick_params(length=0,pad=5)
    ax.axvline(4.5,color="#666666",lw=1)
    for i,n in enumerate(methods):
        for j,s in enumerate(cols):
            v=values[i][j]
            label=f"{v:+.3f}" + ("*"*data[n,s]["imputed_test_points"] if s!="B" else "")
            ax.text(j,i,label,va="center",ha="center",fontsize=10,color="white" if abs(v)>.36 else "#162326")
    ax.set_title("Class B sequence BD-rate vs repaired Current (%)",pad=12)
    ax.set_xlabel("*  one missing test QP filled with Current     **  two filled     |     negative = saving",labelpad=8)
    fig.savefig(HERE/"b_sequences.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--plot",action="store_true",help="render the Class B sequence figure with Matplotlib")
    args=parser.parse_args()
    tables=calculate()
    for file,rows in tables.items():
        store(HERE/file,csv_text(rows),args.write)
    if args.plot:
        plot_b(tables["b_bce_bdrate.csv"])
    print("Verified CE, B, BCE, individual QPs, imputation list and retrospective masking.")

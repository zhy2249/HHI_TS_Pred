"""Reproduce both rounds' BD tables and direct CE method comparisons from the archived RD tuples."""
import argparse
import csv
from itertools import product
from pathlib import Path
from statistics import mean, median, quantiles
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from ts_results_ledger import BD, CLASSES, METRICS, QPS, csv_text, qp_result, sequence_result

CE = ("BasketballDrill", "BQMall", "PartyScene", "RaceHorsesC", "FourPeople", "Johnny", "KristenAndSara")
B = ("MarketPlace", "RitualDance", "Cactus", "BasketballDrive", "BQTerrace")
PAIRS = (("R8-12", "R13-2"), ("R8-12", "Fixed-NoPred"), ("R14-3", "R8-12"),
         ("R14-3", "R13-2"), ("R14-3", "Fixed-NoPred"), ("R14-13", "R13-2"),
         ("R14-8", "R13-2"), ("R14-9", "R13-2"), ("R14-12", "R14-3"),
         ("R14-13", "R14-12"), ("R14-13", "R14-11"), ("R14-12", "R14-10"),
         ("R14-11", "R14-10"), ("R14-5", "R14-3"), ("R15-13", "R15-14"),
         ("R15-7", "R15-3"), ("R15-18", "R15-17"), ("R15-17", "R15-3"),
         ("R8-9", "R6-3"), ("R8-9", "R7-1"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def store(path, contents, write):
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")
    elif path.read_text(encoding="utf-8") != contents:
        raise ValueError(f"Archive differs: {path.name}")


def grid_rows(records, reference=None):
    rows = {}
    for source in records:
        seq, qp = source["sequence"], int(source["qp"])
        actual = source["status"]
        if actual not in ("pass", "缺失"):
            raise ValueError(f"Unexpected source status {actual}")
        row = dict(qp=qp, status="measured" if actual == "pass" else "missing", test_record_status=actual)
        for prefix in ("test_", "anchor_"):
            other = reference is not None and prefix == "anchor_"
            src = reference[seq, qp] if other else source
            pick = "test_" if other else prefix
            for k in METRICS:
                val = src[pick + k]
                row[prefix+k] = float(val) if val not in ("", None) else None
            if prefix == "anchor_":
                row["anchor_record_status"] = src["status"] if other else src.get("anchor_status", "pass")
        if (seq, qp) in rows:
            raise ValueError(f"Duplicate point {seq}/{qp}")
        rows[seq, qp] = row
    return rows


def calculate(name, scope, records):
    sequences = CE if scope == "CE" else B
    grid = grid_rows(records)
    if set(grid) != set(product(sequences, QPS)):
        raise ValueError(f"Unexpected grid {name}")
    scores, out = {}, []
    for seq in sequences:
        points = [grid[seq, q] for q in QPS]
        for q in ("四点", *QPS):
            result = sequence_result(points) if q == "四点" else qp_result(points, q)
            valid = result["status"] in ("complete", "calculated")
            scores[seq, q] = [result[k] for k in BD] if valid else None
            reason = "可计算" if valid else result["calculation_error"] or result["status"]
            out.append(dict(experiment=name, class_name=CLASSES[seq], scope=seq, qp_or_curve=q,
                            valid_sequences=int(valid), expected_sequences=1, status=reason,
                            **dict(zip(BD, scores[seq,q] or [None]*4)), valid_sequence_names=seq if valid else ""))
    for group in (("C", "E", "CE") if scope == "CE" else ("B",)):
        members = [s for s in sequences if CLASSES[s] in group]
        for q in ("四点", *QPS):
            valid = [s for s in members if scores[s, q] is not None]
            complete = len(valid) == len(members)
            values = [mean(scores[s, q][i] for s in valid) for i in range(4)] if complete else [None]*4
            out.append(dict(experiment=name, class_name=group, scope=group, qp_or_curve=q,
                            valid_sequences=len(valid), expected_sequences=len(members),
                            status="可计算" if complete else "有效序列不足", **dict(zip(BD, values)),
                            valid_sequence_names=";".join(valid)))
    return out


def sensitivity(values):
    if set(values) != set(CE):
        return dict.fromkeys(("median_pct", "loo_low_pct", "loo_high_pct", "p025_pct", "p975_pct"))
    by_class = [[values[s] for s in CE if CLASSES[s] == g] for g in ("C", "E")]
    totals = [[sum(v) for v in product(x, repeat=len(x))] for x in by_class]
    pct = quantiles([(c+e)/7 for c,e in product(*totals)], n=40, method="inclusive")
    loo = [mean(values[t] for t in CE if t != s) for s in CE]
    return dict(median_pct=median(values.values()), loo_low_pct=min(loo), loo_high_pct=max(loo),
                p025_pct=pct[0], p975_pct=pct[-1])


def summarize():
    overview, curves, common_ref = [], {}, {}
    for panel in ("bugfix20", "next10"):
        records = read_csv(HERE / panel / "rd_points.csv")
        rates = read_csv(HERE / panel / "bdrate.csv")
        if len({(r["experiment"], r["scope"], r["qp_or_curve"]) for r in rates}) != len(rates):
            raise ValueError("Duplicate BD rows")
        archive = {(r["experiment"],r["scope"],r["qp_or_curve"]):r for r in rates}
        for name in dict.fromkeys(r["experiment"] for r in records):
            points = [r for r in records if r["experiment"] == name]
            scope = "B" if points[0]["class_name"] == "B" else "CE"
            table = calculate(name, scope, points)
            result = {(r["scope"], r["qp_or_curve"]): r for r in table}
            for row in table:
                saved = archive.pop((name, row["scope"], str(row["qp_or_curve"])))
                for k,v in row.items():
                    if k in BD and v is not None:
                        if abs(float(saved[k])-v) > 1e-9:
                            raise ValueError(f"{name}: BD mismatch")
                    elif saved[k] != ("" if v is None else str(v)):
                        raise ValueError(f"{name}: coverage mismatch {k} {saved[k]} vs {v}")
            seqs = CE if scope == "CE" else B
            complete = {s: result[s,"四点"]["bd_611_pct"] for s in seqs if result[s,"四点"]["valid_sequences"]}
            full = result[scope,"四点"]
            ce = full["bd_611_pct"] if scope == "CE" else None
            item = dict(panel=panel, experiment=name, scope=scope, points=sum(r["status"]=="pass" for r in points),
                        planned_points=len(points), curves=len(complete), improved_curves=sum(v < -1e-10 for v in complete.values()),
                        **{c.lower()+"_pct": result.get((c,"四点"),{}).get("bd_611_pct") for c in ("C","E")},
                        **{k:full[k] for k in BD}, **{f"q{q}_pct":result[scope,q]["bd_611_pct"] for q in QPS},
                        **sensitivity(complete), required_b_pct=min(-.04,(-1.2-7*ce)/5) if ce is not None else None)
            for k in ("enc_seconds","dec_seconds"):
                item[k.split("_")[0]+"_ratio_pct"] = (100*sum(float(r["test_"+k]) for r in points)
                    / sum(float(r["anchor_"+k]) for r in points)) if full["status"]=="可计算" else None
            overview.append(item)
            if scope == "CE":
                if name in curves:
                    raise ValueError(f"Duplicate CE method {name}")
                curves[name] = points
                for r in points:
                    key = (r["sequence"], int(r["qp"]))
                    anchor = tuple(float(r["anchor_"+m]) for m in METRICS)
                    if common_ref.setdefault(key, anchor) != anchor:
                        raise ValueError(f"Different CE anchor {panel}/{name}/{key}")
        if archive:
            raise ValueError(f"Unconsumed BD rows in {panel}")
    pairs = []
    for name, base in PAIRS:
        ref = {(r["sequence"], int(r["qp"])):r for r in curves[base]}
        pts = grid_rows(curves[name], reference=ref)
        scores = {}
        for seq in CE:
            res = sequence_result([pts[seq, q] for q in QPS])
            if res["status"]=="complete":
                scores[seq] = res
        valid = [r for r in pts.values() if r["status"]=="measured" and r["anchor_record_status"]=="pass"]
        equal = sum(all(r["test_"+k]==r["anchor_"+k] for k in METRICS) for r in valid)
        by_seq = {s:r["bd_611_pct"] for s,r in scores.items()}
        item = dict(test=name, reference=base, common_points=len(valid), equal_rd_points=equal,
                    complete_curves=len(scores), improved_curves=sum(v < -1e-10 for v in by_seq.values()))
        matched = []
        node_info = "node_group" in curves[name][0] and "node_group" in curves[base][0]
        if node_info:
            for r in curves[name]:
                other = ref[r["sequence"], int(r["qp"])]
                if r["status"]==other["status"]=="pass" and r["node_group"] and r["node_group"]==other["node_group"]:
                    matched.append((float(r["test_enc_seconds"]),float(other["test_enc_seconds"])))
        item["same_node_points"] = len(matched) if node_info else None
        item["same_node_enc_ratio_pct"] = 100*sum(t for t,_ in matched)/sum(a for _,a in matched) if matched else None
        for c in ("C","E","CE"):
            members = [s for s in CE if CLASSES[s] in c]
            item[c.lower()+"_pct"] = mean(by_seq[s] for s in members) if all(s in scores for s in members) else None
        for k in BD[:3]:
            item[k] = mean(r[k] for r in scores.values()) if len(scores)==7 else None
        pairs.append(dict(**item, **sensitivity(by_seq), **{s:by_seq.get(s) for s in CE}))
    return {"overview.csv":csv_text(overview), "paired_methods.csv":csv_text(pairs)}


def plot_sequences():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    rows = [r for panel in ("bugfix20", "next10") for r in read_csv(HERE/panel/"bdrate.csv")
            if r["scope"] in CE and r["qp_or_curve"]=="四点" and r["bd_611_pct"]]
    data = {(r["experiment"], r["scope"]): float(r["bd_611_pct"]) for r in rows}
    methods = ("R14-3", "R8-12", "R13-2", "R14-13", "R15-17", "Fixed-NoPred")
    values = [[data[m,s] for s in CE] for m in methods]
    palette = LinearSegmentedColormap.from_list("bd", ["#065b68", "#f9f9f6", "#aa431e"])
    fig, ax = plt.subplots(figsize=(10.3, 4.1), layout="constrained")
    img = ax.imshow(values, cmap=palette, vmin=-0.45, vmax=0.45, aspect="auto")
    labels = ("Basketball\nDrill", "BQ Mall", "Party\nScene", "Race\nHorses C",
              "Four\nPeople", "Johnny", "Kristen\nand Sara")
    ax.set_xticks(range(len(CE)), labels=labels)
    ax.set_yticks(range(len(methods)), labels=methods)
    ax.tick_params(length=0, pad=6)
    ax.axvline(3.5, color="#36454a", lw=1.4)
    for i, line in enumerate(values):
        for j, value in enumerate(line):
            ax.text(j, i, f"{value:+.3f}", ha="center", va="center",
                    color="white" if abs(value)>.27 else "#172b31")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title("Per-sequence BD-rate against repaired Current · LB", loc="left", pad=12, weight="bold")
    fig.colorbar(img, ax=ax, shrink=.9, label="Y:U:V 6:1:1 BD-rate (%)")
    fig.savefig(HERE/"ce_leaders_by_sequence.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the two derived comparison tables")
    parser.add_argument("--plot", action="store_true", help="regenerate the sequence figure (requires Matplotlib)")
    args = parser.parse_args()
    for filename, contents in summarize().items():
        store(HERE / filename, contents, args.write)
    if args.plot:
        plot_sequences()
    print("Verified both panels' BD values, coverage, CE references and paired comparisons.")

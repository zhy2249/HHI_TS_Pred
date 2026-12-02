#!/usr/bin/env python3
"""Collect the current PSS LB CE charts without starting an encoder or scheduler."""
import csv
import hashlib
import io
import math
import os
import statistics
import struct
import sys
import tempfile
import zipfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from bugfix20 import panel, settings
from pss_report_workbook import FIELDS, Template, write_summary
from ts_results_ledger import BD, CLASSES, METRICS, qp_result, sequence_result

KEYS = {f"{seq}.Q{qp}.ecm.lb": (seq, qp) for seq in panel.SEQUENCES for qp in panel.QPS}
# Keys plus four binary64 RD values in the 28 pass rows of panel.ANCHOR, without timings.
FIXED_RD_SHA256 = "9bc040c36f515e5cd49761b53cb6dce2c3b001241a6d70874e7343bdfa4acbe6"
BD_TITLES = ("Y BD-rate (%)", "U BD-rate (%)", "V BD-rate (%)", "YUV 6:1:1 BD-rate (%)")
EMPTY = (None,) * (len(FIELDS) - 1)
SUMMARY = "汇总.xlsx"


def number(value):
    if value is None or not str(value).strip():
        return None
    try:
        n = float(value)
        if math.isfinite(n):
            return n
    except ValueError:
        pass
    return str(value).strip()


@dataclass
class Point:
    values: tuple = EMPTY
    status: str = "缺失"

    @classmethod
    def parse(cls, fields):
        fields = tuple(fields) + EMPTY
        values = tuple(number(v) for v in fields[:8]) + tuple(str(v).strip() if v else None for v in fields[8:10])
        error = (values[8] or "").lower()
        if error == "pass":
            status = "pass" if all(isinstance(v, float) and v > 0 for v in values[:4]) else "无效RD"
        else:
            status = "失败" if error else "待确认" if any(v is not None for v in values) else "缺失"
        return cls(values, status)

    def test_values(self):
        if self.status == "pass":
            return self.values
        # A template formula may consume B:E regardless of ErrorInfo. Keep the raw fields
        # in the combined point sheet and retain any time/memory/status in the Test copy.
        status = "invalid RD (CSV: pass)" if self.status == "无效RD" else self.values[8]
        return (None,) * 4 + self.values[4:8] + (status, self.values[9])


def read_chart(path):
    points = {k: Point() for k in KEYS}
    if not path.is_file():
        return points, ""
    for _ in range(3):
        before = path.stat()
        data = path.read_bytes()
        after = path.stat()
        if os.path.samestat(before, after) and before.st_mtime_ns == after.st_mtime_ns and before.st_size == len(data) == after.st_size:
            break
    else:
        raise ValueError(f"{path}: CSV is being rewritten; rerun the report")
    seen = set()
    header = False
    for line, row in enumerate(csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True), 1):
        if not row:
            continue
        key = row[0].strip().replace(".*.", ".ecm.")
        if key == "Sequence":
            if tuple(c.strip() for c in row[:len(FIELDS)]) != FIELDS:
                raise ValueError(f"{path}:{line}: unexpected AJ column order")
            header = True
        if key not in points:
            continue
        if key in seen:
            raise ValueError(f"{path}:{line}: duplicate measurement key {key}")
        seen.add(key)
        points[key] = Point.parse(row[1:])
    if not seen and not header:
        raise ValueError(f"{path}: no AJ header or LB CE keys; rerun after the chart is written")
    return points, hashlib.sha256(data).hexdigest()


def reference_digest(reference):
    h = hashlib.sha256()
    for key in sorted(KEYS, key=KEYS.get):
        point = reference[key]
        if point.status != "pass":
            return ""
        h.update(key.encode() + b"\0" + struct.pack(">4d", *point.values[:4]))
    return h.hexdigest()


def timing_ratio(points, reference, index):
    times = [(points[k].values[index], reference[k].values[index]) for k in KEYS]
    if not all(isinstance(v, float) and v > 0 for pair in times for v in pair):
        return None
    return 100 * sum(t for t, _ in times) / sum(a for _, a in times)


def bd_rows(name, points, reference, ref_label, table):
    groups = {group: [seq for seq in panel.SEQUENCES if CLASSES[seq] in group] for group in ("C", "E", "CE")}
    scores = {}
    for seq in panel.SEQUENCES:
        curve = []
        for qp in panel.QPS:
            key = f"{seq}.Q{qp}.ecm.lb"
            test, anchor = points[key], reference[key]
            row = dict(qp=qp, status="measured" if test.status == "pass" else "missing",
                       test_record_status=test.status, anchor_record_status=anchor.status)
            for prefix, point in (("test", test), ("anchor", anchor)):
                row.update({prefix + "_" + metric: value for metric, value in zip(METRICS, point.values[:4])})
            curve.append(row)
        for qp in (None, *panel.QPS):
            values = ()
            result = sequence_result(curve) if qp is None else qp_result(curve, qp)
            reason = result["calculation_error"] or result["status"]
            if result["status"] in ("complete", "calculated"):
                values = tuple(result[c] for c in BD)
                reason = "可计算"
            scores[seq, qp] = values
            table.append((name, CLASSES[seq], seq, qp or "四点", int(bool(values)), 1, reason,
                          *(values or (None,) * 4), ref_label))
    for group, sequences in groups.items():
        for qp in (None, *panel.QPS):
            valid = [scores[seq, qp] for seq in sequences if scores[seq, qp]]
            values = tuple(map(statistics.mean, zip(*valid))) if len(valid) == len(sequences) else ()
            scores[group, qp] = values
            reason = "可计算" if values else "有效序列不足"
            table.append((name, group, group, qp or "四点", len(valid), len(sequences), reason,
                          *(values or (None,) * 4), ref_label))
    return [scores[g, None][-1] if scores[g, None] else None for g in ("C", "E")], scores["CE", None] or (None,) * 4


def collect(template_path, runs, modes=panel.MODES):
    if not runs.is_dir():
        raise ValueError(f"cannot find the experiment results directory: {runs}")
    template = Template(template_path, KEYS)
    reference = {key: Point.parse(fields) for key, fields in template.reference.items()}
    ref_hash = reference_digest(reference)
    anchor_ok = ref_hash == FIXED_RD_SHA256
    ref_label = "修复版 Current（28个RD点匹配）" if anchor_ok else "仅对模板 Reference（与修复版不匹配或不完整）"
    output = runs / "reports"
    output.mkdir(exist_ok=True)
    sheets = {
        "总览": [("实验", "状态", "pass点", "计划点", "缺失或待确认", "失败点", "无效RD点", "C 6:1:1 (%)", "E 6:1:1 (%)",
                *BD_TITLES, "CE 编码总时间比 (%)", "CE 解码总时间比 (%)", "工作簿", "结果来源", "模式定位", "CSV SHA256", "Reference")],
        "BD-rate": [("实验", "类别", "范围或序列", "QP分析", "有效序列数", "应有序列数", "状态", *BD_TITLES, "Reference")],
        "逐点结果": [("实验", "类别", "序列", "QP", "状态", *FIELDS, *("Reference " + h for h in FIELDS[1:]))],
        "口径": [("项目", "说明"), ("配置", "LB 半帧，Class C 四条、E 三条，QP 22/27/32/37。"),
               ("整体 BD-rate", "PCHIP 公共质量区间；每条序列先算 Y/U/V BD-rate，再按 6:1:1 加权。类别按序列等权。"),
               ("QP分析", "每次只替换该 QP 的实测 RD 元组，其余三个 QP 使用 Reference。缺点留空。"),
               ("时间比", "28 个通过点的测试秒数之和 / 相同点的参考秒数之和 × 100。硬件和计时条件由运行方核对。"),
               ("进度", "pass 且总码率及三分量 PSNR 有效计为完成。失败或待确认点保留在逐点结果。"),
               ("模板", template_path.name), ("模板 SHA256", template.sha256), ("参考核验", ref_label),
               ("Reference RD SHA256", ref_hash), ("修复版预期 RD SHA256", FIXED_RD_SHA256),
               ("修复版原始 anchor CSV SHA256", panel.ANCHOR)]}
    published = []
    with panel.lock(runs / ".locks" / "report"), tempfile.TemporaryDirectory(dir=output) as tmp:
        stage = Path(tmp)
        for name in modes:
            path = runs / name / "AJ2017_2.csv"
            plan = path.with_name("plan.json")
            has_plan = plan.is_file()
            if has_plan:
                identity = panel.read_json(plan)["identity"]
                if identity.get("method") != name or identity.get("mode") != modes[name]:
                    raise ValueError(f"{plan}: method/mode does not match directory {name}")
            points, source_hash = read_chart(path)
            counts = Counter(p.status for p in points.values())
            done = counts["pass"] == len(KEYS)
            filename = name + ("" if done else "_未完成") + ".xlsm"
            template.write(stage / filename, {k: p.test_values() for k, p in points.items()})
            classes, ce = bd_rows(name, points, reference, ref_label, sheets["BD-rate"])
            valid_times = done and all(v.status == "pass" for v in reference.values())
            times = [timing_ratio(points, reference, i) if valid_times else None for i in (4, 5)]
            status = "完整" if done else "未完成" if source_hash else "无CSV"
            sheets["总览"].append((name, status, counts["pass"], len(KEYS), counts["缺失"] + counts["待确认"],
                  counts["失败"], counts["无效RD"], *classes, *ce, *times, filename, str(path.relative_to(runs)),
                  "目录及计划匹配" if has_plan else "按目录", source_hash, ref_label))
            for key, (seq, qp) in KEYS.items():
                point = points[key]
                sheets["逐点结果"].append((name, CLASSES[seq], seq, qp, point.status, key, *point.values, *reference[key].values))
            published.append((filename, name + ("_未完成" if done else "") + ".xlsm"))
        write_summary(stage / SUMMARY, sheets)
        for filename, _ in published:
            os.replace(stage / filename, output / filename)
        os.replace(stage / SUMMARY, output / SUMMARY)
        for _, superseded in published:
            (output / superseded).unlink(missing_ok=True)
    for (filename, _), row in zip(published, sheets["总览"][1:]):
        print(f"{row[0]}: {row[2]}/{row[3]}  {filename}")
    print(f"Reference: {ref_label}\n{output / SUMMARY}")
    return output


def main():
    if len(sys.argv) != 1:
        sys.exit("Run the report without arguments.")
    try:
        collect(settings.HERE.parent / "JVET-hhi.xlsm", settings.RUNS)
    except (OSError, ValueError, KeyError, csv.Error, zipfile.BadZipFile) as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()

# TS-RE2：2026-12-04收益核验与10 CE＋3 B计划

[主报告](../../TS_Predictor_RE2_Analysis_and_Plan_20261204.md) · [唯一执行表](catalog.csv) · [脚本交接](script_handoff.txt)

固定数据HEAD为`c7ac9afb53053f97cea80a884ef19609c63b78b7`。默认新增340个方法点，既有336个未回点分别续收。此包仅设计和独立复算，未修改codec、未提交编码。全体派生分析不使用日志计时。

| 文件 | 用途 |
|---|---|
| catalog.csv、selected_ce.csv、selected_b.csv | 10个现成CE方法、3个新B；完整宏、runtime、复杂度警示及B门槛 |
| ce_method_summary.csv、ce_sequence_bdrate.csv | 50个计划方法的39完整/1部分/10未回状态；278条真实四点曲线 |
| direct_pair_summary.csv、direct_pair_sequences.csv | 32个直接重积分对照；31个完整、1个五序列子集 |
| b_method_summary.csv、b_sequence_bdrate.csv、b_anchor_provenance.csv | 真实完整子集、三点诊断、旧授权暂估及独立Current回调分开 |
| old_new_complete_ce.csv | 35个真实完整跨版本配对，不能作为独立重复试验 |
| existing_pending.csv | 288 CE＋46 B方法点＋2 B参考点，均为既有回执续收 |
| remaining_18_candidates.csv | 原结构筛选28中排除新10后留下的现成候选，不默认执行 |
| complexity_review.md、complexity_selected.csv | 源码结构审计；局部CI/CF上界与Writer/回放路径 |
| audit.py、sources.json | 独立SciPy PCHIP复算，冻结输入Git blob/SHA256；不编码、不改源数据 |
| verify_plan.py、plan_validation.json | 新10与已排50去重、宏/runtime、340新点及B目标条件核验 |
| numerical_validation.json、summary.json | 数值核验与本轮完成度、任务数量 |

复算需Python、NumPy、pandas、SciPy。从仓库根目录执行，输出写入临时分析目录：

```bash
python3 -B docs/experiments/results/ts_re2_design/audit.py --out runs/ts_re2_audit
python3 -B docs/experiments/results/ts_re2_design/verify_plan.py
```

脚本验证所有固定输入摘要；上游原始表若更新，应读取该报告冻结提交中的版本再复算，而非静默把新旧快照混合。数字缺失不填，报告中的17+3结果仅复核既有估算输入，不新增估值。全量原始RD继续引用原已归档目录，不额外复制工作簿或视频。

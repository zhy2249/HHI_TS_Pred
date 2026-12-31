# TQ1 数学与历史轨迹复核

先读同包 TQ1.pdf。这里包含证明、数学穷举、按帧汇总和重算入口，没有编解码源码、原始轨迹或媒体。可在临时目录解压后进入 verify 目录执行。脚本自身在新的临时目录工作。

核验环境为 Python 3.10、NumPy 2.2.6、Lean 4.36.0，Lean 使用 Std。不同浮点库可能造成末位舍入差异。脚本按交付环境生成的 CSV 字节核对，数值口径以报告为准。使用正常 Python 模式，保留断言。

~~~bash
python3 run_check.py
~~~

若只核验数学枚举和条件拟合，可执行以下命令。此命令跳过机器证明。

~~~bash
python3 run_check.py --no-lean
~~~

有相应本地存档时可独立复核提取过程。三个参数均为只读。E11 根目录应有 cases.csv 及 spectrum/trace，E10.4 的 quad/trace 中各帧 events 保留到 trace 原始目录的软链接与 receipt.json。

~~~bash
W="$HOME/.codex/worktrees"
python3 run_check.py --archives \
  "$W/atg-e11/HHI_TS_pred/runs/atg_e11_20261218" \
  "$W/atg-e104/HHI_TS_pred/runs/atg_e104_20261218/quad/trace" \
  "$W/atg-e11/HHI_TS_pred/scripts/atg_e11/E11Spectrum.h"
~~~

- TQ1.lean 形式化范围见报告第 9 节。verify.py、connected.py 和 probe.py 负责状态表交叉验证、矩阵秩和连通性穷举。
- diagnose.py 校验历史观测及输入登记指纹、逐帧对齐两个记录，按连续的常规位置前向检查。pairs.py 处理同奇偶交换，bridge.py 处理相隔两步的异值交换和组外模板。
- cell.py 统计直流前五位置，extend.py 固定已拟合的主位置斜率做可用性计数。contrast.py 从 sums.csv 重新拟合并核验斜率和对数费用。counts.py 重算按条件分组的总数。脚本不会读出任何未提供的像素。
- data 中所有输入均是按帧及类别聚合的统计或档案指纹。并非闭环码率实验数据。没有原始存档时只能重算条件对比和数学结论，不能重新提取原始事件。
- 重新排版可用 render.py，另需 pypandoc_binary、Typst 的 Python 包、PyMuPDF、Noto Sans CJK SC 字体。参数依次为报告 Markdown 目录和输出 PDF 路径。

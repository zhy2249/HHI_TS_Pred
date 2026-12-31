# TQ8　可恢复表示自由度

本包是纯数学与历史数值分析。没有新编解码、码流重写或时间测量。主报告为 TQ8.pdf。所有节省均为相对分母的等效百分比，正值为好，不代表 BD-rate。

## 独立复核

在解压后的 TQ8 目录运行，使用 Python 3.10+ 和 NumPy。完整检查约需几百 MB 空间，按窗口处理。默认会校验包内摘要。

~~~bash
python3 verify.py
~~~

只想检查六个短窗、离散证明辅助例和表格时可以用 python3 verify.py --short。数值文件 evidence.npz 存六窗压紧的变换域向量、原字级、末位、尺度、标签和部分共同规则的充分统计量。cosine.npz 存长窗选入子集的数值投影和同一套字段。没有原视频、重建图像或码流。

程序复算六个窗口的 P2、B2、P4 及按门限保留的费用，对四个 H 组、四个 U 组读出方案的表内最优和跨片名规则重新定价。另对 26 个较长窗口的 234 行空间对照重新计算，检查与逐点表及各范围平均值一致。不能由这些充分统计量反向证明原始 HHI 采集器或视频全部计算正确。

## 形式证明

使用安装了 Lean 4.36.0 的环境。两份源文件只引用 Std。proofs.log 是归档输出，重新运行以下命令可独立核验。

~~~bash
bash proofs.sh
~~~

TQ8.lean 覆盖掩码、价格、条件选择等命题。Shape.lean 覆盖任意槽汇合、符号和位置比较、差模修正及门限。每份文件末尾逐条输出公理依赖。整数命题可以在清除正公共分母后用于有理数情形。未形式化面积归一、视频数据、整套动态规划程序或实际编码收益。

## 文件用途和研究档案

tables/README.md 给出列名和范围。报告原文的相对链接指向 HHI_TS_pred 的 docs/experiments 目录。scope.md 和 lock.md 记录阶段边界与冻结点。fit.npz 为按 TQ7 旧数据拟合的两个方向的实数解与分类统计。

lab 中完整研究脚本还允许在具备原始私有轨迹的机器上重作诊断。records.py 中的 Q、J、D 分别指向先导路径保留、TQ4、TQ7 原始归档，可用同名环境变量指定。请在材料的独立副本中运行。只读历史输入，表格写在本地副本。依次为 records.py、cuts.py、compensation.py、checkprices.py、shared.py、pairs.py、geometry.py、test_geometry.py、frozen.py、envelope.py fit、adaptive.py、phase8.py pilot、phase8.py、envelope.py、stress.py、long8.py、audit.py、robust.py、aggregate.py、reduce.py、archive.py、long_certificate.py。前期输入表及历史数据不在包内，重建入口不能在没有这些记录的环境代替独立复核。参数 fit 与 pilot 只用于筛选。所有模块只处理数值，不会调用编解码器。

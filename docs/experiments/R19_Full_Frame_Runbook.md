# R19 全帧测试交接

候选为 **R19，掩码 5**。编码器共享一次原始 TS-RDOQ 结果，尝试原幅度计价和计入右、下邻居的幅度映射计价；只在真实 J 同时胜过原 TS 和之前最佳变换时提交新系数。两端使用原来的 Current 比特流语法。本包两组共用同一份修复 Current 解码器。算法提交为 `341b7e8302bb4b53d96b0aa27e435c071ef990eb`。修复基线归档为 `HHI_baseline_fixed_2@57cff82d05657681e6ea644447fcb8a72bef791d`。程序的 SHA256 位于 `bin/ts_r19_full/release.json`。

## 测试口径

默认使用项目 LBeu、Class C 和 E，QP22/27/32/37，零起点。BasketballDrill、BQMall、PartyScene、RaceHorsesC、FourPeople、Johnny、KristenAndSara 分别编码 500、600、500、300、600、600、600 帧。Current 和 R19 分别 28 点，共 56 点、29,600 幅编码图像。两组在本轮重测。原来的半帧数据有不同的帧数。全帧工具逐项核对输入长度、完整文件 SHA256、配置、编解码程序和原生启动行。

完整性要求为所有预定 POC 都有编码 MD5 和一致的解码 MD5。先在每个序列、每个分量的公共质量区间计算 BD-Rate，再计算 (6×Y+U+V)/8。七序列等权报告均值，同时保留每个工作点、逐序列结果和单 QP 替换诊断。时间用总编码 CPU 秒之比；解码先取同一点重复解码 CPU 秒的均值，再在匹配点上累计。缺点、失败与无有效交集的曲线在报表中标明。

## 站点运行

将压缩包解包，进入其中的 `HHI_R19`。首次部署时保留包内的 `scripts`、`bin/ts_r19_full`、`source_snapshot`、`qualification` 与校验清单。已有部署只需把本轮的新入口、`scripts/ts_r19` 和 `bin/ts_r19_full` 放在独立目录，确认共享脚本与包内清单一致。如果现有工程正在开展其它方向的修改，直接在新解包目录运行，`--site` 指向已有站点模板。

标准布局为同级的 `zhy_HHI/` 与 `zhy/`。在 `zhy_HHI/HHI/` 下，脚本默认读取 `scripts/test_europe_5x/`，程序在 `bin/ts_r19_full/<角色>/`，运行回执与结果在 `zhy/ts_r19_full/`。站点继续使用已有 PSS Simulator、Slurm 和共享 YUV。每个点按站点配置编码 1 遍、解码 10 遍。脚本从模板继承队列和资源设置，复制到本轮隔离目录后将帧数设置为上述完整长度，验证 Simulator 生成的实际命令。已有站点的公共编码 cfg 和逐序列 cfg 优先使用，缺少的逐序列 cfg 从包内补齐，两个角色使用完全相同的配置副本。

先预检。已有上述标准布局时无需传路径；独立解包时将此处的路径换为本站真实目录。

```bash
python3 scripts/run_ts_r19_full.py --dry-run --site /path/to/zhy_HHI/HHI/scripts/test_europe_5x --input-dir /path/to/videos
```

预检结果在输出根的 `preflight/` 内，Simulator 仅生成脚本。正式运行从同一解包目录执行。

```bash
python3 scripts/run_ts_r19_full.py --site /path/to/zhy_HHI/HHI/scripts/test_europe_5x --input-dir /path/to/videos
python3 scripts/summarize_ts_r19_full.py
```

标准配置也可直接运行 `python3 scripts/run_ts_r19_full.py`。程序先验证已有二进制，再将 Current/LBeu1 和 R19/LBeu2 依次送入站点队列。已接受的点保留提交回执。再次运行可补未提交点。明确需要重试终态失败点时使用 `--retry-failed`，它会核对 squeue/sacct，归档对应日志、码流和旧回执，待该通道离开队列后单独重置相应原生状态。若先前提交处于不明状态，会报告点名和回执位置。

## 本地或单次分配的计算节点

此入口使用同一矩阵与配置文件中的完整帧数，每点原生解码一次。可把下面的并发数改为分配到的核数。两种后端的解码重复次数字段会写入报表。

```bash
python3 scripts/run_ts_r19_full.py --backend local --dry-run --input-dir /path/to/videos --out /path/to/r19_results
python3 scripts/run_ts_r19_full.py --backend local --jobs 4 --input-dir /path/to/videos --out /path/to/r19_results
python3 scripts/summarize_ts_r19_full.py --out /path/to/r19_results
```

普通执行在两臂完成后自动写表，站点执行在最后一个有效原生结果返回后自动刷新，也可单独刷新。归还 `reports/`、`run.json` 和两组计划、原始汇总与回执。保留码流和日志以便逐帧核验。主要文件为 `reports/汇总.xlsx`、`points.csv`、`bdrate.csv`、`qp_bdrate.csv`、`coverage.json`、`Current.xlsm` 和 `R19.xlsm`。R19 的 JVET 工作簿用本轮 Current 写入 Reference，R19 写入 Test。

## 开关和离线复编

包中 Linux x86-64 编码器采用 Release 构建，`JVET_BJUT_TS_FIXED_PREDICTOR=1`，测试程序另有 `JVET_BJUT_TS_R19_MASK=5`。源码中本轮默认值为 0。正式测试的 R19 编码启动标识应为

```text
TS R19 version=owner-lattice-v1 mask=5 compiled=5 role=apply stats=0 syntax=current signal-bits=0
```

同一测试编码器以 `TS_R19_MASK=0` 关闭；`TS_R19_SHADOW=1` 启用只提交 Current 的观察，配合 `TS_R19_TRACE=1` 可输出有界 Lean 重放样本。全帧入口显式选择 apply 并关闭统计。正式参考是包中单独固定的 Current 程序。

需要在兼容主机上重新编译候选时，加上 `--rebuild` 即从包内源快照构建、测试并使用新的程序目录。也可只构建，稍后向运行入口传 `--programs /path/to/new_programs`。

```bash
python3 scripts/ts_r19/rebuild.py --output /path/to/new_programs --jobs 4
```

`source_snapshot/R19_source.tar.gz` 含冻结的 CMake、C++、模型和原生测试构建输入，可离线使用。编译器、CMake 和 Make 等系统工具由主机提供。另附 `R19_delta.patch`，对应编解码源码基点 `d751281ccd0be522139075b43005f03fc07d824d`。程序目录、原始配置与运行目录有各自的指纹，复编产物使用新的结果目录。

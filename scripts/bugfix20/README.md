# 修复版 Current 的 20 组 LB CE 实验（非专家版）

从源码仓库根目录进入 `scripts/bugfix20`。Linux 编译机需要 Git、Python 3.8+、CMake 3.17+、C/C++ 编译器、Make 和 tar。可用 ccache 时构建脚本会自动复用。选择和历史证据见[实验设计](https://github.com/zhy2249/HHI_TS_Pred/blob/codex/ts-predictor-bugfix-anchor/docs/experiments/TS_Predictor_Bugfix20_LB_CE.md)。

当前清单标识为 **`nonexpert-v2`**。`status.sh` 首行显示该标识，构建、预检和提交入口会列出所选方法。

| 批次 | 按提交顺序排列的方法 |
|---|---|
| 1 | R3-1、R6-2、R3-2、Fixed-NoPred、R13-1 |
| 2 | Fixed-Directional、R2-2、R6-3、R6-5、R13-2 |
| 3 | R7-1、R7-2、R8-12、R9-3、R14-9 |
| 4 | R14-10、R15-2、R15-3、R15-17、R15-14 |

## 编译和搬运

在有修复版仓库的编译机上运行，选择与计算节点兼容的 Linux 工具链。编译并行度在 `settings.py` 的 `BUILD_JOBS`，默认 4。

```bash
./build_all.sh
./pack_server.sh
```

产物是 `programs/<实验编号>/{EncoderApp,DecoderApp,parcat,manifest.json}`。将 `dist/bugfix20-nonexpert-v2-897eb689-server.tar.gz` 上传到模板的上一级目录。归档按本版清单收录程序、提交脚本和八份编码配置。服务器使用站点的 Simulator、调度模板和 YUV。四个 `build_group_1.sh` 至 `build_group_4.sh` 可以分批编译并同步已完成的方法目录、公共 `programs/build.json` 和 `programs/ctc/`。整包在 20 组都通过程序身份检查后生成。

首次部署用 `tar -xzf bugfix20-nonexpert-v2-897eb689-server.tar.gz`。若服务器已有上一版且已配置 `settings.py`，在同一父目录用以下命令更新脚本和程序并保留站点配置。相同路径、程序及输入指纹下，保留方法可沿用既有作业 ID。已交给 Slurm 的作业继续由原队列管理。

```bash
tar --exclude='bugfix20/settings.py' -xzf bugfix20-nonexpert-v2-897eb689-server.tar.gz
```

## 服务器提交

默认目录是相邻的 `test_europe_5x/` 与 `bugfix20/`。在服务器的 `bugfix20/settings.py` 核对 `TEMPLATE`、`PROGRAMS`、`RUNS`。若程序已经放在共享目录，直接把 `PROGRAMS` 指向包含 20 个方法子目录的位置。`INPUTS=None` 使用模板 `Update2.txt` 的 `sourcedir`，也可填写含七个 YUV 的共享目录。所有计算节点必须能看到相同的绝对路径。原生 PSS 将路径直接拼进 shell 命令，运行目录和程序路径应使用无空格的名称。就位后运行以下无参数脚本。

```bash
./check_all.sh
./submit_all.sh
./status.sh
```

`check_all.sh` 在每个私有目录执行原清理脚本和 Simulator 作业生成，用本地占位提交命令接收原生脚本，再校验全部实际编码命令。只在新目录清理一次。`submit_all.sh` 可以直接运行，也可以接着已做过的预检提交。每个 `jobs/<实验编号>/` 有独立的 `LBeu2/ConfigLB.ini`、`Update2.txt`、`xbench.cfg`、`AJ2017_2.csv` 和原生 Slurm 脚本。七条序列、四个 QP、半帧、编码重建输出至 `/dev/null`。PSS 逐点写本组 CSV。

每组五项。可以只运行 `./submit_group_1.sh`，也可以只运行 `./submit_R3-1.sh` 等单项入口。全提交按组排序，作业交给 Slurm 后就继续提交，无需等待上一组编码结束。Slurm 明确返回提交配额已满时每 60 秒重试，单点最长等待时间由 `SUBMIT_LIMIT_WAIT_HOURS` 控制。提交可跨组排队，实际运行数量和次序由集群调度。

## 续跑和查看结果

重复运行同一个提交脚本即可补交。每个 RD 点的作业 ID 保存在 `receipts.json`，发送中的点先写意图，再领取回执。中途显式拒绝可重试。回执丢失时用完整作业名核对 `squeue`，存在唯一匹配时自动恢复。队列中也查不到的未决提交会保留并报错，可按 `plan.json` 中的作业名在 `sacct` 查询，核验后只修正该点的回执。`accepted` 表示已收到 Slurm ID，`result_pass` 来自原生 CSV 的有效通过行。结果错误、已提交但未完成、无回执分别显示。已接收但执行失败的点保留现场和日志，重新提交前需核对失败原因。

`prepare.txt` 和原生 `log.txt` 中的“submitted”来自预生成阶段。实际提交证据在 `submit.log` 和 `receipts.json`。换程序、输入、模板或配置时使用新的 `RUNS`。基线使用修复版 Current 的 `anchor_bugfix_20261201`；本轮无 anchor 作业。正式 BD-rate 另按逐序列分量结果与匹配的修复版参考计算。

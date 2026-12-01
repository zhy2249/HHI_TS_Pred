# 修复版 20 组 LB CE 实验的服务器入口

在服务器的 `zhy_HHI/HHI/` 下只运行一次：

```bash
bash scripts/run_bugfix20_LB_CE.sh
```

入口不带参数。如果登录时位于 `zhy/`，同一条入口的相对路径为 `../zhy_HHI/HHI/scripts/run_bugfix20_LB_CE.sh`。每个方法编译和身份检查通过后，立即交给原生 PSS/Slurm 提交 28 个点，接着处理下一个方法。完整预编译集合可直接复用。重复执行同一入口会复用验证通过的程序和已有的提交回执。

## 目录约定

```text
服务器共同父目录/
├── zhy_HHI/
│   └── HHI/
│       ├── CMakeLists.txt、source/、cfg/、cmake/、thirdparty/
│       ├── bin/test_bugfix20_LB_CE/
│       │   ├── build.json、ctc/
│       │   ├── R3-1/                 EncoderApp、DecoderApp、parcat、manifest.json
│       │   └── …                    其它方法各自一份
│       ├── build/bugfix20/
│       └── scripts/
│           ├── run_bugfix20_LB_CE.sh
│           ├── bugfix20/             settings.py 及辅助脚本
│           └── test_europe_5x/       站点 PSS 模板
└── zhy/
    └── test_bugfix20_LB_CE/           本轮运行根目录，由脚本创建
        ├── R3-1/
        │   ├── AJ2017_2.csv
        │   ├── LBeu2/
        │   ├── slurm_out/
        │   └── slurm_err/
        ├── R6-2/
        └── …
```

脚本根据自身位置找到 `HHI` 和与 `zhy_HHI` 同级的 `zhy`。本轮目录名由 [settings.py](settings.py) 中的 `EXPERIMENT_NAME = "test_bugfix20_LB_CE"` 确定，同时用于程序和结果子目录。每项新实验使用自己的名称。计算节点必须能以相同绝对路径访问程序、输入与结果目录，PSS 路径使用无空格的名称。

## 首次准备

- 将站点的 `test_europe_5x/` 放入 `HHI/scripts/`。本轮读取其中的 `Simulator`、`pss_clear.sh`、`pss_reset.sh`、`xbench.cfg`、`Update2.txt`、`LBeu2/ConfigLB.ini` 和 `blankChart/AJ2017_2.csv`。队列和节点取站点模板。
- 登录节点需要 Linux、Python 3.8+、Bash、`sbatch` 和 `squeue`。从源码编译使用 CMake 3.17+、C/C++17 编译器和 Make，支持离线运行。构建直接读取 `HHI/CMakeLists.txt`、`source/`、`cmake/`、`thirdparty/` 及 `cfg/` 的一份 LB 配置和七份序列配置。工程自带的 `models/` 也会随源码复制。`BUILD_JOBS` 默认 4。
- 此前已经部署过六个脚本的服务器，更新 `scripts/bugfix20/{build.py,panel.py,submit.py}`。本项目新版的根 `CMakeLists.txt` 允许单独配置生产程序，在 `scripts/` 只有这些运行脚本时也可编译。保留旧 `CMakeLists.txt` 的部署可配合它引用的原有 C++ 测试源使用。首次部署的六个脚本是总入口和 `bugfix20/{build,panel,pss,settings,submit}.py`。
- 默认读取 `Update2.txt` 内的 `sourcedir`。需要指定其它位置时，只在 `settings.py` 设置 `INPUTS = Path("共享YUV目录的绝对路径")`。使用 Class C、E 七条 8-bit 4:2:0 序列、QP22/27/32/37、LB 半帧，以及修复版 Current 的已有参考曲线。

有源码时，总入口对本轮实际构建文件按相对路径和内容计算 SHA256。八份文本 cfg 的 CRLF 统一为 LF。源码副本放在 `build/bugfix20/local-…/src/`，每个方法在副本中单独设置 `TypeDef.h` 的实验宏。程序清单和任务计划记录实际来源。输入与历史版本完全匹配时沿用其标识 `897eb689`，其它副本用 `sha256:…` 标识。有新源码要和已有结果分开跑时，在 `settings.py` 中另设 `EXPERIMENT_NAME`。仅部署完整预编译集合时，通过清单及启动横幅校验后可直接提交。

## 提交与查询

| 顺序 | 按提交顺序排列的方法 |
|---|---|
| 1 | R3-1、R6-2、R3-2、Fixed-NoPred、R13-1 |
| 2 | Fixed-Directional、R2-2、R6-3、R6-5、R13-2 |
| 3 | R7-1、R7-2、R8-12、R9-3、R14-9 |
| 4 | R14-10、R15-2、R15-3、R15-17、R15-14 |

清单版本为 `nonexpert-v2`。每个序列/QP 对应一次 `sbatch`，全量共 560 个作业。前一个方法的作业进入队列即可处理下一方法，运行并发由 Slurm 决定。遇到明确的提交配额限制，每 60 秒重试，单点最长等待时间由 `SUBMIT_LIMIT_WAIT_HOURS` 指定。

在 `HHI/` 下执行 `./scripts/bugfix20/status.sh` 查看各方法。每点完成后写入 `zhy/test_bugfix20_LB_CE/<方法>/AJ2017_2.csv`。`accepted=28/28` 表示已获 28 个 Slurm ID，`result_pass=28/28` 表示该组的有效结果收齐。逐点码流和编码、解码日志在本组的 `LBeu2/` 下，例如 `Johnny_32.bin` 和 `Johnny_32.log`。重建输出指向 `/dev/null`。

`plan.json` 保存输入、程序和配置指纹，`receipts.json` 保存作业 ID，`submit.log` 保存真实提交响应。再次运行总入口会补交缺少回执的点。未决回执按完整作业名在 `squeue` 核对，仍有歧义时可按 `plan.json` 中的作业名查 `sacct`。已接收但执行失败的点保留现场，排错后再处理。程序、输入或模板变更另开运行目录。原模板的清理脚本仅在方法的私有目录执行。

## 可选的本地预检与目录交付

- 已有程序，可从 `HHI/` 运行 `./scripts/bugfix20/check_all.sh`，用本地占位命令生成并核对 560 个作业。该入口真实 Slurm 提交数为 0。
- 需要从另一台机器搬运程序，可先用 `./scripts/bugfix20/build_all.sh` 编译。20 组程序就绪后，`./scripts/bugfix20/pack_server.sh` 直接生成 `scripts/bugfix20/dist/test_bugfix20_LB_CE/`。从文件夹内可用 `sha256sum -c SHA256SUMS` 核验，再将其中的 `zhy_HHI/` 和 `zhy/` 合并到服务器共同父目录，保留执行权限。
- 交付文件夹中的程序位于 `zhy_HHI/HHI/bin/test_bugfix20_LB_CE/`。若构建机提供站点模板，随目录复制本轮必需的七份站点文件和八份 CTC 配置；若仅在服务器有模板，将其放到 `zhy_HHI/HHI/scripts/test_europe_5x/` 即可。已有部署保留站点模板、已编辑的 `settings.py` 及 `zhy/` 下的结果。运行仍使用同一个 `run_bugfix20_LB_CE.sh`。
- 指定批次或单项入口同样会补编所选方法，例如 `./scripts/bugfix20/submit_group_1.sh` 或 `./scripts/bugfix20/submit_R3-1.sh`。

[20 组选择依据及验收记录](https://github.com/zhy2249/HHI_TS_Pred/blob/codex/ts-predictor-bugfix-anchor/docs/experiments/TS_Predictor_Bugfix20_LB_CE.md)

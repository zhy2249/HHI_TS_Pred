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
│       ├── CMakeLists.txt、source/、cmake/、thirdparty/
│       ├── bin/test_bugfix20_LB_CE/
│       │   ├── build.json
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
- 登录节点需要 Linux、Python 3.8+、Bash、`sbatch` 和 `squeue`。从源码编译使用 CMake 3.17+、C/C++17 编译器和 Make。构建输入为 `HHI/CMakeLists.txt`、`source/`、`cmake/`、`thirdparty/` 及工程自带的 `models/`。
- 编译默认使用当前进程可用的逻辑 CPU 数。在 Slurm 作业内若设置了 `SLURM_CPUS_PER_TASK`，自动取两者的较小值。可在 `settings.py` 手动设 `BUILD_JOBS = 32` 使用 `-j32`，或设 `BUILD_JOBS = None` 让 GNU Make 使用无数量上限的 `-j`。每个方法开始编译时会打印实际选项。
- 已完成上次 cfg 修复的服务器，本次并行度更新涉及 `settings.py` 和 `build.py`。保留本机自定义的 `INPUTS` 等路径。首次部署的六个脚本为总入口和 `bugfix20/{build,panel,pss,settings,submit}.py`。仍使用旧 cfg 处理逻辑的部署还需同步 `panel.py`、`pss.py` 和 `submit.py`。新版根 `CMakeLists.txt` 支持只配置生产程序，保留旧版时提供它引用的 C++ 测试源即可。
- 默认读取 `Update2.txt` 内的 `sourcedir`。需要指定其它位置时，只在 `settings.py` 设置 `INPUTS = Path("共享YUV目录的绝对路径")`。使用 Class C、E 七条 8-bit 4:2:0 序列、QP22/27/32/37、LB 半帧，以及修复版 Current 的已有参考曲线。

有源码时，总入口仅对构建输入按路径和内容计算 SHA256。源码副本放在 `build/bugfix20/local-…/src/`，每个方法在副本中单独设置 `TypeDef.h` 的实验宏。与历史参考匹配的源码沿用标识 `897eb689`，其它副本用 `sha256:…` 标识。旧程序通过已有清单恢复原构建标识和提交回执。需要用新源码单列结果时，在 `settings.py` 中另设 `EXPERIMENT_NAME`。完整预编译集合通过清单及启动横幅校验后可直接提交。

日常使用服务器上能够运行 LB 的 `test_europe_5x/LBeu2/` 即可。原生 Simulator 生成作业时会读取 `cfg/per-sequence/` 下七条 CE 序列的信息。公共配置 `cfg/encoder_lowdelay_nx2High.cfg` 随 `-c` 进入作业命令，计算节点启动 EncoderApp 时读取它。入口从模板为每个方法保存已有配置。公共配置若在准备时尚未就位，方法目录会链接到模板中的同名路径，`plan.json` 的 `deferred_base_cfg` 记录该路径，计算节点启动前应使其可读。旧预编译包内校验通过的 `ctc/` 文件可以补充模板中的空文件。整个流程无需另行部署 `HHI/cfg/`。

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
- 交付文件夹中的程序位于 `zhy_HHI/HHI/bin/test_bugfix20_LB_CE/`。导出脚本将已有的站点控制文件与运行配置集中放在 `zhy_HHI/HHI/scripts/test_europe_5x/`。若模板仅在服务器上，则直接使用服务器的模板。已有部署更新脚本时保留自己的 `settings.py` 和运行目录。
- 指定批次或单项入口同样会补编所选方法，例如 `./scripts/bugfix20/submit_group_1.sh` 或 `./scripts/bugfix20/submit_R3-1.sh`。

[20 组选择依据及验收记录](https://github.com/zhy2249/HHI_TS_Pred/blob/codex/ts-predictor-bugfix-anchor/docs/experiments/TS_Predictor_Bugfix20_LB_CE.md)

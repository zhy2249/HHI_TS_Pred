# 编码实验脚本规范

当前项目在 PSS/Slurm 站点跑正式实验，在本机预检、收件和分析。每轮由算法窗口提供方法清单、范围和指标，脚本窗口据此实现运行与制表流程。交接单中的具体设置优先。下文用 Bugfix20 作实现参考，轮次、方法数、配置和通道由各轮确定。[可直接转发的交接单](../docs/experiments/Codec_Experiment_Script_Handoff.md) · [当前站点实例](bugfix20/README.md)

## 服务器入口与目录

日常操作保留两个**无参数**入口。运行总入口负责自动生成所需程序、核对模式并提交整轮。汇总入口可在运行中或补点后刷新报表。用户在配置文件里调整方法、批次、站点路径和编译并行度。服务器入口从自身位置推导路径，支持从其他工作目录调用。

```text
共同父目录/
├── zhy_HHI/HHI/
│   ├── scripts/            本轮运行入口、汇总入口、配置及复用模块
│   │   ├── test_europe_5x/ 站点模板
│   │   └── JVET-hhi.xlsm  结果表模板
│   └── bin/<轮次>/<方法>/  EncoderApp、DecoderApp 及站点所需工具
└── zhy/<轮次>/
    ├── <方法>/            配置副本、作业、回执、结果 CSV、码流及日志
    └── reports/           各方法的 xlsm 和整轮的 汇总.xlsx
```

一个方法在独立目录运行。多配置按通道或子目录区分，同一序列同一 QP 可以在不同配置下分别登记。每轮交付说明列出**首次部署**和**已有部署更新**各自最少需复制的文件，另列服务器已有的源码、模板和 YUV。需要搬运多组程序时直接生成可复制的目录。方法增加时优先扩充共用清单，沿用已有入口。

## 各类脚本的职责与验收

下表按职责划分。配置、编译、预检、提交和查询可以共用模块，脚本文件数按部署需要决定。

| 职责 | 输入与行为 | 可检查的结果 |
|---|---|---|
| 方法与任务清单 | 每个方法记录公开编号、运行名、源码宏及值、预期启动标识、顺序。测试范围给出配置、序列、QP、实际帧数或固定 INI 来源、通道和 anchor 来源。批次决定提交顺序 | 列出每个方法的点数、总 RD 点数、原生调度作业数。分段编码或单独安排报表作业时分别计数。同一清单供构建、提交、收表读取 |
| 编译与程序身份 | 从服务器已复制的源码和构建文件直接编译，支持无 Git 环境。在构建副本按方法表设宏，清除互斥设置及遗留模式覆盖。正式计时默认关闭统计和 trace。编译默认按可用 CPU 和 Slurm 配额选 `-jN`，可在设置中指定并行度或使用 Make 的 `-j` | 为各方法生成可执行文件，已有匹配程序可复用。记录源码标识或摘要、宏值、程序 SHA256。提交前核对 EncoderApp 的实际模式，涉及解码规则时同时核对 DecoderApp。[构建与校验示例](bugfix20/build.py) |
| 目录准备、清理与预检 | 按站点模板准备各方法的私有配置。当前 LB 站点测试常用 `LBeu2`，实测 anchor 通常走 `LBeu1`，已有匹配的 Current 默认复用。清理脚本仅作用于新建私有副本，续跑保留已有作业和结果 | 在模拟队列中查看输出目录和实际作业命令。构建阶段只依赖构建输入。Simulator 生成作业时读取序列 cfg，公共编码 cfg 由编码作业读取。两者均从站点模板定位。[站点配置与作业核验](bugfix20/pss.py) |
| 批量提交、续跑与状态 | 一种方法编好并核验后即可入队，随后处理下一方法。所有方法共享调度资源，上一组仍在编码时下一组即可占用空位。正式作业默认关闭重建文件输出，按实验保留码流、必要日志和解码校验 | 记录计划、逐点作业 ID、失败原因，分别显示计划、已接收、已有通过结果及失败数。按身份复用成功点和已有回执，回执不确定时先查调度记录，确认缺失才补交。程序或输入变化时另建运行身份。[提交与恢复示例](bugfix20/submit.py) |
| 收表与写工作簿 | 按方法、配置、序列、QP 读取站点结果，如 `AJ2017_2.csv`，支持表头在末行。复制服务器 `scripts/JVET-hhi.xlsm`，清掉副本中旧 Test 输入，只把有效实测 RD 写入对应行，保留 Reference、VBA 和公式 | 每组计划点全部有效时生成 `reports/<编号>.xlsm`，其余生成 `<编号>_未完成.xlsm`。补齐后用正式文件取代同编号未完成文件。总表 `reports/汇总.xlsx` 在分表就绪后发布，含覆盖、失败、来源、Test/Reference 逐点数据与 BD-rate。[服务器收表示例](summarize_bugfix20_LB_CE.py) |
| 本地收件与数据接口 | 回传 `reports/` 即可开始表内分析。保留可取得的模式、参考指纹和源表定位，检查关键值是否与分表一致。专项统计由算法窗口定义观测位置、字段、单位、分母和采样范围，脚本按需有限量导出 | 分析窗口能按方法、配置、序列、QP 取到总码率、三个 PSNR、状态及时间，独立复算并登记结果。缺失、失败与真实零值能区分。机制判断、台账与下一轮建议由算法窗口完成。[收件复核示例](bugfix20_results_ledger.py) |

**出表时机。** 新轮次默认每组结束就自动更新该组工作簿，同时支持手动汇总部分结果。本地 `batch_test.py` 已有按组完成回调。Bugfix20 的站点版本采用手动汇总。新轮沿用其制表代码时，将汇总函数接入组完成事件，用“一组已齐、另一组仍未齐”验证。若本轮指定手动刷新，在交接单中写明调用时机。并发刷新使用互斥写入和临时文件替换。[本地回调](batch_test.py) · [站点汇总用法](bugfix20/README.md#汇总当前结果)

**数值口径。** 核对本轮指定的 Current 参考和测试范围。每序列先分别算 Y/U/V 四点 PCHIP BD-rate，再按 `(6Y+U+V)/8` 加权。类别按序列等权，当前 CE 为七条、BCE 为十二条。逐 QP 每次仅替换该 QP 的实测 RD 元组，其余用同序列 Current。目标缺点留空，四点整体等齐后计算，各 QP 结果分别保留。来源不匹配的模板须明确标识，正式台账采用已核对的参考。编码和解码秒数与排队耗时分开记录。[统一计算函数](ts_results_ledger.py)

**脚本窗口交付。** 给出最小复制清单、服务器需编辑的设置、可复制的运行/续跑与汇总命令、准确输出和回传目录。用本轮方法表核对生成作业的模式、配置、QP、帧数及数量。在模拟调度中验证重复运行新增提交为零，用一个缺点及其补齐验证报表状态。注明实际验证范围和站点待验项。脚本开发和预检默认采用模拟提交，正式入队按用户当轮指示执行。

## 本地批跑的编码与风格

- Python 脚本统一使用 Python 3，文件按 UTF-8 保存。
- 本地通用 CLI 使用 `argparse`，路径处理使用 `pathlib.Path`。服务器入口的用户设置集中在本轮配置文件。
- 文件读写显式使用 `encoding="utf-8"`；CSV 写入使用 `newline=""`。
- 外部命令使用 `subprocess.run([...], check=False)` 的列表参数形式，避免拼接 shell 字符串。
- 本地 `batch_test.py` 使用 `ThreadPoolExecutor` 控制外部进程并行数，默认 `--jobs 1`。正式实验封装传 `--no-recon`。

## 本地运行示例

```bash
python3 scripts/batch_test.py --dry-run --allow-missing-input
python3 scripts/batch_test.py --preset RAeu --class D --qps 32 --dry-run --allow-missing-input
python3 scripts/batch_test.py --local-preset AI --sequences BasketballPass --qps 32 --frames 8 --dry-run
python3 scripts/batch_test.py --manifest scripts/batch_test_jobs.example.csv --dry-run
```

如果当前机器还没有测试 YUV，可以先加 `--allow-missing-input` 只检查批量规划：

```bash
python3 scripts/batch_test.py --manifest scripts/batch_test_jobs.example.csv --dry-run --allow-missing-input
```

实际运行前需要保证编码器/解码器可执行：

```bash
chmod +x bin/EncoderAppStatic bin/DecoderAppStatic
```

## 本地任务来源

1. 默认 HHI Config*.ini 模式：

不传普通模式参数时，脚本默认使用 `scripts/HHI测试cfg` 下的标准 CTC/HHI 配置，默认 preset 为 `AIeu`：

```bash
python3 scripts/batch_test.py --dry-run
python3 scripts/batch_test.py --preset AIeu --class C,E --dry-run
python3 scripts/batch_test.py --preset RAeu --class D --qps 32 --no-recon --decode-md5
python3 scripts/batch_test.py --run AIeu:C --run LBeu:E --qps 32 --dry-run
```

HHI 模式默认路径：

```text
scripts/HHI测试cfg/AIeu/ConfigAI.ini
scripts/HHI测试cfg/RAeu/ConfigRA.ini
scripts/HHI测试cfg/LBeu/ConfigLB.ini
```

HHI 模式会读取 `Config*.ini` 中启用的序列、`#Class` 标记、`[Global] qps`、每个序列的 `cfg`、`framecount` 和 `segLen`。如果没有显式传 `--qps`，使用 ini 里的 `[Global] qps`；如果没有显式传 `--frames`，优先使用序列的 `framecount`，否则使用 `segLen`。

2. 普通自动展开模式：

```bash
python3 scripts/batch_test.py \
  --local-preset AI \
  --sequences BasketballPass,BQMall \
  --qps 22,27,32,37 \
  --frames 16 \
  --no-recon \
  --decode-md5 \
  --jobs 2
```

`--local-preset` 映射：

- `AI` -> `cfg/encoder_intra_nx2.cfg`
- `RA` -> `cfg/encoder_randomaccess_nx2.cfg`
- `LB` -> `cfg/encoder_lowdelay_nx2.cfg`
- `LDP` -> `cfg/encoder_lowdelay_P_nx2.cfg`
- 带 `_HIGH` 的 preset 对应 `*nx2High.cfg`

3. CSV 清单模式：

```bash
python3 scripts/batch_test.py --manifest scripts/batch_test_jobs.example.csv --jobs 2 --no-recon
```

CSV 字段规范：

- `enabled`: `1/0`，是否启用该行。
- `name`: 任务名，会作为输出子目录名的一部分。
- `cfgs`: 公共 cfg 列表，多个 cfg 用英文分号 `;` 分隔，传参顺序保持不变。
- `sequence_cfg`: 单序列 cfg，例如 `cfg/per-sequence/BasketballPass.cfg`。
- `input`: 输入视频路径；可填绝对路径、项目相对路径，或只填文件名让脚本在 `--input-dir` 下递归查找。
- `qps`: QP 列表，例如 `22,27,32,37`。
- `frames`: 可选，传给 EncoderApp 的 `-f`；留空则不覆盖 cfg。
- `extra_args`: 可选，覆盖默认 EncoderApp 附加参数。
- `decode_md5`: `1/0`，是否编码后解码校验。
- `decoder_args`: 可选，覆盖默认 DecoderApp 附加参数。
- `xlsm_tag`: 可选，写入 `JVET-hhi.xlsm` 时匹配 column A 的条件后缀，例如 `ai/ra/lb`。

## 本地 Excel 报表

本地 `batch_test.py` 使用已选择的工作簿模板。多方法任务在各方法的任务返回后独立发布报告，单一普通批次在结束时写表。普通批次的输出示例：

```text
runs/batch_test/<run-id>/JVET-hhi.xlsm
```

也可以显式控制：

```bash
python3 scripts/batch_test.py --sequences BasketballPass --qps 32 --no-recon --xlsm-report
python3 scripts/batch_test.py --sequences BasketballPass --qps 32 --no-recon --no-xlsm-report
python3 scripts/batch_test.py --sequences BasketballPass --qps 32 --no-recon --xlsm-template scripts/JVET-hhi.xlsm
```

HHI 模式会按 `--preset` 推导 `xlsm_tag`：`AIeu -> ai`，`RAeu -> ra`，`LBeu -> lb`。普通自动展开模式会按 `--local-preset` 推导 `xlsm_tag`：`AI -> ai`，`RA -> ra`，`LB/LDP -> lb`。CSV 清单模式建议显式填写 `xlsm_tag`。同一批次如果包含多个 tag，脚本会依次写入同一个 `JVET-hhi.xlsm`，由表格内部的不同行区分配置条件。

## 本地输出

默认输出根目录：

```text
runs/batch_test/YYYYMMDD_HHMMSS/
```

每个任务一个子目录：

```text
runs/batch_test/<run-id>/<task-name>/
  <task-name>_QP<qp>.bin
  <task-name>_QP<qp>.encode.log
  <task-name>_QP<qp>.decode.log
```

批次根目录生成统一汇总：

```text
runs/batch_test/<run-id>/summary.csv
```

`summary.csv` 至少包含任务名、cfg、输入、QP、输出码流、重建文件、编码/解码状态、返回码、耗时、PSNR、码率、日志路径和 `error_info`。

## 状态与退出码

- `0`: 全部任务成功或因已有输出被跳过。
- `2`: 参数、路径或任务规划错误。
- `3`: 至少一个编码或解码任务失败。
- `130`: 用户中断。

状态字段：

- `ok`: 成功。
- `skipped_exists`: 输出 bitstream 已存在且未指定 `--overwrite`。
- `failed`: 外部命令返回非 0 或 MD5/校验失败。
- `exception`: 脚本运行中出现未捕获到任务层的异常。

## 本地封装复用

- 在本地执行的新实验优先复用 HHI preset 或 CSV 清单，再调用 `batch_test.py`。
- 如确需新增脚本，新脚本应只负责生成 manifest 或封装参数，不重新实现编码、解码、并行、日志和 summary 逻辑。
- `batch_test.py` 的本地输出放在 `runs/batch_test/`。站点 PSS 脚本使用服务器的 `zhy/<本轮名称>/<子实验>/`。
- 长任务先使用 `--dry-run` 检查任务数量、输入路径和 cfg 顺序。

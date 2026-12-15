# 构建、验证与建议测试

## 1　交付身份

工作从 `codex/atg-e81-native` 的 E8 基线展开。原工作树没有修改。完整包 `E81-HHI-20261215.zip` 包含独立源码、配置、构建依赖、许可证、固定表、分析脚本、中文报告与数值表。不依赖原研究仓库或另一个对话。网页上的文档提交只用于同步研究报告和查询表。源码请使用本地资料包。原始视频和历史实验大文件不在包内。

|对象|校验值或依据|
|---|---|
|构建输入清单 SHA256|`8ca06b0128fa527cb2b7e627a5625c7e971ba57d6a7b9c49b28369401d8b177a`|
|E8-P 文本模型|`0aefa3d73722dcebdbd0badec778804e2fc898ef899eed64087aa2f9cb2e9d6a`|
|E8.1 文本模型|`64eecc25fe32cf2c551739aafe13062ed278f03437d301f6bd51249f37e72c15`|
|原始 E4.1 部署表|`0010de20de7feda5177b883c8e20e37cb98ec7ac080b8578897a7823f5be7a87`|
|紧凑树表|`37d581480dbb0db81eb4ac30f22a579f3206e44ccccd2f9a9800ecdf53604651`|
|等价分支版生成文件|`e8433752681fb3bcb020736fc779eda51d7b3370361964adf0e4386ad4ec4c0c`|

解包后在 HHI 根目录执行。`E81-SHA256SUMS` 固定 1,353 个构建及配套文件；`PACKAGE-SHA256SUMS` 校验包内文件。GCC 11.4、C++17、Unix Makefiles、Release、AVX2，关闭 LTO。已从独立目录按原始 CMake 默认值和显式启用值各构建一次。输出二进制的绝对路径可能进入诊断字符串，故跨目录以输入清单、模式和码流为准。

```bash
sha256sum -c --quiet PACKAGE-SHA256SUMS
t=scripts/atg_e81
r=runs/repro_e81
bash "$t/build.sh" "$r/off" 0 4
bash "$t/build.sh" "$r/release" 3 4
export YUV_DIR="$HOME/videos"
python3 "$t/point.py" "$r/native" "$r/release/bin/EncoderApp" RaceHorsesC 160 3 37 3
p="$r/native/lowdelay_RaceHorsesC_s160_f3_q37/v3"
"$r/release/bin/DecoderApp" -b "$p/stream.bin" -o "$p/check.yuv" > "$p/decode.log" 2>&1
cmp "$p/rec.yuv" "$p/check.yuv"
grep -c '(OK)' "$p/decode.log"
```

若视频目录不同，仅改 `YUV_DIR`。原视频放在其 `classC` 等子目录中。`START-E81.md` 有完整复核说明。`reproduce.py` 限定本轮 LB 八点，`replay.sh` 从 Current 重新抽取前缀并生成固定路径结果。`ledger.py` 单独读取原生结果，`catalog.json` 限定来源。`fuse.py` 把同一组谓词展开为分支，输出到另一目录。`smalltest.cpp` 验证宽度逆映射及整数归一化。

## 2　控制、恢复和兼容性

唯一算法宏位于 `source/Lib/CommonLib/TypeDef.h`，名称为 `JVET_BJUT_ATG_E81`。默认 0 时只编译 Current。编译为非零值时含全部模式，编码器的初始选择与编译值相同，环境变量 `HHI_ATG_E81` 可显式覆盖。下表是同一份编译为 3 的程序的运行方法。环境变量须为单个数字。解码器依据实验 SPS 扩展第 7 号标志和随后的 16 位标识选择方法。模式 0 不引入标识。实测每条独立码流的增量是 24 位。该开销依赖原有 SPS 扩展和字节转义。

|模式|运行名|编码器启动行末尾|解码器 SPS|版本|
|---:|---|---|---|---|
|0|current|compiled=3 mode=0|mode=0|无|
|1|e41|compiled=3 mode=1|mode=1|0xe414|
|2|e8p|compiled=3 mode=2|mode=2|0xe801|
|3|e81|compiled=3 mode=3|mode=3|0xe811|
|4|e81m|compiled=3 mode=4|mode=4|0xe812|

模式 1 专指完整四级 E4.1。全部方法保持 `TS_FIXED_PREDICTOR=current`。如需彻底恢复，改宏为 0 并在新目录重建两端，或在启用版编码器上设 `HHI_ATG_E81=0`。不要依赖旧的 E4 环境变量。模型表或语义发生改变必须分配新的流标识。实验码流需要匹配解码器，仅凭 SPS 标志不能保证第三方解码器兼容。关闭构建、非法数值、非法格式、未知标识以及关闭解码器遇实验流均有拒绝路径。启用模式禁止码率控制。

## 3　证据与复核边界

- `native_points.csv` 记录完整码率、质量、程序和码流摘要、时间、路径与核验状态。`native_curves.csv` 和 `native_means.csv` 包含分量和加权值。主对照的 24 个非 Current 文件与独立写出器一致。所有 32 个点都按输出文件逐字节比较编码端与解码端重建，另核对同条件的逐帧 QP、十六进制 PSNR 和三分量 MD5。
- `main_*` 是同一批三帧路径的独立重放，`archive_*` 为历史 32 帧路径，`costs.csv`、`groups.csv`、`groups_phase.csv`、`pictures.csv` 和 `banks.csv` 保留转化、归属、位置及消融。旧证据的逐点哈希允许核对已有归档。重建相同不能单独证明所有编码选择相同，文件逐字节匹配提供更强的路径证据。
- `other_config.csv` 对应 RA_HIGH 单点。`paired_times.csv` 是同一逻辑核心、同一输入的交替顺序测量，保留五轮结果，不以最短值代表吞吐。未跟踪 CPU 频率、温度或内存带宽；没有把微小排序解释成确定差异。
- `AtgPathTable.inc` 重新生成后需逐字节一致。取证器使用独立的原始 CABACReader 和 BinDecoder，前缀插桩位于单独的输出路径。只有八点新位置、常规两帧检查和 RA 单点可凭视频与交付包重做原生核验；完整复查过去研究的训练过程还需要相应片段或旧轨迹。

## 4　建议与后续方向

将 E8.1 作为主候选。若资源允许，附带 E8.1-M 检验长段与复杂运动下的保护能力。E8-P 更适合作消融。优先审查划分、最后位置和幅值的低成本表示；单独的历史修正项分解不宜优先扩大。值得保留的方向包括只保留活动和几何的简化版、无边表的统一条件模型、跨子流权重初始化、模型预算下的特征删减，以及多片和 WPP 的独立可用性证明。涉及 RDO 反馈时另设闭环对照。

正式测量尚未启动。若按站点现行半帧制度预检，采用同一新程序给出 Current、E4.1 与候选，避免混入其它版本的参考表。若后续决定改为全帧，另行冻结帧数及相应参考。

## 5　脚本需求交接单

请按 `scripts/README_批量测试规范.md` 准备下列方案，仅做预检，等待用户批准后才可正式提交。

1. 轮次 `test_E81_LB_CE`。使用 `E81-HHI-20261215.zip` 解包的 HHI 源码，按本章清单校验。设计与方法表见本章第 2 节。分支 `codex/atg-e81-native` 的远端同步范围限于文档。
2. 建议使用包内 `scripts/atg_e81/generated/AtgPath.cpp` 在测试副本中替换 `source/Lib/CommonLib/AtgPath.cpp`，四组统一编译 `JVET_BJUT_ATG_E81=3`。顺序为 0 current、1 e41、3 e81、4 e81m。用 `HHI_ATG_E81` 分目录选择，核对原 Current、启动行和 SPS。四组均需同一实现方式。先按原清单核对，再记录替换后的构建指纹。
3. 对照为本轮重测的 0 和 1，均走 `LBeu2`。候选分别直接对两个参考计算，禁止用 BD-rate 相减替代。
4. LB_HIGH、QP 22/27/32/37。BasketballDrill、BQMall、PartyScene、RaceHorsesC 分别 250、300、250、150 帧。FourPeople、Johnny、KristenAndSara 各 300 帧。每组 28 点，共 112 点。以站点半帧 INI 复核。
5. EncoderApp、DecoderApp，同配置同输入。保持 NumSignPred=4，禁用额外统计和码率控制。保存配置与程序摘要、位数、耗时、峰值内存、重建哈希、解码状态与提交回执。
6. 自动更新表格，回传 reports/，包含双参考、逐序列分量与 6:1:1、逐 QP 单点替换、完整性、失败清单和时间。保留原始点，不自动补点。
7. 仅模拟调度和核验身份，不提交正式作业。沿用现有 `~/zhy_HHI/HHI/`、`scripts/test_europe_5x/` 和 `~/zhy/test_E81_LB_CE/` 布局，回复增量复制清单、无参数运行及汇总命令、输出位置与预检结果。

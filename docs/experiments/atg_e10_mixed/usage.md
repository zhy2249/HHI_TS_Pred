# E10-M1　测试说明

## 版本和使用

[算法](algorithm.md) · [训练和筛选](selection.md) · [结果索引](../results/atg_e10_mixed/README.md)

本轮以 e10-models 目录的最终 source.zip 为指定父版，另在 e10-mixed 目录独立生成同名包。两包都只有 source/，条目名称及顺序完全一致，共 324 个文件。E10Models.inl 仍在 CommonLib。新包改动八个文件，新旧分别计算哈希。实验复查和训练程序不进入交付包。

- 父包 SHA-256 为 `fe7004fc790b7fa89311ec6318c07d24103701cff2409583bea3b6dfe620cbd9`。
- 新包 SHA-256 为 `39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71`。
- 重训练 Current 源码树为 `6d0082bf83a83b4e286d80cffacb7cd1a6adaa93`。独立参考解码器 SHA-256 为 `181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603`。
- 包内默认组 3。将 source/ 整体放进配套的 HHI Next10 重训练 CABAC 工程副本，保留原工程根目录构建文件、cfg、cmake、models 与第三方依赖。在 `source/Lib/CommonLib/TypeDef.h` 仅设置 `JVET_BJUT_ATG_E10`。保留 `CABAC_RETRAINED_INIT=1`。每组使用独立构建目录，编解码两端同时重编。没有运行时选组、场景参数或单独的权重文件。

| 宏 | 编码器启动标识 | 新版解码标识 | 父版标识 |
|---:|---|---|---|
| 0 | 无 E10 组号 | 无扩展 | 无扩展 |
| 1 | E10 Light group=1 model=VRM-L-M1 | 0xA301 | 0xA201、0xA211 |
| 2 | E10 Light group=2 model=W1 | 0x5D01 | 0x5D01 |
| 3 | E10 Light group=3 model=J3-Add-M1 | 0xB501 | 0xB401、0xB421 |

在干净目录按对应宏构建。下面的例子适用于默认组 3，工作目录为独立的工程根目录。两个示例应在不同的输出目录执行，避免文件覆盖。示例中的 VIDEOS 指向测试视频根目录。

```bash
make -j
export APP_ROOT="$PWD"
mkdir -p runLB
cd runLB
"$APP_ROOT/bin/release/EncoderApp" -c "$APP_ROOT/cfg/encoder_lowdelay_nx2High.cfg" \
  -c "$APP_ROOT/cfg/per-sequence/BQMall.cfg" -i "$VIDEOS/classC/BQMall_832x480_60.yuv" \
  -fs 64 -f 32 -q 37 --TemporalSubsampleRatio=1 --SEIDecodedPictureHash=1 \
  --PrintHexPSNR=1 --OutputBitDepth=10 -b v.bin -o enc.yuv
"$APP_ROOT/bin/release/DecoderApp" -b v.bin --SEIDecodedPictureHash=1 --OutputBitDepth=10 -o dec.yuv
cmp enc.yuv dec.yuv
```

下面是组 1 的 RA 原生复查参数。先在另一份工程副本中将宏置 1 再构建。其余 QP 为 22、27、32。

```bash
make -j
export APP_ROOT="$PWD"
mkdir -p runRA
cd runRA
"$APP_ROOT/bin/release/EncoderApp" -c "$APP_ROOT/cfg/encoder_randomaccess_nx2High.cfg" \
  -c "$APP_ROOT/cfg/per-class/classC_randomaccess.cfg" \
  -c "$APP_ROOT/cfg/per-sequence/BQMall.cfg" --IntraPeriod=64 \
  -i "$VIDEOS/classC/BQMall_832x480_60.yuv" -fs 256 -f 33 -q 37 \
  --TemporalSubsampleRatio=1 --SEIDecodedPictureHash=1 --PrintHexPSNR=1 --OutputBitDepth=10 -b v.bin -o enc.yuv
"$APP_ROOT/bin/release/DecoderApp" -b v.bin --SEIDecodedPictureHash=1 --OutputBitDepth=10 -o dec.yuv
cmp enc.yuv dec.yuv
```

Johnny 使用 `cfg/per-sequence/Johnny.cfg` 和 `classE/Johnny_1280x720_60.yuv`。两种配置均从 64 开始。LB 为 32 帧。RA 为 33 帧，采用 RA_HIGH 默认帧内周期 32，不加 Class C 覆盖。RA 的 E 类属于额外泛化检查，原三本表为 RA C/D。BQMall 与 Johnny 的 RA 窗口中分别有 1 和 2 张帧内图。相同片名、配置、帧区间和 QP 之间才直接比较。所有测试为 8 位 4:2:0 输入、10 位重建、步长 1、NumSignPred 4。

## 结果解释

主验证使用 16 个 Current 基准点。LB 的两个片名均使用历史 32 帧参考，RA BQMall 复用经输入、配置、程序和码流指纹核对的 33 帧参考。RA Johnny QP22 复用原始 Current，另三点本轮原生编码。旧版和新版的组 1、2、3 从同一决策轨迹独立重写实际整数码流。观察程序只参与重写，计时与样本比较使用独立构建的普通程序。SPS 信令分别增加 24 或 48 bit，已计入主结果。宏 0 另作为兼容性和时间参考。普通解码重建与独立参考逐帧 MD5 和整段 YUV 哈希都须一致。

原生交叉检查包含两组。RaceHorsesC 亮度区域以 (352,176) 为左上角截取 128×128，原始 74 帧供时间预滤波，QP37。各版宏 0、1、2、3 分别运行 LB9 和 RA41。RA 另从第二个 SPS 处开始，核对 CRA 32 至 40 的 9 帧。默认组 3 也运行分析器。完整分辨率复查从原视频原生编码 BQMall QP37 的 LB32 组 3 和 RA33 组 1。小窗口验证不覆盖全帧、全片名、任意重采样、多层、并行切片或所有长时引用场景。

脚本使用 `scripts/ts_results_ledger.py` 复核 PCHIP 与工作簿公式。每项直接比较按自身的码率与 PSNR 构造四点曲线，逐片逐分量取公共质量区间的对数码率积分，再计算 (6Y+U+V)/8。先对片名等权平均，LB 和 RA 各自报告。原码率和画质不补点。时间从同轮原始重训练 Current 的独立普通解码器计算。每个点所有版本使用同一逻辑核，BQMall 固定 2，Johnny 固定 8，两核属于不同物理核。结束编译、模型拟合和编码后才测量。先各核预热，测四轮，轮换并反转顺序。每轮保留 CPU 用户态加系统态时间并核验解码 MD5，不写重建文件。每点取中位数，然后按配置累加秒数求比。宏 0 补充计时仅取 QP22 和 37。没有公共滤波提速抵扣。

## 给脚本窗口的实验需求

1. 轮次与源码　E10-M1，独立 source.zip，指纹和程序身份见上表，文档分支 codex/atg-e10-mixed。
2. 方法与顺序　Current、原 1、原 2、新 1、新 2、原 3、新 3。选择宏按上表，默认新 3。
3. 对照与通道　重训练 Current，LB_HIGH 与 RA_HIGH，保持各自配置、时间位置、步长和工具选项。
4. 测试矩阵　BQMall 与 Johnny，四个 QP，LB32 和 RA33，合计每方法 16 点。窗口、覆盖配置和原生复查范围见上。
5. 程序与产物　普通编解码器、分析器构建，保留版本号、逐帧 MD5、各分量 PSNR、实际总比特、CPU 秒和重建校验值。
6. 写表与回传　按配置和片名分别登记，复用完整 Current 的四点价格，未测范围不补点。
7. 本轮验收　只对应本地短测，不新增脚本任务，不提交服务器或正式全帧测试。

from report11 import *
release='T1 J128 J64 B2 F4 F5 D1 H1 H2 V2 V3 V4'.split()
def render():
    sig={x['version']:x for x in rows(test/'programs.csv')}
    versions=json.loads((R/'source-packages.json').read_text())
    q=rows(test/'portable.csv');assert {x['tag']for x in q}==set(release)|{'T1_off'}
    for name in release:
        p=R/'versions'/name/'HHI'
        assert sha(p/'E11-SHA256SUMS')==sig[name]['source']
        for suffix in ['HHI','source']:
            f='E11-'+name+'-'+suffix+'.zip'
            assert sha(R/'delivery'/f)==versions[f]
    write(test/'archives.json',json.dumps(versions,indent=2,sort_keys=True))
    desc={'B2':'低时间与约 8 KiB 参数','F4':'完整进度，单项读取','F5':'较高容量，单项读取','T1':'完整条件树，能力对照','J64':'64 KiB 价格投影','J128':'128 KiB 价格投影','D1':'量化候选局部重估','V2':'旧计算档位与 CU 标志','V3':'增加非密集档表示','V4':'恢复邻域低频摘要','H1':'非树解析分布','H2':'将解析分布引入 DQ'}
    text='''# 工程交付和复现

## 1　版本选择

每个版本是独立构建单元。`E11-版本-HHI.zip` 包含 `HHI/`，其下有完整 `source/`、配置、构建文件、基础模型及清单。`E11-版本-source.zip` 仅含独立的 `source/` 子树，供已有相同工程的测试环境使用。请使用同一完整包的构建文件、配置和依赖，不要在同一目录混拷版本。Git 文档提交只登记报告与小体积表。使用 `E11-SHA256SUMS` 内容摘要定位源码，见 [程序表](../results/atg_e11_20261218/verification/programs.csv) 和 [交付包摘要](../results/atg_e11_20261218/verification/archives.json)。

'''
    text+=table(['版本','功能','实验标识','清单摘要前 12 位'],[[v,desc[v],sig[v]['signal'],sig[v]['source'][:12]]for v in release])
    text+=r'''共享实验标识表示码流语义相同。H2 与 H1 共用解码算法，差异在编码端。D1 与 B1 共用解码算法。F4、F5 分别与 B4、B5 等价。不同程序的通用 TS 启动行可以都显示 current，要另外看 `E11 encoder` 和 `E11 decoder`。

## 2　构建和运行

以 T1 为例，供 Linux x86-64、GCC 11.4、CMake、GNU Make 环境使用。普通程序和分析器同次构建。随包 Makefile 约束默认并行度，允许用 `HHI_JOBS` 调整。无需下载额外模型。验证清单的命令在工具包所在文件夹执行。

```bash
sha256sum -c SHA256SUMS
unzip E11-T1-HHI.zip
unzip E11-Research.zip
cd HHI
sha256sum -c E11-SHA256SUMS
make -j
python3 -B ../E11/smoke.py "$PWD" T1
python3 -B ../E11/smoke.py "$PWD" T1_off
cd ../E11
python3 -B verify.py
```

主宏位于 `source/Lib/CommonLib/TypeDef.h`。保留 `CABAC_RETRAINED_INIT=1`。`JVET_BJUT_ATG_E11=1` 默认启用包内指定的一个模型。设为 0 并重新构建可编译关闭。实验编译也可把环境变量 `HHI_ATG_E11_POLICY` 设成 0 恢复原始语法和搜索。先清除旧实验环境变量。正式参考仍用独立冻结的重训练 Current。

- 普通候选省略环境变量或设为 1。编码日志核验 `revision=版本 policy=1`，解码日志核验 `revision=版本 profile=1`。关闭时相应数值为 0。
- H2 另有 `JVET_BJUT_ATG_E11_SEARCH=1`。策略 1 是新 DQ 和 H1 熵编码，策略 3 是 Q3 对照，使用新 DQ 及 Current 熵编码。策略 3 报告 `H2 DQ=1 syntax=0`，解码器报告 profile 0。编译关闭 SEARCH 后不接受策略 3。D1 专用开关为 `JVET_BJUT_ATG_E11_RD`。这两个开关只在对应包存在。
- 主配置关闭码率控制。SPS 中实验编号与所用解码器必须一致。不同研究路线不能随意复用模型号。

### 复核一组三帧点

在一份 T1 工程根目录，令 `VIDEO` 指向对应原始文件。以下是三帧、非全帧的可选复现。

```bash
HHI_ATG_E11_POLICY=1 bin/release/EncoderApp \
  -c cfg/encoder_lowdelay_nx2High.cfg \
  -c cfg/per-sequence/RaceHorsesC.cfg \
  -i "$VIDEO" -fs 224 -f 3 -q 37 \
  --TemporalSubsampleRatio=1 --PrintHexPSNR=1 \
  --SEIDecodedPictureHash=1 -b sample.bin -o encoder.yuv
bin/release/DecoderApp -b sample.bin -o decoder.yuv
cmp encoder.yuv decoder.yuv
sha256sum sample.bin encoder.yuv decoder.yuv
```

核对 3 个重建 MD5、重建整文件摘要及 [原生点的摘要](../results/atg_e11_20261218/verification/encodes.csv)。跨编译器、SIMD 和浮点设置变化后重新建立同条件对照。不同包使用独立的构建目录。实际验证包括从 T1 完整压缩包新目录构建、独立关宏构建、各发放版本的实验与回退合成样本、真实视频短窗及解码回执。其余版本经过打包前构建和打包后摘要比对。

## 3　研究资料和可复核边界

`E11-Research.zip` 包含中文报告、数学验证、价格模型生成和重放程序、参数、摘要、结果表及离线验证器。`verify.py` 使用 Python 3 标准库和随包台账模块，重新积分曲线并核对回执与时间。`smoke.py` 还需要编译好的程序，自生成两帧图像。离线验证器不能替代真实编解码。

`lab/` 内的研究脚本依赖历史轨迹、相应工作树、已有探针和特定本机目录，按实验记录保留。它们不属于解码器依赖。资料包不含原始视频、原始重建、检查点、完整轨迹或可执行程序。重新训练需要这些输入。实测模型的独立编译和随包复核无需恢复历史工作区。

## 4　后续正式测试建议

候选预检按低开销路线准备。压缩能力对照 T1、J64 的时间成本明显过高，暂不列入常规正式建议矩阵。先检验跨内容稳定性和相对旧方案的有效增量，延续同一重训练表、LB_HIGH、符号预测数、QP 和用时口径。对 H2 继续用原生编码和独立解码，不沿用固定路径的失真。应单列高码率尾部和小时间增量的测量噪声。正式全帧排程及范围待决定。

## 脚本需求交接单

请按 `scripts/README_批量测试规范.md` 预检以下建议矩阵。

1. 轮次 `atg_e11_ce`。分支 `codex/atg-e11` 的 E11 报告和独立工程包，以各包清单定位。
2. 依次为 Current、E10.4 K2、E10.2 W1、E10.4 M4、B2、V2、V3、V4。旧对照沿用历史冻结版。E11 主宏 1，策略 1，启动标识见本章。V2、V3 必须核验 E11 实验号。
3. 原始重训练 Current，`e25ebd60e3df3680aa1dcb394b9f1078ea0d84da`，同轮 LB_HIGH，再对 K2、W1、M4 直接积分。
4. C/E 七片、QP 22、27、32、37、NumSignPred 4、步长 1。正式建议按单片配置全帧，每版 28 点，八版共 224 点。此次实际提交零点。
5. 各组独立 `make -j`。核对 EncoderApp、DecoderApp、DecoderAnalyserApp 身份与重建哈希，保留实际参数、码率、YUV PSNR、CPU、内存、逐帧记录，不开无关诊断。
6. 每组完成后自动写表，回传 `reports/`、构建摘要和失败清单。分列新增节码、相对旧方法的时间增长、原效率预算和 8 倍上限。
7. 本轮仅做离线预检。请回复最小复制清单、无参数运行和汇总入口、输出位置与预检结果。正式队列须另获批准。
'''
    write(d/'09_delivery.md',text);sync()
if __name__=='__main__':render()



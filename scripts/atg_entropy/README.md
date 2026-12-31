# ATG-E2 可复算系统

Linux x86-64 和 GCC 11.4.0，C++17，Python 3.10。运行目录为包根或 HHI_TS_pred 仓库根。理论、格式说明、输入校验和逐子流结果均在 docs/experiments/。独立部分不需要视频。所有输出都指定到独立目录，不要覆盖原始视频。

## 独立编解码

```bash
python3 -B scripts/atg_entropy/build.py --out runs/e2-repro --sanitize
```

该命令构建并运行单段投影、跨段回环和均匀三元源。若有 Lean 4.36.0，可另执行下列检查。Lean 文件只依赖 Std。

```bash
ELAN_TOOLCHAIN=leanprover/lean4:v4.36.0 lean scripts/atg_entropy/Transfer.lean
```

核心 API 见 geometry.hpp。对任意因果二元过程，编码时传入按真实路径计算的整数频率对和二元值数组。解码时仅传入输出字节和按解码历史恢复的同一模型。多元版本见 joint.cpp，端到端例子见 ternary.cpp。输入结束由上层语法或外部数量决定。

```cpp
#include "geometry.hpp"
int main() {
  tape::Policy rule{20,10,128,10,true,true,true};
  tape::Bytes original{0,1,1,0};
  std::vector<tape::Prob> law(4,{1,3});
  auto coded=tape::encode(rule,law,original);
  tape::Decoder decoder;
  decoder.init(rule,coded.bytes);
  for(unsigned i=0;i<4;i++) {
    if(decoder.read({1,3})!=original[i])return 1;
  }
  decoder.finish();
}
```

## 上一轮模型

可选依赖为 NumPy 2.2.6 和附表指定的四条原始亮度输入。包内带本轮实际使用的两个 S1 Python 依赖及原始 S1 小表。

```bash
python3 -B scripts/atg_entropy/s1_compare.py --out runs/e2-repro --videos "$HOME/videos/classD"
```

## HHI 存量码流

需要基线 931f6cb 及原始 CMake 构建产物。将 scripts/atg_entropy/ 复制到该仓库的 scripts/ 下即可。没有构建产物时，从基线仓库根目录生成独立的 GNU Make Release 构建。

```bash
cmake -S . -B build/e2-base -G 'Unix Makefiles' -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF
cmake --build build/e2-base --target DecoderApp --parallel 6
python3 -B scripts/atg_entropy/build.py --out runs/e2-repro --hhi --base build/e2-base
```

若已存在原验收构建 build/retrained-cabac-20261211-verified/current，可省略 --base 并只执行上面的 Python 命令。build_probe.py 核对原始 BinDecoder.cpp 指纹，临时文件只写输出目录。字节轨迹为小端 8 字节记录，不能用不相关的 DecoderLib 目标文件替代。

下列命令仅在持有相应输入时执行。开发输入目录必须含 AI.ts.bin、LB.ts.bin 和 RA.ts.bin。其余输入目录为以窗口名分组、每个子目录含 Current.bin 的存量档案。脚本检查文件 SHA256。run.py 会反复调用解码器并产生约 0.7 GB 的本地事件轨迹。建议每轮用新目录。最后的 verify.py 需要三组完整记录、S1 复算结果和 cost.csv。

```bash
d=runs/e2-repro
a=runs/retrained_cabac_anchor_20261211/bugfix-anchor-rfndzl3f
v=../HHI_TS_R82_fast/runs/decoder_speed/control
python3 -B scripts/atg_entropy/run.py --out "$d" --inputs "$a"
python3 -B scripts/atg_entropy/run.py --out "$d" --validation "$v"
python3 -B scripts/atg_entropy/run.py --out "$d" --validation "$v" --blind
"$d/cost" "$d/AI/0.ev" > "$d/cost.csv"
python3 -B scripts/atg_entropy/verify.py --out "$d" --export "$d/tables"
```

可单独将新文件交给实验解码器，省略 GEOM_DIR 时不产生日志轨迹。此命令不读原事件文件。

```bash
GEOM_MODE=read runs/e2-repro/DecoderGeom -b runs/e2-repro/AI/q15-lift.bin
```

本包不含原始视频、码流、HHI 源码或二进制。正式视频编码、服务器入口、重编码 RD 和 BD-rate 不在本次复核范围内。

example.cpp 给出 4,096 次因果决策的完整示例，build.py 已自动运行它。也可单独编译。

```bash
g++ -std=c++17 -O3 scripts/atg_entropy/example.cpp -o runs/e2-repro/example
runs/e2-repro/example
```

已有三组生成数据时，独立解码可运行如下命令。

```bash
python3 -B scripts/atg_entropy/check_standalone.py --out runs/e2-repro --decoder runs/e2-repro/DecoderGeom
```

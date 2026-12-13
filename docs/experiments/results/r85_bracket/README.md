# R85 本地重放顺序

[版本与原理](../../TS_Predictor_R85_Bracket_Odds.md) · [短窗逐点结果](ledger/ra.csv) · [LB 原码流相等性](ledger/lb.json)

在含 `57fe550` 源码的独立工作树中执行。下列命令按本地目录示例列出，输入视频在 `$HOME/videos/classC` 和 `classD`。只复用配置和哈希完全一致的签收结果。对另一台机器的重新编码或重新编译，请给 `--out` 使用新的结果目录。旧的签名不覆盖。R82 旧样本目录仅用于核对 LB。

```bash
set -e
ref="$HOME/HHI/HHI_TS_pred/build/retrained-cabac-20261211-verified/reference-bin"
r82="$HOME/HHI/HHI_TS_R82_fast/bin/release"
old="$HOME/HHI/HHI_TS_decoder_r20"
work=runs/ts_r85
out="$work/reproduced"
mkdir -p "$out"
export OPENBLAS_NUM_THREADS=1
export LEAN_NUM_THREADS=2
(cd lean && lake build TSPred.BracketOdds && lake env leanchecker TSPred.BracketOdds)
cmake -S . -B build/r85-probe -DCMAKE_BUILD_TYPE=Release -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_ENABLE_LINK_TIME_OPT=OFF
cmake --build build/r85-probe --target DecoderApp --parallel 2
python3 -B scripts/ts_r85_probe.py --build
python3 -B scripts/ts_r85_mirror.py --build
```

例示单点实际编码，按报告表逐个替换序列、起点和 QP。每点需同时保留两条原始轨迹。编解码日志须通过正常 SEI 校验。

```bash
python3 -B scripts/ts_r85_point.py reference RA BQSquare 96 33 32 --bin "$ref"
python3 -B scripts/ts_r85_point.py r82 RA BQSquare 96 33 32 --bin "$r82"
```

以下阶段在四组实际码流到齐后执行。前两项是开发样本，后两项只用于复核。模型重建会验证源码中的冻结常量。R85 的版本号和 R82 不同，使用正式 R85 程序独立接收。

```bash
dev=(RA_BQSquare_s96_n33_q32 RA_RaceHorses_s160_n33_q32)
held=(RA_BlowingBubbles_s256_n33_q37 RA_BQMall_s256_n33_q37)
cases=("${dev[@]}" "${held[@]}")
python3 -B scripts/ts_r85_probe.py "${cases[@]}"
python3 -B scripts/ts_r85_fit.py freeze --out "$out/fit"
model="$out/fit/identity.json"
python3 -B scripts/ts_r85_fit.py holdout "${held[@]}" --model "$model" --out "$out/test"
cmake -S . -B build/r85 -DCMAKE_BUILD_TYPE=Release -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_ENABLE_LINK_TIME_OPT=OFF -DCMAKE_CXX_FLAGS=-DJVET_BJUT_TS_R85=1
cmake --build build/r85 --target DecoderApp EncoderApp --parallel 2
python3 -B scripts/ts_r85_j.py --revision 57fe550
python3 -B scripts/ts_r85_j.py --revision 57fe550 --audit --dest "$work/observed_writer"
python3 -B scripts/ts_r85_mirror.py "${cases[@]}" --model "$model"
python3 -B scripts/ts_r85_verify.py receive "${cases[@]}"
python3 -B scripts/ts_r85_verify.py compare "${cases[@]}" --with-current --out "$out/pairs"
python3 -B scripts/ts_r85_point.py candidate RA BQSquare 96 33 32 --bin "$work/observed_writer"
python3 -B scripts/ts_r85_point.py candidate RA BlowingBubbles 256 33 37 --bin "$work/observed_writer"
python3 -B scripts/ts_r85_verify.py writer "${dev[0]}" "${held[0]}" --model "$model" --out "$out/normal_j"
python3 -B scripts/ts_r85_point.py candidate LB BQMall 256 32 37 --bin "$work/native"
python3 -B scripts/ts_r85_ledger.py "${cases[@]}" --old "$old" --out "$out/ledger"
taskset -c 8 python3 -B scripts/ts_r85_timing.py "${cases[@]}" --out "$out/timing"
```

R85 参考复现可用当前脚本和独立的 `57fe550` 源码快照。脚本对本地 HEAD 的 source 树做检查，变更后的研究分支不要以旧提交身份签收。监测使用 `scripts/ts_resource_watch.py --out runs/ts_r85/monitor --period 10 --seconds 5400`，有时间上限。

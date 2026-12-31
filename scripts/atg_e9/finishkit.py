from bundleB8 import *
import difflib
create()
cp(r/'pdf/E9-B8.pdf',dest/'E9-B8.pdf')
for p in part.rglob('*'):
    if p.is_file():cp(p,dest/'evidence'/p.relative_to(part))
for name in ['14_signalling.md','15_ritual.md','16_review.md']:
    target=dest/'HHI/docs/experiments/atg_e9'/name
    target.write_text((d/name).read_text().replace('../results/atg_e9_20261217/part6/', '../../../../evidence/'))
for name in ['fast12.py','bench12.py','signalling11.hpp','active11.cpp','read11.inc','read11.cpp','independent8.py','exposureB.py','recordB8.py','price10b.cpp','scale3.hpp','compact10.inc','make10.py','low10.cpp','learn10b.cpp']:
    cp(t/name,dest/'evidence/code'/name)
for j in ['1','2']:
    name='source/Lib/DecoderLib/BinDecoder.cpp'
    before=(dest/'HHI'/name).read_text()
    assert before==(r/'fast12/0/BinDecoder.cpp').read_text()
    after=(r/'fast12'/j/'BinDecoder.cpp').read_text()
    delta=''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name))
    patch=dest/'evidence/code'/('F12-'+j+'.patch')
    patch.write_text(delta)
    subprocess.run(['patch','--batch','--dry-run','-p1','-i',str(patch)],check=True,cwd=dest/'HHI')
write(dest/'README.md','''# E9 独立短窗复核包

先读 [E9-B8.pdf](E9-B8.pdf)。完整源码位于 `HHI`。本包只含独立 Class B 窗的编码文件，无原始视频。四点均为 RitualDance 256 开始连续 8 帧，10 位 1920×1080，60 fps，LB_HIGH，QP22、27、32、37。位数统计含算法标记、实际整数区间和转义，排除哈希 SEI。正式全帧未运行。

## 一　重算全部配对和前缀

进入本包根目录。在 Linux 下使用 Python 3.10 或兼容版本，保留断言，执行

```bash
set -euo pipefail
sha256sum -c --quiet CHECKSUMS
python3 verify_family.py
```

`CHECKSUMS` 覆盖交付时的所有文件，自身除外。脚本重新读取每一份码流，复算 114 条有方向的曲线、456 个替换 QP 的结果、首帧与帧间位数，并检查全量参考重建摘要。若已附前缀表，还将从每帧的十六进制质量及实际位数复算 152 条前缀曲线。不要设置 Python 优化模式。

## 二　从源码构建并独立解码

在上一步基础上执行

```bash
cd HHI
sha256sum -c --quiet E9-SHA256SUMS
make -j
cd ..
python3 verify_family.py --decoder HHI/bin/release/DecoderApp --jobs 2
```

脚本按每个程序哈希在 `local_check` 中保存收据，运行中使用临时目录保存重建，核实后自动释放。预期为 80 条短流共 640 帧。检查每个画面 MD5、输出字节数和整段重建 SHA256。只用本包的独立 S10 程序即可复核各代码流。S10 内置早期实验的读取兼容分支。按期望区间分别核对。如果换编译器或架构，记录实际程序哈希。

## 三　证据和不能复现的部分

`evidence/B8` 包含逐序列、逐 QP、逐帧记录及来源。`evidence/ritual10` 和 `evidence/long12` 保存独立计时与链接布局对照。`evidence/side` 保存主动信令的实际代价和读出。`evidence/code` 为额外研究材料，包括 F12 试验补丁及本机轨迹处理源码。补丁仅为试验记录，交付程序未采用它们。包内 `HHI` 的独立构建以其原始清单为准。

包内无需训练即可解码和复算。最初的程序运行时间依赖设备及主机负载。20 个版本中只有原始重训练 Current 从该独立源片段执行完整编码，19 个候选以相同历史重写整数载荷并原生解码。原始视频、私有训练轨迹、历史版本构建目录及外部站点配置未附。因此不能只靠本包重训或重新运行所有编码搜索。研究脚本保留本地目录依赖。`verify_family.py` 及 HHI 构建不依赖这些本地目录。HHI 的 S10 说明若引用单独的 450 份开发流包，该包与此处的 80 份独立片段分开保留。

上述结果限于短窗，十二片名的正式结论仍需完整实验。实验流不声称可由未修改的标准解码器读取。'''.replace('`','\x60'))
pack()

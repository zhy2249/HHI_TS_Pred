"""Archive only the already built snapshot, results and cover note. Does not run a codec."""
from common_report import *
import zipfile
root=r/'versions/S17/HHI'
doc=outD/'part11'
bundle=r/'release'
release=app_info('S17')
assert release['source']=='e79e047be1e77a5ff2d1095ea6d04f31cb2d37703ea8c121822ad20494433b20'
assert len((root/'E9-SHA256SUMS').read_text().splitlines())==1377
inputs={}
for line in (root/'E9-SHA256SUMS').read_text().splitlines():
    h,name=line.split('  ',1)
    f=root/name
    assert sha(f)==h and not f.is_symlink()and f.resolve().is_relative_to(root)
    inputs[name]=f
assert len(inputs)==1377
proof=[]
def archive(name,items):
    dest=bundle/(name+'.zip');tmp=dest.with_suffix('.partial')
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as z:
        for rel,p in sorted(items.items()):
            assert not Path(rel).is_absolute() and '..'not in Path(rel).parts
            z.write(p,rel)
    tmp.replace(dest)
    with zipfile.ZipFile(dest)as z:assert z.testzip()is None
    proof.append(sha(dest)+'  '+dest.name)
archive('E9-S17-source-only',{k:f for k,f in inputs.items()if k.startswith('source/')})
inputs['E9-SHA256SUMS']=root/'E9-SHA256SUMS'
inputs['E9-S17.pdf']=r/'pdf/E9-S17.pdf'
inputs['docs/experiments/atg_e9/27_close.md']=d/'27_close.md'
for f in doc.rglob('*'):
    if f.is_file():inputs[str(f.relative_to(w))]=f
a=t/'START-S17.md'
write(a,'''# E9.17　短窗测试归档

这是本轮已经构建过的 1,377 项冻结输入。程序默认保持 S10-18。原始构建为 Linux x86-64、GCC 11.4、CMake 3.22、Release、AVX2。HHI 目录的构建方式为 `make -j`。清单可用 `sha256sum -c --quiet E9-SHA256SUMS` 核对。此归档没有包含视频、短流、编译产物、日志或额外测试队列。

编译控制为 `source/Lib/CommonLib/Atg85Config.h` 的 `JVET_BJUT_ATG_E9`。清空此前 HHI_ATG 环境变量。编码端只设相应的 `HHI_ATG_E9` 值，解码端按 SPS 自动识别。36 表示密集时停止显著性增强，37 额外缩减高档观测，38 一开始选择旧幅值路径。35 为 S16-35 对照。0 选择无标记的原始分支。计时仍使用独立重训练 Current。

[收尾报告](docs/experiments/atg_e9/27_close.md) 与 [结果索引](docs/experiments/results/atg_e9_20261217/part11/README.md) 记录短窗范围。报告中指向更早阶段的链接需要原研究工作树。本轮不安排新实验。''')
inputs[a.name]=a
archive('E9-S17-HHI',{'HHI/'+k:f for k,f in inputs.items()})
write(bundle/'SHA256SUMS-S17','\n'.join(proof))
print(*proof,sep='\n')
subprocess.run(['sync','-f',r],check=True)

from decisions import *
from package import P0
from zipfile import ZipFile,ZIP_DEFLATED
import shutil
W=R.parents[1];dst=W.parent
d=W/'docs/experiments';doc=d/'atg_tq2_dq';res=d/'results/atg_tq2_dq'
ar=R/'repro'
def put(p,q):
    q.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,q)
def main():
    frames=[]
    for k in selected(['main']):
        _,C,*_=work(load(k),True)
        (ar/'data').mkdir(exist_ok=True,parents=True);np.savez_compressed(ar/'data'/(k+'.npz'),C=C)
    for p in sorted((R/'closed').glob('*/frames.csv')):
        frames+=read(p)
        for suffix in ('plan.json','result.json','enc.log','dec.log'):put(p.parent/suffix,ar/'native'/p.parent.name/suffix)
    save(R/'frames.csv',frames)
    for p in ['native','frames','sse_summary','sse_detail','sse_points','all_rules','fixed','freed','freed_summary','source','dec_check','opportunities','distance','policies']:
        f=R/(p+'.csv')
        put(f,ar/'data'/f.name);put(f,res/f.name)
    for p in ['Dist.lean','verify_int.cpp','lean.log','envelope.py','audit_theory.py','codes.py','DQBalance.h','freeze.json','weights.h','native-plan.json','off.log','release.log']:
        put(R/p,ar/'math'/p)
    for p in ['build_probe.py','decisions.py','compare.py','compare_free.py','data.py','diagnostic.cpp','collect.h','sample.h','signal.h','shape.h','cycle.h','path.cpp','matrix.cpp','cost.h','unconstrained.cpp','landscape.py','run_probe.py','phases.cpp','phases.py','calibrate.py','project.py','pixel.py','pixels_run.py','metrics.py','DQBalance.h','exchange.h','score.h','weights.h','native_d1.py','package.py','ref.py','release.py','off_syntax.py','verify_allocation.py']:
        put(R/p,ar/'lab'/p)
    for p in doc.glob('*.md'):put(p,ar/'report'/p.name)
    put(R/'verify.py',ar/'verify.py')
    put(dst/'TQ2-D1.pdf',ar/'TQ2-D1.pdf')
    put(W/'docs/external_inputs/TQ2_focus.md',ar/'TQ2_focus.md')
    (ar/'README.md').write_text('''# TQ2-D1 复核包

先阅读 TQ2-D1.pdf。标准复核使用 Python 3.10 与 NumPy 2.2.6，直接执行 python3 verify.py。可加 --cpp 和 --lean 分别复核 C++ 分配程序及 Lean 4.36.0 的 Std 证明。使用临时目录，默认不执行任何编解码。math 中给出证明、枚举和原型核心。报告 Markdown 中的前期报告链接按原仓库路径解析。

data 的四份 npz 是每个开发点每块的 4×4 局部代价矩阵，数组轴依次是块、合成起点、语法终态。包含原表示补入，不含视频内容或逐项系数。可复算免费最优、原零相位、256 个合成起点映射。激活价格的无约束试验仅作局部诊断。sse_points.csv 的每列是同一工作点的实际块 SSE 之和，单位不是码率。

native 中的两段日志可查验输入范围、QP、程序标识和重建摘要。没有原始媒体和码流时只能复核数值与已记录的一致性，不能重新编码。实际工程使用另附的 TQ2-D1-HHI.zip，在 HHI 目录执行 make -j。将 native 的 plan.json 中 args 数组内程序、两个配置、YUV 和输出改为本机位置可复做对应的原生点。程序相对 Current 改变重建，务必配套解码。

lab 仅供追溯本机研究过程。原始数据需 E11 的完整变换样本、E9 存档、原视频和 Current 基准库，按原目录置于隔离工程 runs/atg_tq2_dq。将 diagnostic.cpp、path.cpp、unconstrained.cpp、matrix.cpp、phases.cpp 分别用 GCC 11.4 的 -O3 -std=c++17 编译成 measure、path、freewalk、matrix、shapes-bin。复算使用 data.py main、compare.py main、compare_free.py main、landscape.py 和 calibrate.py。build_probe.py 用干净的 Current 对照构建目录，仅在测量副本上插桩。run_probe.py main 产生候选。pixel.py、pixels_run.py 产生局部像素诊断，metrics.py 汇总。此部分不会由 verify.py 启动。
''')
    files=[q for q in sorted(ar.rglob('*'))if q.is_file()and q.name!='SHA256SUMS'and '__pycache__'not in q.parts]
    (ar/'SHA256SUMS').write_text(''.join(sha(p)+'  '+str(p.relative_to(ar))+'\n' for p in files))
    with ZipFile(dst/'TQ2-D1-repro.zip','w',ZIP_DEFLATED)as z:
        for p in files+[ar/'SHA256SUMS']:z.write(p,'TQ2-D1/'+str(p.relative_to(ar)))
    with ZipFile(dst/'TQ2-D1-repro.zip')as z:assert z.testzip()==None
if __name__=='__main__':main()

from data import *
from zipfile import ZipFile,ZIP_DEFLATED
import shutil
W=R.parents[1];dst=W.parent;doc=W/'docs/experiments/atg_tq2_search'
res=W/'docs/experiments/results/atg_tq2_search';ar=R/'repro';d1=R.parent/'atg_tq2_dq'
def put(p,q):
    q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
def main():
    save(R/'frames.csv',[t for p in sorted((R/'closed').glob('*/frames.csv'))for t in read(p)])
    tables=['cases','exact','shadow','shadow_summary','patterns','gains','effects','source','frames','native','dec_check','mask','nested','radii','nonlinear','band_tests','band_means']
    for t in tables:
        p=R/(t+'.csv');put(p,ar/'tables'/p.name);put(p,res/p.name)
    for t in ['stage.json','orientation.json','basis_plan.json','native-plan.json','small.log','off.log','demo.txt','release.log','lean.log']:
        put(R/t,ar/'tables'/t)
    for p in doc.glob('*.md'):put(p,ar/'report'/p.name)
    put(res/'README.md',ar/'tables'/'README.md')
    for t in ['Search.lean','check.cpp','small.cpp','solve.h','shape.h','signal.h','boundary.h','allocation.h','objective.cpp']:
        put(R/t,ar/'math'/t)
    for k in [t['case']for t in read(R/'cases.csv')]:
        put(R/'separable'/(k+'.csv'),ar/'brief'/k/'exact.csv')
        put(R/'real'/k/'costs.csv',ar/'brief'/k/'costs.csv')
    for p in (R/'metric').glob('*/sse.csv'):
        put(p,ar/'brief'/p.parent.name/'sse.csv')
    for p in (R/'closed').glob('*/*.json'):
        put(p,ar/'native'/p.parent.name/p.name)
    for p in (R/'closed').glob('*/*.log'):
        put(p,ar/'native'/p.parent.name/p.name)
    for p in R.iterdir():
        if p.suffix in ['.py','.cpp','.h'] and not p.name.startswith(('CABACReader','DecCu','DepQuant','pixDecCu','TrQuant','pixTrQuant','report.py','render.py','bundle','verify','basepage')):
            put(p,ar/'analysis'/p.name)
    put(R/'verify.py',ar/'verify.py')
    put(dst/'TQ2-Z1.pdf',ar/'TQ2-Z1.pdf')
    (ar/'README.md').write_text('''# TQ2-Z1 与 D1 整数搜索复核

先读 TQ2-Z1.pdf。Python 3.10 和 NumPy 2.2.6 环境运行 python3 verify.py。完整核验运行 python3 verify.py --cpp --lean，额外需要 g++ 和已安装的 leanprover/lean4:v4.36.0。程序使用临时目录，默认不运行编解码。报告引用的历史卷相对链接按文档仓库解析。

math 中存放精确搜索器、从 D1 源文件直接取出的分配器及穷举验证。brief 保留逐块代价和误差统计，不含像素与码流。原始测量程序 costs.csv 的数据行使用字面量反斜线 n，复算入口会先恢复换行并核验行号、方法及终态。tables 为导出表。native 包含命令、日志及结果摘要。使用同批 TQ2-Z1-HHI.zip 执行 make -j 即可构建实际 Z1。替换 native 下 plan.json 中 args 里的程序、配置、视频及输出绝对路径。原始视频和编解码器不可由统计表代替。

analysis 归档原研究脚本，完整重提取需要原工作区对应的 E9、E11、TQ2-D1 与重训练 Current 存档。默认路径为隔离工程下 runs/atg_tq2_search。保留同级 atg_tq2_dq 及其 D1/HHI/build/vscode-r。使用 g++ -std=c++17 -O3 分别将 objective.cpp、nonlinear.cpp、new_basis.cpp 编为 optimum、nl、test_basis。capture.py 和 measure.py 用于精确模型，build_probe.py、sample.py main hold、price_delta.py 用于 HHI 观测。project_cost.py、base_test.py、verified.py 用于理想变换，pixel.py、experiment.py collect 用于原像素观察。使用原版 D1 观察器时原始脚本可以逐项核对。工作目录外的原始输入仅作只读。未在附件中散发任何原始视频或原始编码轨迹。
''')
    files=[p for p in sorted(ar.rglob('*')) if p.is_file()and p.name!='SHA256SUMS'and '__pycache__'not in p.parts]
    (ar/'SHA256SUMS').write_text(''.join(sha(p)+'  '+str(p.relative_to(ar))+'\n'for p in files))
    with ZipFile(dst/'TQ2-Z1-repro.zip','w',ZIP_DEFLATED)as f:
       for p in files+[ar/'SHA256SUMS']:f.write(p,'TQ2-Z1/'+str(p.relative_to(ar)))
    with ZipFile(dst/'TQ2-Z1-repro.zip')as f:assert f.testzip()is None
if __name__=='__main__':main()

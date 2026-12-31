from zip11 import *
from records11 import tags,M,d
import tempfile
def bundle(stage='final'):
    stage=stage.strip()
    partial=stage!='final'
    # A new staging directory prevents stale files from earlier previews entering the release.
    work=P(tempfile.mkdtemp(prefix='E11-package-',dir=R));a=work/'E11'
    def copy(p,k):
        dest=a/k
        dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,dest)
    for folder,k in [(d,'reports'),(M,'results')]:
        for p in sorted(folder.rglob('*')):
            if not p.is_file():continue
            name=p.relative_to(folder)
            if p.suffix=='.md':
                s=p.read_text()
                s=s.replace('../results/atg_e11_20261218/','../results/').replace('../../atg_e11/','../reports/')
                s=s.replace('../ATG_Video_Coding_Theory_20261214.md','../history/ATG_Video_Coding_Theory_20261214.md')
                write(a/k/name,s)
            else:copy(p,P(k)/name)
    copy(D/'ATG_Video_Coding_Theory_20261214.md','history/ATG_Video_Coding_Theory_20261214.md')
    for p in T.iterdir():
        if p.suffix in ('.in','.cpp','.inc','.h','.py','.js')and p.is_file():copy(p,'lab/'+p.name)
    for k in ['E11Probe.h','E11Splice.h']:copy(R/'lab-only/CommonLib'/k,'lab/'+k)
    for p in ['ts_results_ledger.py','ts_fixed_analyze.py','ts_fixed_workbook_analysis.py','ts_predictor_naming.py','xlsm_table_fill.py','test_ts_results_ledger.py']:
        copy(W/'scripts'/p,'calculator/'+p)
    for name in tags:
        info=json.loads((R/name/'version.json').read_text())
        path=R/info['phase']/info['model'];key='models/'+name+'/'
        copy(R/name/'version.json',key+'version.json')
        if name=='H1':continue
        for i in range(20):copy(path/f'{i}.code',key+f'{i}.code')
        copy(path/'rules',key+'rules')
        if info['phase']in ('Front','Joint'):copy(path/'decision.rom',key+'decision.rom')
        if info['phase']in ('Orbit','Budget'):
            for kind in ['crv','rom']:copy(R/'resource'/(name+'.'+kind),key+'weights.'+kind)
    for folder in ('Tree','Orbit','Refine','State','Budget','Front','Joint','Phys'):
        for fname in ['plan.json','assign','order.txt']:
            x=R/folder/fname
            if x.exists():copy(x,'training/'+folder+'/'+fname)
    for z in (R/'teach',R/'cues/model'):
        for p in z.glob('*.lgb'):
            prefix='training/'+('spectral/'if z.name=='model'else'original/')
            for f in (p,p.with_suffix('.tests'),p.with_suffix('.seal')):copy(f,prefix+f.name)
    for f in ['Aperture.h','Density.h','fit.json','limit.json']:copy(R/'physics'/f,'models/H1/'+f)
    for x in ['E11Rates.h','risk.csv','ready.json']:copy(R/'tariffs/D1'/x,'models/D1/'+x)
    for x in ['T1','B2','H1']:
        for p in (R/'versions'/x/'HHI/source/Lib/CommonLib/E11').glob('*.h'):copy(p,'include/'+x+'/'+p.name)
    for p in ['trail.h','trace.h','writer.inc','read.inc','basis102.h','probe104.py','probe104.h','reference104.cpp']:copy(T4/p,'lab/base/'+p)
    for p in ['Evidence.h','Observation.h','Family.h','Transfer.h','Model.h','Mode.h','State.h']:
        x=R1/'versions/E2/HHI/source/Lib/CommonLib/E101'/p
        if x.exists():copy(x,'lab/base/E101/'+p)
    for p in ['dag103.py','direct103.py','prefix103.cpp']:copy(T3/p,'lab/base/'+p)
    for k in ['objective.md','objective-short.md','source-packages.json']:copy(R/k,k)
    copy(W/'COPYING','COPYING')
    copy(W/'lean/E11/Certificates.lean','lean/Certificates.lean')
    copy(R/'lean-check.log','lean/check.txt')
    for x,y in [('offline11.py','verify.py'),('smoke11.py','smoke.py'),('certificate11.py','calculator/certificate11.py')]:copy(T/x,y)
    if not partial:
        copy(deliv/'E11.pdf','E11.pdf')
        copy(deliv/'E11.html','E11.html')
    intro='''# E11 复核入口

建议先阅读 `E11.pdf`。`E11.html` 可离线切换开销参考。`reports/` 与 `results/` 分别保存报告和数据。`source-packages.json` 对应独立源码包的摘要。

在本目录运行 `python3 -B verify.py` 可重新积分各组四点数据、复核声明的压紧编码、检查样本摘要和计时并重跑有限数学检验。无需访问网络或原始视频。验证不会启动编码器。还可用 Lean 4.36.0 执行 `lean lean/Certificates.lean`，检查输出见 `lean/check.txt`。要验证源码，按 `reports/09_delivery.md` 在解压的相应 HHI 工程执行 `make -j`，再使用 `python3 -B smoke.py 工程路径 版本号`。例如 `T1`。该程序用合成两帧真实调用编解码器和分析器。

`models/` 包含可复核的表和树，`training/` 保存拟合后的调度和条件模型。`lab/` 仅用于追溯原研究，包含实验时的依赖关系、历史磁盘路径和构建脚本，不作为脱离研究工作区的一键重训练入口。重建真实样本实验需要相同视频、配置及参考程序。没有打包原始视频、重建数据、原始大轨迹和二进制程序。没有提交全帧作业。
'''
    write(a/'README.md',intro)
    write(a/'SHA256SUMS',''.join(sha(p)+'  '+str(p.relative_to(a))+'\n'for p in sorted(a.rglob('*'))if p.is_file()and p.name!='SHA256SUMS'))
    def check(argv,loc=a):
        subprocess.run(argv,cwd=loc,check=True,env=dict(clean(),PYTHONPATH=str(a/'calculator'),PYTHONDONTWRITEBYTECODE='1'))
    check(['sha256sum','-c','--status','SHA256SUMS'])
    check(['taskset','-c','8',str(P.home()/'.elan/toolchains/leanprover--lean4---v4.36.0/bin/lean'),'-j','1','lean/Certificates.lean'])
    print('staged',a,flush=True);write(R/'review-path.txt',str(a))
    check([sys.executable,'-B','-m','unittest','test_ts_results_ledger.QPResultsTests'])
    if partial:
        call="""import verify as v
v.self_test()
for folder in ['main','decisions','lab']:v.verify_matrix(folder,'')
for tag,i in [(x['version'],x)for x in v.rows(v.r/'main/registry.csv')]:
    home=v.P/'models'/tag
    if i['phase']in ['Front','Joint']:v.treecheck(home,tag)
    if i['phase']in ['Orbit','Budget']:v.regular(home,tag)
print('partial matrix and model validation passed')
"""
        check([sys.executable,'-B','-c','import verify; verify.verify(False)' if stage=='audit' else call]);sync();return
    check([sys.executable,'-B','verify.py'])
    archive(work,[p for p in a.rglob('*') if p.is_file()],'E11-Research.zip')
    write(deliv/'SHA256SUMS',''.join(f'{sha(p)}  {p.name}\n'for p in sorted(deliv.glob('E11*'))if p.is_file()and p.suffix in ('.pdf','.zip','.html')))
    check(['sha256sum','-c','--status','SHA256SUMS'],deliv)
    with tempfile.TemporaryDirectory(dir=R)as tmp:
        dest=P(tmp)
        with zipfile.ZipFile(deliv/'E11-Research.zip')as z:z.extractall(dest)
        subprocess.run([sys.executable,'-B','verify.py'],cwd=dest/'E11',env=dict(clean(),PYTHONPATH=''),check=True)
    sync()
if __name__=='__main__':bundle(*sys.argv[1:])




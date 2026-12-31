from zip104 import *
from inspect104 import profiles
def research(pre=False):
    a=R/'archive/E104';a.mkdir(parents=True,exist_ok=True)
    def copy(p,k):
        dest=a/k;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,dest)
    for q,label in [(D/'atg_e104','reports'),(M,'results')]:
        for p in q.rglob('*'):
            if p.is_file():copy(p,label+'/'+str(p.relative_to(q)))
    for p in T.iterdir():
        if p.suffix in ('.cpp','.inc','.h','.py')and p.is_file():copy(p,'lab/'+p.name)
    for p in ['ts_results_ledger.py','ts_fixed_analyze.py','ts_fixed_workbook_analysis.py','ts_predictor_naming.py','xlsm_table_fill.py','test_ts_results_ledger.py']:
        copy(W/'scripts'/p,'calculator/'+p)
    for m in profiles:
        v=json.loads((R/m/'version.json').read_text());base=R/v['phase']/v['model'];root='models/'+m+'/'
        for i in range(20):copy(base/(str(i)+'.code'),root+str(i)+'.code')
        copy(R/'rom'/(m+'.rom'),root+'weights.rom')
        copy(R/'rom'/(m+'.crv'),root+'weights.crv')
        copy(R/'resource'/(m+'.family'),root+'family.map')
        copy(R/m/'version.json',root+'version.json')
        copy(base/'rules',root+'rules')
    for folder in (R/'versions/L1/HHI/source/Lib/CommonLib/E104',R1/'versions/E2/HHI/source/Lib/CommonLib/E101'):
        for p in folder.glob('*.h'):
            if folder.name=='E101' and p.name not in ('Evidence.h','Transfer.h','Family.h','Observation.h','State.h','Mode.h','Model.h'):continue
            copy(p,'include/'+folder.name+'/'+p.name)
    for p in ['identity.json','cases.csv','resource/bit_counts.csv']:copy(R/p,'research/'+p.split('/')[-1])
    for p in ['Contract','Axis','Taps','Poles','Price','Deleted','Whole']:
        for fname in ['assign','plan.json']:
            if (R/p/fname).exists():copy(R/p/fname,'research/'+p+'/'+fname)
    copy(R3/'teach/seal.json','research/teacher.json')
    copy(deliv/'checks.json','research/code_packages.json')
    for k in ['objective.md','objective-short.md']:copy(R/k,k)
    copy(W/'lean/E104/Proof.lean','lean/Proof.lean')
    copy(T/'portable104.py','verify.py');copy(T/'smoke104.py','smoke.py')
    copy(W/'COPYING','COPYING')
    if not pre:
        copy(deliv/'E104.pdf','E104.pdf')
        intro=(D/'atg_e104/README.md').read_text()
        intro=re.sub(r'\]\((0\d_\w+\.md)\)',r'](reports/\1)',intro)
        intro=intro.replace('../results/atg_e104_20261218/README.md','results/README.md')
        write(a/'README.md',intro+'\n运行 `python3 -B verify.py` 可在本目录核验三位模型和紧凑表、曲线、码流回执与计时。完整步骤见 [构建与复核](reports/07_delivery.md)。\n')
    for y in (a/'results').rglob('README.md'):
        y.write_text(y.read_text().replace('../../atg_e104/README.md','../reports/README.md'))
    q=a/'reports/README.md'
    q.write_text(q.read_text().replace('../results/atg_e104_20261218/README.md','../results/README.md'))
    write(a/'SHA256SUMS',''.join(sha(p)+'  '+str(p.relative_to(a))+'\n'for p in sorted(a.rglob('*'))if p.is_file()and p.name!='SHA256SUMS'))
    subprocess.run(['sha256sum','--check','--status','SHA256SUMS'],cwd=a,check=True)
    if pre:
        subprocess.run([sys.executable,'-B','-c','import verify;verify.verify(False)'],cwd=a,env={**clean(),'PYTHONPATH':'','PYTHONDONTWRITEBYTECODE':'1'},check=True)
        return
    subprocess.run([sys.executable,'-B','verify.py'],cwd=a,env={**clean(),'PYTHONPATH':'','PYTHONDONTWRITEBYTECODE':'1'},check=True)
    archive(a.parent,[p for p in a.rglob('*')if p.is_file()],'E104-Research.zip')
    write(deliv/'SHA256SUMS',''.join(f'{sha(p)}  {p.name}\n'for p in sorted(deliv.glob('E104*'))if p.is_file()and p.suffix in ('.pdf','.zip')))
    subprocess.run(['sha256sum','--status','-c','SHA256SUMS'],cwd=deliv,check=True);sync()
if __name__=='__main__':research('pre' in sys.argv)



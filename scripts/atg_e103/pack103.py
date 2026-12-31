from zip103 import *
from core103 import profiles
def research():
    a=R/'archive/E103';a.mkdir(parents=True,exist_ok=True)
    def copy(p,k):
        dest=a/k;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,dest)
    for q,label in [(D/'atg_e103','reports'),(M,'results')]:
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
        copy(R/'resource'/(m+'.family'),root+'family.map')
        copy(R/m/'version.json',root+'version.json')
        if (base/'rules').is_file():copy(base/'rules',root+'rules')
    for folder in (R/'versions/C1/HHI/source/Lib/CommonLib/E103',R1/'versions/E2/HHI/source/Lib/CommonLib/E101'):
        for p in folder.glob('*.h'):
            if folder.name=='E101' and p.name not in ('Evidence.h','Transfer.h','Family.h','Observation.h','State.h','Mode.h','Model.h'):continue
            copy(p,'include/'+folder.name+'/'+p.name)
    for p in ['identity.json','cases.csv']:copy(R/p,'research/'+p)
    for p in [R/'maths/tariff.txt',R/'resource/bit_counts.csv',R/'teach/seal.json']:copy(p,'research/'+p.name)
    for k in ['objective.md','objective-short.md']:copy(R/k,k)
    copy(W/'lean/E103/Proof.lean','lean/Proof.lean')
    copy(T/'portable103.py','verify.py');copy(T/'smoke103.py','smoke.py')
    copy(deliv/'E103.pdf','E103.pdf')
    copy(D/'atg_e103/06_delivery.md','README.md')
    copy(W/'COPYING','COPYING')
    write(a/'SHA256SUMS',''.join(sha(p)+'  '+str(p.relative_to(a))+'\n'for p in sorted(a.rglob('*'))if p.is_file()and p.name!='SHA256SUMS'))
    subprocess.run(['sha256sum','--check','--status','SHA256SUMS'],cwd=a,check=True)
    archive(a.parent,[p for p in a.rglob('*')if p.is_file()],'E103-Research.zip')
    write(deliv/'SHA256SUMS',''.join(f'{sha(p)}  {p.name}\n'for p in sorted(deliv.glob('E103*'))if p.is_file()and p.suffix in ('.pdf','.zip')))
    subprocess.run(['sha256sum','--status','-c','SHA256SUMS'],cwd=deliv,check=True);sync()
if __name__=='__main__':research()

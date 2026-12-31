from zip102 import *
from core102 import profiles
def research():
    a=R/'archive/E102';a.mkdir(parents=True,exist_ok=True)
    def copy(p,k):
        dest=a/k;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,dest)
    for q,label in [(D/'atg_e102','reports'),(M,'results')]:
        for p in q.rglob('*'):
            if p.is_file():copy(p,label+'/'+str(p.relative_to(q)))
    for p in T.iterdir():
        if p.suffix in ('.cpp','.inc','.h','.py')and p.is_file():copy(p,'lab/'+p.name)
    for p in ['ts_results_ledger.py','ts_fixed_analyze.py','ts_fixed_workbook_analysis.py','ts_predictor_naming.py','xlsm_table_fill.py','test_ts_results_ledger.py']:
        copy(W/'scripts'/p,'calculator/'+p)
    for m in profiles:
        v=json.loads((R/m/'version.json').read_text());base=R/v['phase']/v['model'];root='models/'+m+'/'
        for i in range(20):copy(base/(str(i)+'.code'),root+str(i)+'.code')
        for e in ['rom','tight']:copy(R/'rom'/(m+'.'+e),root+'weights.'+e)
        copy(R/m/'version.json',root+'version.json')
        if m=='W1':copy(R/m/'prefix.txt',root+'prefix.txt')
    for folder in (R/'versions/W1/HHI/source/Lib/CommonLib/E102',R1/'versions/E2/HHI/source/Lib/CommonLib/E101'):
        for p in folder.glob('*.h'):
            if folder.name=='E101'and p.name not in ('Evidence.h','Transfer.h','Family.h','Observation.h','State.h','Mode.h','Model.h'):continue
            copy(p,'include/'+folder.name+'/'+p.name)
    for k in ['objective.md','objective-short.md']:copy(R/k,k)
    copy(W/'lean/E102/Proof.lean','lean/Proof.lean')
    copy(T/'portable102.py','verify.py');copy(T/'smoke102.py','smoke.py')
    copy(deliv/'E102.pdf','E102.pdf')
    copy(D/'atg_e102/06_delivery.md','README.md')
    copy(W/'COPYING','COPYING')
    write(a/'SHA256SUMS',''.join(sha(p)+'  '+str(p.relative_to(a))+'\n'for p in sorted(a.rglob('*'))if p.is_file()and p.name!='SHA256SUMS'))
    subprocess.run(['sha256sum','--check','--status','SHA256SUMS'],cwd=a,check=True)
    archive(a.parent,[p for p in a.rglob('*')if p.is_file()],'E102-Research.zip')
    write(deliv/'SHA256SUMS',''.join(f'{sha(p)}  {p.name}\n'for p in sorted(deliv.glob('E102*'))if p.is_file()and p.suffix in ('.pdf','.zip')))
    subprocess.run(['sha256sum','--status','-c','SHA256SUMS'],cwd=deliv,check=True);sync()
if __name__=='__main__':research()

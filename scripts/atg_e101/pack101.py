from zip101 import *
from inspect101 import profiles
def research():
    case=R/'archive/E101';case.mkdir(parents=True,exist_ok=True)
    def copy(a,f):
        p=case/f;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a,p)
    for q in [D/'atg_e101',M]:
        for p in q.rglob('*'):
            if p.is_file():copy(p,('reports/'if q!=M else 'results/')+str(p.relative_to(q)))
    for p in T.iterdir():
        if p.suffix in ('.cpp','.inc','.h','.py')and p.is_file():copy(p,'lab/'+p.name)
    for p in ['ts_results_ledger.py','ts_fixed_analyze.py','ts_fixed_workbook_analysis.py','ts_predictor_naming.py','xlsm_table_fill.py','test_ts_results_ledger.py']:
        copy(W/'scripts'/p,'calculator/'+p)
    for m,(t,k,code,width) in profiles.items():
        for i in range(20):copy(R/t/k/(str(i)+'.code'),f'weights/{m}/{i}.code')
        copy(R/'rom'/(m+'.rom'),'rom/'+m+'.rom')
    copy(R/'rom/summary.csv','rom/summary.csv')
    for p in (W/'source/Lib/CommonLib/E101').glob('*.h'):
        if p.name in ['Evidence.h','Observation.h','Family.h','Transfer.h']:copy(p,'include/CommonLib/E101/'+p.name)
    copy(W/'lean/E101/Proof.lean','lean/Proof.lean')
    copy(T/'portable101.py','verify.py');copy(T/'rom101.py','rom101.py')
    copy(deliv/'E101.pdf','E101.pdf')
    copy(D/'atg_e101/04_delivery.md','README.md')
    copy(W/'COPYING','COPYING')
    write(case/'SHA256SUMS',''.join(sha(p)+'  '+str(p.relative_to(case))+'\n'for p in sorted(case.rglob('*'))if p.is_file()and p.name!='SHA256SUMS'))
    subprocess.run([sys.executable,'-B',case/'verify.py'],cwd=case,check=True,env=dict(clean(),PYTHONPATH=''))
    subprocess.run(['sha256sum','--check','--status','SHA256SUMS'],cwd=case,check=True)
    archive(case.parent,[p for p in case.rglob('*')if p.is_file()],'E101-Research.zip')
    write(deliv/'SHA256SUMS',''.join(f'{sha(x)}  {x.name}\n' for x in sorted(deliv.glob('E101*'))if x.is_file()and x.suffix in ('.pdf','.zip')))
    subprocess.run(['sha256sum','--status','-c','SHA256SUMS'],cwd=deliv,check=True)
    sync()
if __name__=='__main__':research()

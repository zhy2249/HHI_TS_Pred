from hub import *
import zipfile,sys,os
deliv=R/'delivery';deliv.mkdir(exist_ok=True)
def archive(root,items,output):
    f=deliv/output
    with zipfile.ZipFile(f.with_suffix('.zip.pending'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        for p in sorted(items):
            if p.is_file():
                assert not p.is_symlink() and p.suffix not in ['.yuv','.bin','.log','.so','.o','.a','.exe','.pyc','.out','.rbsp']
                z.write(p,p.relative_to(root))
    f.with_suffix('.zip.pending').replace(f)
    with zipfile.ZipFile(f)as z:assert z.testzip()is None
    print(f.name,len(items),f.stat().st_size,sha(f),flush=True)
def sources_only():
    for name in ['U3p','U3','U2','A0']:
        base=R/'versions'/name;hh=base/'HHI'
        checks=hh/'E10-SHA256SUMS';assert sha(checks)==json.loads((base/'identity.json').read_text())['pack']
        maps=[h.split('  ',1)for h in checks.read_text().splitlines()]
        assert all(sha(hh/q)==h for h,q in maps)
        files=[hh/q for h,q in maps]+[checks]
        assert set(files)=={p for p in hh.rglob('*')if p.is_file()}
        archive(base,files,'E10-'+name+'-HHI.zip')
        if name in ['U3','U3p']:archive(hh,[p for p in files if p.is_relative_to(hh/'source')],'E10-'+name+'-source.zip')
    sync()
def research():
    case=R/'archive/E10';case.mkdir(parents=True,exist_ok=True)
    def copy(a,f):
        p=case/f;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a,p)
    for q in [D/'atg_e10',M]:
        for p in q.rglob('*'):
            if p.is_file():copy(p,('reports/'if q!=M else 'results/')+str(p.relative_to(q)))
    for p in T.iterdir():
        if p.suffix in ('.cpp','.inc','.h','.py')and p.is_file():copy(p,'lab/'+p.name)
    for p in ['ts_results_ledger.py','ts_fixed_analyze.py','ts_fixed_workbook_analysis.py','ts_predictor_naming.py','xlsm_table_fill.py','test_ts_results_ledger.py']:
        copy(W/'scripts'/p,'calculator/'+p)
    for tag in ['U1','U2','U3','U3control','A0']:
        for p in (R/tag).glob('*/*'):
            if p.is_file()and p.suffix in ('.fsm','.trees','.bound'):
                copy(p,'weights/'+str(p.relative_to(R)))
    for p in ['Rows.inc','Family.h','Observation.h','Evidence.h']:
        copy(W/'source/Lib/CommonLib/E10'/p,'core/'+p)
    copy(W/'lean/E10/Interval.lean','lean/Interval.lean')
    copy(T/'portable.py','verify.py');copy(deliv/'E10.pdf','E10.pdf')
    copy(D/'atg_e10/05_delivery.md','README.md')
    copy(W/'COPYING','COPYING')
    write(case/'SHA256SUMS',''.join(sha(p)+'  '+str(p.relative_to(case))+'\n'for p in sorted(case.rglob('*'))if p.is_file()and p.name!='SHA256SUMS'))
    subprocess.run([sys.executable,'-B',case/'verify.py'],cwd=case,check=True,env=dict(clean(),PYTHONPATH=''))
    subprocess.run(['sha256sum','--check','--status','SHA256SUMS'],cwd=case,check=True)
    archive(case.parent,[p for p in case.rglob('*')if p.is_file()],'E10-Research.zip')
    write(deliv/'SHA256SUMS',''.join(f'{sha(x)}  {x.name}\n' for x in sorted(deliv.glob('E10*'))if x.is_file()))
    subprocess.run(['sha256sum','--status','-c','SHA256SUMS'],cwd=deliv,check=True)
    sync()
if __name__=='__main__':
    if sys.argv[1]=='sources':sources_only()
    if sys.argv[1]=='study':research()

from package7 import *
import shutil,re,os
D=proj/'docs/experiments';analysis=D/'atg_tq7';R=D/'results/atg_tq7'
U=f/'material'/'TQ7'
def prepare():
 U.mkdir(exist_ok=True,parents=True)
 for a,b in [(R,U/'tables'),(analysis,U/'notes')]:shutil.copytree(a,b,dirs_exist_ok=True)
 for a in ['scripts','lab','frozen','logs']:(U/a).mkdir(exist_ok=True)
 for a in ['ts_results_ledger.py','ts_fixed_analyze.py','ts_fixed_workbook_analysis.py','ts_predictor_naming.py','xlsm_table_fill.py']:shutil.copy(proj/'scripts'/a,U/'scripts'/a)
 for a in ['verify_tables.py','reproduce.py','modelcheck.py']:shutil.copy(f/a,U/a)
 for a in ['TQ7.md','TQ7.patch','TQ7-C2.patch']:shutil.copy(deploy/a,U/a)
 for a in ['banks.npz','stencils.npz','model/n2.npz','TQ7Weights.inl','TQ7Inverse.inl']:shutil.copy(f/a,U/'frozen'/P(a).name)
 shutil.copy(f/'c2/HHI/source/Lib/CommonLib/DepQuant.cpp',U/'frozen/DepQuant.cpp')
 for name in '''bank7 fields7 measure7 stats7 proxy7 redo7 net7 more7 sub7 patch7 pair7 cost7 integer7 oracle7 fees validate7 exact7 cell7 lift7 contrast7 axis7 masks7 peel7 orient7 rank7 edge7 slope7 lattice7 select7 tiles7 patcher7 exchange7 rates7 endpoint7 light7 prepare7 launch7 native7 small7 results7 long7 evalC2 bench7 repeat7 tally7 off7 checks7'''.split():
    name+='.py';s=(f/name).read_text()
    if 'from checkpoint7 import encode_at' in s:s=s.replace('from checkpoint7 import encode_at','''def encode_at(d,argv,env):
 with (d/'enc.log').open('wb')as fp:subprocess.run(argv,cwd=d,env=env,stdout=fp,stderr=fp,check=True)''')
    (U/'lab'/name).write_text(s)
 for name in ['pass7.h','stats.inc','proxy7.h','sub7.inc','oracle7.h','slope.inc','lattice.inc','border.inc','patcher7.h','tariff.inc']:shutil.copy(f/name,U/'lab'/name)
 for tag in ('fullres','pilot'):
    for row in csvread(f/(tag+'_signals.csv')):
        k=row['key'];mode=row['method'];md=feedback4.info(k)
        d=U/'logs'/tag/k/mode;d.mkdir(parents=True,exist_ok=True)
        path=(f/'native' if tag=='fullres'else f/'center')/k/('ref'if mode=='Current'else mode)
        for name in ('enc.log','decode.log'):
            fn=path/name
            if tag=='fullres' and mode=='Current':fn=md['log'] if name=='enc.log'else H0/k/'C2/decode0.log'
            lines=[x for x in fn.read_text(errors='replace').splitlines()if x.startswith(('NextSoftware2:','POC ',' Total Time:','EXPERIMENT:','TOOL CFG:','\tTotal Frames')) or re.match(r'^\s*3\s+a\s+',x)]
            assert len([v for v in lines if 'MD5:' in v])==3,(fn,lines[:1])
            (d/name).write_text('\n'.join(lines)+'\n')
 (U/'README.md').write_text((f/'handbook.md').read_text())
def archive():
 items=sorted(('TQ7/'+str(a.relative_to(U)),a)for a in U.rglob('*') if a.is_file() and '__pycache__'not in str(a))
 meta=mkzip('TQ7-materials.zip',items)
 print(meta)
if __name__=='__main__':
 H0=f/'native';prepare()
 subprocess.run([sys.executable,'verify_tables.py'],cwd=U,check=True)
 subprocess.run([sys.executable,'modelcheck.py'],cwd=U,check=True)
 archive()

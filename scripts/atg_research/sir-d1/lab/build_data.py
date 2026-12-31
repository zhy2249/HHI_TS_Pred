from base import *
def run(script):
 subprocess.run([sys.executable,'-B','lab/'+script+'.py'],cwd=root,check=True)
def program(name,dest=None):
 exe=work/name
 subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-ffp-contract=off','lab/'+name+'.cpp','-o',exe],cwd=root,check=True)
 if dest:
  with (t/(dest+'.csv')).open('w')as f:subprocess.run([exe],cwd=root,stdout=f,check=True)
 else:subprocess.run([exe],cwd=root,check=True)
if __name__=='__main__':
 if not(q/'tables/proof.csv').is_file():raise SystemExit('Existing local numeric event tables required. Use recheck.py for portable verification.')
 for s in ['load_inputs','reference','quotient','lifetime','fused_design','replacement','packing','interval']:run(s)
 program('observations');program('scales','scales')
 for s in ['value','choices','fused','joint','posterior','intstate']:program(s)
 for s in ['means','summarize','fused_eval','join','evidence','adapt_eval','paired']:run(s)
 program('pair_check')
 for s in ['verify','bvi','results','sensitivity','narrative','book']:run(s)

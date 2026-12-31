"""Copy the source into a fresh standalone directory and select exactly one frozen identity."""
from core import *
import argparse
def main():
 choices={r['method']:r for r in rows(tables/'methods.csv')}
 choices['off']=dict(id=0,scope=-1,startup='Current fallback')
 p=argparse.ArgumentParser()
 p.add_argument('method',choices=choices);p.add_argument('dir',type=Path,help='a NEW project root')
 o=p.parse_args();r=choices[o.method];out=o.dir.resolve()
 if out.exists()or proj.resolve()in out.parents:raise ValueError('select a new directory outside HHI')
 shutil.copytree(proj,out,ignore=shutil.ignore_patterns('build','lib','bin','.git'))
 f=out/'source/Lib/CommonLib/TypeDef.h'
 t=replace(f.read_text(),'#define JVET_BJUT_ATG_E10_ST1 1\n','#define JVET_BJUT_ATG_E10_ST1 '+str(r['id'])+'\n')
 t=replace(t,'#define JVET_BJUT_ATG_E10_ST1_SCOPE -1\n','#define JVET_BJUT_ATG_E10_ST1_SCOPE '+str(r['scope'])+'\n')
 put(f,t);print(r['startup']);print('HHI_JOBS=2 make -C',shlex.quote(str(out)),'-j')
if __name__=='__main__':main()

from core import *
from pack import payload,signal,count
E=p/'e10-r0123';N=p/'e10-n65423';S=p/'e10-st2'
cat={r['case']:r for r in rows(meta/'catalog.csv')}
bvi=rd(meta/'bvi.json');cases=rd(meta/'inputs.json')
assert len(bvi)==137 and len(cat)==16 and not set(bvi)&set(cat)
assert not any(any(s in k for s in ['Johnny','BQMall'])for k in bvi)
banks={6:[3,4,5],2:[2],5:[11,12,13],3:[6,7]}
task={j:t for t,v in banks.items()for j in v}
keys=list(task)
roles=rows(tables/'capture.csv')
features=rows(tables/'features.csv')
assert len(features)==462
def cache(k):return root/'cache'/k
def event(k):return S/'traces'/k/'events.dat'
def base(k):
 f=Path(cases[k]['file'])
 assert sha(f)==cat[k]['source'] and sha(cases[k]['log'])==cat[k]['log']
 return f
def baseline(t,k):return E/'streams'/('R0_G3_N'+str(t))/(k+'.bin')
def logcase(k):return root/'log'/k
def med(f):return stats.median(f)
def uniq(x,*args):
 d={tuple(r[a]for a in args):r for r in x}
 assert len(d)==len(x);return d
def buildobj(src,t,n,out,flags=[]):
 C=E/'HHI/build/vscode-r/source/Lib'/t/'CMakeFiles'/(t+'.dir')/'flags.make'
 opts=sum([shlex.split(l.split(' = ')[1])for l in C.read_text().splitlines()if l.startswith('CXX_')],[])
 opts=[a.replace(str(E/'HHI/source'),str(src))for a in opts]
 subprocess.run(['g++','-I'+str(E/'HHI/thirdparty/sadl'),*opts,*flags,'-c',src/'Lib'/t/(n+'.cpp'),'-o',out],check=True)
def linknew(app,objs,out):
 w=E/'HHI/build/vscode-r/source/App'/app
 cmd=shlex.split((w/f'CMakeFiles/{app}.dir/link.txt').read_text())
 i=cmd.index('-o');cmd[i+1]=out;cmd[i:i]=objs
 subprocess.run(cmd,cwd=w,check=True)


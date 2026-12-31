from core import *
v5=p/"e10-n1v5";v4=p/'e10-splitv4';er=p/'e10-r0123';ab=p/'e10-ma1';s2=p/'e10-st2';s1=p/'e10-st1'
models=root/'models';cm=proj/'source/Lib/CommonLib';traces=root/'traces';pub=root/'release';report=root/'report';bin0=root/'bin'
src=root/"seed/source";oldcm=src/"Lib/CommonLib"
bvi=rd(meta/'bvi.json');cases=rd(meta/'inputs.json');cat={r['case']:r for r in rows(meta/'catalog.csv')}
ids=list(bvi);ev=list(cat);cfgs=['LB','RA'];dev={2,8,12,17,25,28}
def role(k):return 'test' if k in cat else 'dev' if int(k[:2]) in dev else 'fit'
def read(k):return rows(tables/(k+'.csv'))
def ix(a,*keys):
 d={tuple(x[k]for k in keys):x for x in a};assert len(a)==len(d);return d
def flags(t='CommonLib',ref=proj):
 lib='CommonLib' if t=='CommonAnalyserLib'else t
 c=ref/f'build/vscode-r/source/Lib/{lib}/CMakeFiles/{t}.dir/flags.make'
 return sum([shlex.split(u.split(' = ')[1])for u in c.read_text().splitlines()if u.startswith('CXX_')],[])
def bind(app,objs,dest,ref=proj):
 x=ref/'build/vscode-r/source/App'/('DecoderApp' if app=='DecoderAnalyserApp'else app);args=shlex.split((x/f'CMakeFiles/{app}.dir/link.txt').read_text());args[args.index('-o')+1]=str(dest);args[args.index('-o'):args.index('-o')]=[str(i)for i in objs]
 subprocess.run(args,cwd=x,check=True)
assert len(bvi)==137 and len(cat)==16 and len({s[:2] for s in bvi})==29
assert all(v['sequence']not in s['seq']for s in bvi.values()for v in cat.values())
def code(i):return 0xa600+i if i else 0
def origin(k):return bvi[k] if k in bvi else cases[k]
def verifym1():
 assert sha(oldcm/'E10Models.inl')=='c6a5c5cbc4dead9c728d472f71984011b350c06d3c25ee194e097acba2d7500f'
def patch(rel,fn):
 t=proj/'source'/rel
 put(t,fn((src/rel).read_text()))

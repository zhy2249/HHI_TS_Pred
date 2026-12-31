from core import *
T=p/'e10-nj3';X=p/'e10-r1-split';G=p/'e10-nj2';W=p/'e10-mixed/HHI_TS_pred'
L=p/'e10-n1-joint';Y=p/'e10-r1-splitflag';S=p/'e10-st2'
release=root/'release';data_dir=W/'docs/experiments/results/atg_e10_mixed'
F=[6,7,8,11,12,14,15,16,17,18,19];active=[f for f in F if f!=12]
tags={6:'预测模式',7:'运动相关语法',8:'根 CBF',11:'系数组显著性',12:'系数显著性',14:'LFNST 索引',15:'变换工具及色度 QP',16:'符号预测标志',17:'变换跳过残差',18:'滤波与控制',19:'其他语法'}
def get(n):return rows(tables/(n+'.csv'))
def nj(n):return rows(T/'tables'/(n+'.csv'))
def idx(lst,*cols):
 d={tuple(x[c] for c in cols):x for x in lst};assert len(d)==len(lst);return d
def qlabel(f):return 'Q%02d'%f
def bitmask(vals):return sum(1<<g for g in vals)
bvi=idx(nj('modes'),'id')
layout=list(map(int,bvi['386',]['route'].split()))
assert layout==[2]*4+[1]*6+[50]*3+[5]*4+[1]*4
assert sha(proj/'source/Lib/CommonLib/E10Models.inl')=='1664710edba8e8e12f2fd3205b7d4e785cb5a4398dd5f7096b6bb22ce64347e6'
cases={r['case']:r for r in nj('cases')};cfgs=['LB','RA']
main=[k for k,d in cases.items()if d['window']=='main']
assert len(main)==16 and len(cases)==64
def scheme():
 owners=list(map(int,(X/'metadata/3_families.txt').read_text().split()))
 s=(proj/'source/Lib/CommonLib/E10Models.inl').read_text().split('unsigned State::additive(',1)[1].split('  default: return raw;',1)[0]
 terms={};spec=[]
 def ids(s):return set(map(int,re.findall(r'weight<\d+>\((\d+),',s))) | {292+int(x) for x in re.findall(r'fullScore\[(\d+)\]\[',s)}
 for m in re.finditer(r'^  case (\d+):([\s\S]*?)(?=^  case |\Z)',s,re.M):terms[int(m[1])]=m[2]
 for f in F:
  rows0=ids(terms.get(f,''));assert rows0=={j for j,g in enumerate(owners) if g==f}
  small=ids(terms.get(f,'').split('if (shortPath)')[0]);assert small<=rows0
  spec.append(dict(f=f,tag=qlabel(f),title=tags[f],n=len(rows0),short=len(small),bytes=sum(32 if i<292 else 64 for i in rows0),indices=' '.join(map(str,sorted(rows0)))))
 assert sum(q['n']for q in spec)==150 and sum(q['bytes']for q in spec)==5952
 combos=dict(A=[6,7,11,14],B=[6,7,11,14,16],C=[6,7,11,14,16,19],D=[6,7,8,11,14,15,16,19])
 modes=[]
 def add(number,name,k,keep,fl,f=0):
  mask=bitmask(fl);w=bvi[str(number),]['sps']if number==386 else ('none'if number==0 else f'0x{0xbe00+number-454:04X}')
  n=sum(r['n']for r in spec if r['f']in fl);size=sum(r['bytes']for r in spec if r['f'] in fl)
  modes.append(dict(id=number,name=name,sps=w,role=k,f=f,base=int(keep),q=' '.join(qlabel(i) for i in sorted(fl)),mask=mask,nQ=n,bytesQ=size,n=n+204*keep,weight_B=size+7360*keep))
 add(0,'Current','base',False,[]);add(386,'Full','ref',True,active);add(455,'Empty','signal',False,[])
 add(456,'Q','joint',False,active);add(457,'N','six',True,[])
 for k,(pref,keep,minus) in enumerate([('',False,False),('Full-',True,True),('Q-',False,True),('N+',True,False)]):
  for j,f in enumerate(active):add(458+10*k+j,pref+qlabel(f),['solo','drop','qdrop','add'][k],keep,[g for g in active if g!=f] if minus else [f],f)
 for j,(name,fl)in enumerate(combos.items()):
  add(498+2*j,'Set'+name,'group',False,fl)
  add(499+2*j,'N+Set'+name,'groupN',True,fl)
 return spec,modes
spec,menu=scheme();byname={q['name']:q for q in menu}
aliases={'Q12':'Current','Full-Q12':'Full','Q-Q12':'Q','N+Q12':'N'}
def real(s):return aliases.get(s,s)
def route(q):
 return (layout[:20]if q['base']else [0]*20)+[int(bool(q['mask']))]
def dest(name,k):return root/'streams'/k/(real(name)+'.bin')


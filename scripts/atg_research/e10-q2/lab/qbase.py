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
def q1(n):return rows(B/'tables'/(n+'.csv'))
def qlabel(f):return 'Q%02d'%f
def bitmask(vals):return sum(1<<g for g in vals)
bvi=idx(nj('modes'),'id')
layout=list(map(int,bvi['386',]['route'].split()))
assert layout==[2]*4+[1]*6+[50]*3+[5]*4+[1]*4
B=p/'e10-q1'
origin=B/'HHI';lib=origin/'source/Lib'; inl=(lib/'CommonLib/E10Models.inl').read_text()
assert sha(lib/'CommonLib/E10Models.inl')=='1664710edba8e8e12f2fd3205b7d4e785cb5a4398dd5f7096b6bb22ce64347e6'
cases={r['case']:r for r in nj('cases')};cfgs=['LB','RA']
main=[k for k,d in cases.items()if d['window']=='main']
assert len(main)==16 and len(cases)==64

E=p/"e10-r0123";W0=rd(E/"metadata/bvi.json")
prior={q["case"]:q for q in rows(G/"tables/bvi.csv")}
assert len(prior)==137

from twentynine import *
import itertools
import numpy as np
def setup(save=True):
 src=[q for q in co.values()if q['part']=='train']
 assert len(src)==77 and len({q['seq'] for q in src})==19
 names=list(by(src,lambda r:r['seq']))
 x=np.zeros((19,6),int)
 for v in src:
  j=names.index(v['seq']);g=0 if v['cfg']=='LB'else 1
  x[j,g]+=int(v['regular']);x[j,g+2]+=1;x[j,g+4]=1
 u=np.asarray(list(itertools.combinations(range(19),9)),dtype=np.int8)
 m=x[u].sum(1);t=x.sum(0);g=abs(2*m-t)
 eligible=(g[:,2:4].sum(1)==1)&(g[:,5]==1)
 score=(g[:,:2]/t[:2]).max(1)
 a=set(u[np.argmin(np.where(eligible,score,100.))])
 assert len(a)==9
 ids=lambda v:[i for i,q in enumerate(src)if (names.index(q['seq'])in a)==v]
 pair={(q['seq'],q['qp'],q['cfg']):i for i,q in enumerate(src)}
 pairs=[(i,pair[(r['seq'],r['qp'],'RA')])for i,r in enumerate(src)if r['cfg']=='LB'and(r['seq'],r['qp'],'RA')in pair]
 groups={'Full':list(range(77)),'A':ids(True),'B':ids(False),'A2':ids(True)*2,'B2':ids(False)*2,'OnlyLB':[r[0]for r in pairs],'OnlyRA':[r[1]for r in pairs]}
 assert set(ids(False)).isdisjoint(ids(True))and len(ids(False))+len(ids(True))==77
 assert {src[j]['seq']for j in groups['A']}.isdisjoint({src[j]['seq']for j in groups['B']})
 rows=[];membership=[]
 for k,y in groups.items():
  select=[src[i]for i in sorted(set(y))]
  rows.append(dict(name=k,clips=len({r['seq']for r in select}),streams=len(select),epochs=12,updates=12*((len(y)+3)//4),LB=sum(int(r['regular'])for r in select if r['cfg']=='LB'),RA=sum(int(r['regular'])for r in select if r['cfg']=='RA'),repeat=len(y)//len(select)))
  for i in sorted(set(y)):
   v=src[i];membership.append(dict(name=k,i=v['i'],seq=v['seq'],cfg=v['cfg'],qp=v['qp'],regular=v['regular'],copies=y.count(i)))
 if save:
  save29('split_plan',rows);save29('split_ids',membership)
  assert sorted(int(r['i'])for r in src)==[int(q['i'])for q in src]==[int(v['i'])for v in tab28('dynamic_train')]
  txt=(lab29/'pace29.cpp').read_text()
  txt=txt.replace('int config,int epochs){','int config,int epochs,string owner,vector<int>list){').replace('vector<int>list(v.size());iota(list.begin(),list.end(),0);','')
  txt=txt.replace('string name="R"+to_string(config)+"e"+to_string(epoch);','if(epoch!=epochs)return;string name="S"+owner;')
  txt=txt.replace('for(int j=1;j<argc;j++)learn(v,stoi(argv[j]),12);','\n '.join('learn(v,1,12,"'+k+'",{'+','.join(map(str,t))+'});'for k,t in groups.items()))
  put(lab29/'splits29.cpp',txt)
  b=(lab29/'merge29.cpp').read_text().replace(' Sim(){',' Sim(string owner){').replace('string arm=L==1?"R1e12":"R0e12";','string arm="S"+owner;').replace('name="V"+to_string(L)+to_string(S)+to_string(A);','name=owner;')
  i=b.index('  Sim<1,0,true>');j=b.index('  Measure w;',i)
  b=b[:i]+'  Sim<1,6,false> v[]={'+','.join('Sim<1,6,false>("'+k+'")' for k in groups)+'};\n'+b[j:]
  b=b.replace('act(a);act(b);act(c);act(d);act(e);act(f);','for(auto&arm:v)act(arm);').replace('report(a);report(b);report(c);report(d);report(e);report(f);','for(auto&arm:v)report(arm);').replace('/merge.csv','/split.csv')
  put(lab29/'hold29.cpp',b)
 else:
  for k,r in [('split_plan',rows),('split_ids',membership)]:assert tab29(k)==[{i:str(v)for i,v in y.items()}for y in r]
 return rows
if __name__=='__main__':
 for r in setup():print(r)

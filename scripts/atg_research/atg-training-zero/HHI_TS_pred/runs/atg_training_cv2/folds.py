"""Z1 two-fold follow-up. Keep all frames and all QPs for one title on one side."""
from pathlib import Path
import sys,os
F=Path(__file__).resolve().parent
Z1=F.parent/'atg_training_zero'
sys.path.insert(0,str(Z1))
from bank import *
import zipfile,tempfile
from functools import lru_cache
import recode as codec
tags = {1:'VRM-L',2:'W1',3:'J3-Add'}
groups = {'I':('BasketballDrill','PartyScene','FourPeople','KristenAndSara'),'II':('BQMall','RaceHorsesC','Johnny')}
category = dict.fromkeys(['BasketballDrill','BQMall','PartyScene','RaceHorsesC'],'C')
category.update(dict.fromkeys(['FourPeople','Johnny','KristenAndSara'],'E'))
membership={name:fold for fold,names in groups.items()for name in names}
assert len(membership)==7 and set(membership)==set(category) and sum(map(len,groups.values()))==7
opposite={'I':'II','II':'I'}
def keys():
 d={}
 paths={l.split()[1]:P(l.split()[3])for l in (A/'files.txt').read_text().splitlines()}
 for r in csvread(A/'cases.csv'):
    if r['scope']not in ('history','dev32','unseen32') or r['frames']!='32' or r['title']not in membership:continue
    k=r['case'];base=paths[k];t=r['title']
    d[k]=dict(cfg='LB',title=t,start=int(r['start']),n=32,q=int(r['qp']),file=base/'input.bin',log=base/'encode.log',digest=r['sha256'],kind='legacy',ip=-1)
 for title,ss in (('BasketballDrill',192),('PartyScene',96),('BQMall',256),('RaceHorsesC',128),('Johnny',64)):
    for q in old.qps:
        k=f'RA_{title}_s{ss}_n33_q{q}'
        if k in old.cases:
            d[k]=old.cases[k].copy();continue
        ref=old.TS/k/'reference';item=load(ref/'ok.json');p=ref/item['attempt']
        sig=item['signature'];ip=int(next(s for s in sig['flags']if 'IntraPeriod'in s).split('=')[1])
        assert sig['tree']=='6d0082bf83a83b4e286d80cffacb7cd1a6adaa93'and sig['role']=='reference'
        assert [sig[f] for f in ('sequence','start','frames','qp')]==[title,ss,33,q]
        assert sha(p/'encode.log')==item['outputs']['encode.log']
        d[k]=dict(cfg='RA',title=title,start=ss,n=33,q=q,file=p/'stream.bin',log=p/'encode.log',digest=item['outputs']['stream.bin'],kind='RA_reference',ip=ip)
 for k,z in d.items():
    z.update(fold=membership[z['title']],cl=category[z['title']])
    z.pop('role',None)
    assert z['cfg'] in ('LB','RA') and z['q'] in old.qps and z['digest']
 assert len(d)==len({z['digest']for z in d.values()})==48
 assert Counter(z['fold']for z in d.values())=={'I':24,'II':24}
 assert set(tuple(sorted(v['q'] for v in d.values()if v['cfg']==a and v['title']==b))
            for a,b in {(x['cfg'],x['title'])for x in d.values()})=={tuple(old.qps)}
 return dict(sorted(d.items()))
data=keys()
tool=Z1/'clean/HHI/bin/release/CabacModelTraining'
orig=Z1/'clean/HHI/source/Lib/CommonLib/E10ModelWeights.inl'
refbin=P.home()/'HHI/HHI_TS_pred/build/retrained-cabac-20261211-verified/reference-bin'
refdec=refbin/'DecoderApp'
plan=F/'plan.csv'
@lru_cache(None)
def digest(p):return sha(p)
def traceprogram(g):return Y/f'seed/{g}/CabacModelCollect'
@lru_cache(None)
def locked():
 v=load(F/'lock.json')
 assert v['plan']==sha(plan)and v['tool']==sha(tool) and v['source']==sha(orig)
 assert v['refdec']==digest(refdec)
 return v
def model(g,fold):return F/f'models/{fold}/{g}'
def part(fold):return [k for k in data if data[k]['fold']==fold]
def freeze():
 assert sha(refdec)=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
 assert sha(tool)=='e65c109ca42b45b449c1f1545702235524b3673d071a18662e20a758eac64c90'
 assert sha(orig)=='f756979468b02361fba54affa4ff83b3af23a8990b460252b2c7d674db0f0ce6'
 names=[]
 ids=[]
 for k,z in data.items():
    src,md=old.checks(z)
    names.append(dict(case=k,member=z['fold'],trained_on=opposite[z['fold']],config=z['cfg'],cl=z['cl'],sequence=z['title'],qp=z['q'],start=z['start'],n=z['n'],ip=z['ip'],anchor=z['digest'],bits=old.count(src),source=z['kind']))
 for g in (1,2,3):
    loc=Z1/f'compile{g}/source/Lib/CommonLib'
    assert f'#define JVET_BJUT_ATG_E10 {g}'in (loc/'TypeDef.h').read_text()
    assert sha(loc/'E10Models.inl')==sha(H/'source/Lib/CommonLib/E10Models.inl')and sha(loc/'E10ModelWeights.inl')==sha(orig)
    for fold in groups:
        ids.append(dict(group=g,fit=fold,fit_keys=part(fold),test_keys=part(opposite[fold])))
        assert set(part(fold)).isdisjoint(part(opposite[fold]))
        assert {data[k]['title']for k in part(fold)}.isdisjoint(data[k]['title']for k in part(opposite[fold]))
        for role,owner in [('train',fold),('test',opposite[fold])]:
            synced(F/f'manifests/{fold}/{role}{g}.tsv',''.join(f"{role}\t{data[k]['cfg']}\t1\t../../traces/{g}/{k}.cmt\n"for k in part(owner)))
 write(plan,names)
 spec=dict(id='CabacModelTraining-Z1-CV2',parent='1c68e43',plan=sha(plan),source=sha(orig),structure=sha(H/'source/Lib/CommonLib/E10Models.inl'),
   anchor='retrained Current 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93',refdec=sha(refdec),tool=sha(tool),collectors=[sha(traceprogram(g))for g in (1,2,3)],
   inputs=ids,recipe=['fit','--from-zero','--balance-labels','--passes','6','--ridge','2','--smooth','180','--integer-passes','1'],
   scope='Use every title exactly once in out-of-fold evaluation, never fit it in its scoring model. No tuning, no validation-based selection. Freeze both folds before scoring. LB 7 primary, RA 4C+Johnny separate. Compare Current, original M1, cross and same-title resubstitution control. Equal per-title BD, no averaging fold means when sizes differ. Full stream minus SEIs. Z1 historical addresses and hyperparameters held fixed. No new full runs.')
 p=F/'lock.json'
 if p.exists():assert load(p)==spec
 else:save(p,spec)
 print('LOCK',sha(p),len(names),[(f,len(part(f)),sum(data[k]['n']for k in part(f)))for f in groups],flush=True)
if __name__=='__main__':freeze()

from hold import *
from assess import KLIST
from collections import defaultdict
def summ(k):
 folder='m1' if k in keys else 'validation'
 flag='main' if k in keys else 'other'
 path=R/folder/k;a=read(path/'blocks.csv');v=read(path/'entry.csv')
 sig=jsonfile(path/'receipt.json');B=int(cat[k]['bits'])
 assert sig['hash']==cat[k]['sha256']
 assert len(a)==jsonfile(R/'anchors'/k/'receipt.json')['blocks']and len(a)==len({row['id']for row in a})
 fields='splices nwords invalid lost nEdges G1 last early forced threshold withoutLast G2 G3 G4 G5 raw rawReal rawRegret rawEarly deltaD deltaR eqD fromOriginal entry0 hit sameSupportHit nCheap low high'.split()+['K'+str(m)for m in KLIST]+['within'+str(m)for m in [1,2,4,8]]+['replay'+str(m)for m in [1,2,4,8]]
 def group(rows,nm):
    n=len(rows)
    out=dict(case=k,split=flag,part=nm,n=n,bits=B)
    sums={s:sum(float(r[s])for r in rows)for s in fields}
    for s0,s1 in [('early','G3'),('last','G2')]:assert sums[s0]<=sums[s1]+.0001
    assert abs(sums['early']+sums['deltaR']+sums['eqD'])<1.e-5
    t=sums['early']
    out.update(**sums)
    for col in ('G1','last','G2','early','forced','threshold','G3','G4','G5','K8','rawReal','low','high','raw','fromOriginal'):
        out[col+'_pct']=100*sums[col]/B
    out['G2K8_pct']=out['G2_pct']+out['K8_pct']
    out['G1earlyGap_pct']=out['G1_pct']+100*sums['withoutLast']/B
    out['earlyThroughReflow_pct']=out['early_pct']+out['forced_pct']
    out['fracSupport']=1-sums['sameSupportHit']/sums['hit']if sums['hit']else 0
    for col in ['K'+str(m)for m in KLIST]+['within'+str(m)for m in [1,2,4,8]]:
        out[col+'_capture']=100*sums[col]/t if t>1.e-8 else 0
    return out
 g=[group(a,'all')]
 for part,test in [('POC0',lambda z:int(z['poc'])==0),('POC12',lambda z:int(z['poc'])!=0),('DCT',lambda z:int(z['type'])==0),('NST',lambda z:0<int(z['type'])<4),('MTS',lambda z:int(z['type'])>4),('K1',lambda z:int(z['K'])==1),('K2_7',lambda z:2<=int(z['K'])<=7),('K8_15',lambda z:8<=int(z['K'])<=15),('K16',lambda z:16<=int(z['K'])),('BIF',lambda z:z['bif']=='1'),('nonBIF',lambda z:z['bif']=='0')]:
    g.append(group([v for v in a if test(v)],part))
 t=g[0]
 sig.update(n=len(a),matched=len(a),visits=len(v),ambiguity=sum(int(y['distinct'])>1 for y in a),case=k)
 keep={x:sig[x]for x in ['case','n','matched','visits','ambiguity','app','hash','recon','table']}
 keep.update(captured=sum(int(x['nwords'])for x in v),pruned=sum(int(x['lost'])for x in v),changedSource=sum(int(x['srcDiff'])>0 for x in v))
 print(k,len(a),len(v),*[round(t[s],5)for s in ['G1_pct','last_pct','early_pct','forced_pct','threshold_pct','G3_pct','G5_pct','K8_pct','G2K8_pct','raw_pct','rawReal_pct','low_pct','high_pct','fracSupport']])
 # For the structural histograms a single visit contributes 1/M_i after identical observed outcomes are removed.
 vals=defaultdict(dict)
 for z in v:
    ident=tuple(t for s,t in z.items()if s!='visit')
    vals[int(z['id'])][ident]=z
 by=defaultdict(lambda:[0.,0.])
 seen=[];count=0
 for i,c in vals.items():
    for z in c.values():
        if not int(z['hit']):continue
        w=1./len(c)
        j,ham,hm,L,K,gap,sur,rank=[float(z[q])for q in ('stage','ham','dnz','L','K','margin','priority','winnerRank')]
        win=float(z['early'])
        same=z['firstEnd']==z['winEnd']
        desc={'stage':'1-3'if j<=3 else'4-15'if j<=15 else'16+', 'Hamming':'1'if ham==1 else'2'if ham==2 else'3'if ham==3 else'4'if ham==4 else'5+','supp':'yes'if hm else'no','terminal':'same' if same else 'other','kind':z['kind'],'last':'move'if z['newL']!=z['L']else'keep','changeK':'same'if z['newK']==z['K']else'other','rank':'1'if rank==1 else'2-4'if rank<=4 else'5-8'if rank<=8 else'9+','span':'short'if int(z['hi'])-int(z['lo'])<=4 else'long','short':'pair2'if ham==2 and int(z['hi'])-int(z['lo'])==2 else'other'}
        for key,tag in desc.items():
            by[key,tag][0]+=w;by[key,tag][1]+=win*w
        seen.append(dict(case=k,weight=w,**{y:z[y]for y in 'id visit poc x y w h type intra L K lam firstEnd terminal winEnd kind stage state margin priority winnerRank early deltaD deltaR eqD newK newL dnz ham lo hi'.split()}))
        count+=w
 assert abs(t['hit']-count)<1e-6 and abs(sum(float(r['early'])*r['weight']for r in seen)-t['early'])<1e-6
 hist=[dict(case=k,by=key,level=tag,hit=amount[0],bitsSaved=amount[1],hitPct=100*amount[0]/count,gainPct=100*amount[1]/t['early'])for (key,tag),amount in sorted(by.items())]
 save(path/'winner.csv',seen)
 return g,keep,hist
def main(final):
 A=[];q=[];h=[]
 for k in keys+(hold if final else []):
    g,y,x=summ(k);A.extend(g);q.append(y);h.extend(x)
 rate=[z for z in A if z['part']=='all']
 save(R/'attribution.csv',rate);save(R/'groups.csv',A);save(R/'origin.csv',q);save(R/'structure.csv',h)
 for part in ['main','other']:
    r=[z for z in rate if z['split']==part]
    if not r:continue
    print(part,{n:round(stat.mean(z[n]for z in r),5)for n in ['G1_pct','last_pct','early_pct','forced_pct','G3_pct','G4_pct','threshold_pct','G5_pct','G2K8_pct','K8_capture','rawReal_pct']})
if __name__=='__main__':main('final'in sys.argv)

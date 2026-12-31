"""Reconcile native CTU costs, prefix prices, integer shifts, alignment and total bits."""
from collections import defaultdict
import csv
import math
from pathlib import Path
from statistics import mean
from evaluate import check,save

def rows(file):
    with file.open() as f:return list(csv.DictReader(f))

def actual(dest,audit,frames):
    blocks=defaultdict(dict)
    ends={}
    for line in audit.read_text().splitlines():
        if line.startswith('E4RD '):
            _,p,c,t,d,r,stored,db,rd,lam,j=line.split()
            p,c,t,d,r=map(int,(p,c,t,d,r))
            stored,db,rd,lam,j=map(float,(stored,db,rd,lam,j))
            check(t not in blocks[p,c],'duplicate decision')
            check(lam>0 and rd>0 and math.isclose(j,d*32768/lam+r,rel_tol=2e-14),'calcRdCost')
            blocks[p,c][t]=(d,r,stored,db,rd,lam,j)
        elif line.startswith('E4END '):
            _,p,c,end,lam=line.split()
            key=int(p),int(c)
            check(key not in ends,'duplicate cut')
            ends[key]=int(end),float(lam)
    cuts=rows(dest/'expected/cuts.csv')
    per_picture=len(ends)//len(frames)
    check(per_picture in (8,28,60) and set(ends)==set(blocks) and
          len(cuts)==len(ends)==per_picture*len(frames),'CTU layout')
    events=[];summary=[]
    for i,frame in enumerate(frames):
        pic=int(frame['poc'])
        prev=[0,0,0,0]
        price=0
        block=[]
        for c in range(per_picture):
            cut=cuts[per_picture*i+c]
            p=int(cut['poc'])
            key=p,c
            price=float(cut['lambda'])
            check(p==pic and int(cut['index'])==i and int(cut['ctu'])==c and
                  ends[key]==(int(cut['end']),price),'cut order')
            tree=blocks[key]
            check(set(tree) in ({0},{0,1}),'missing tree')
            check(len(set(t[5] for t in tree.values()))==1,'different tree prices')
            lam=tree[0][5]
            d,r,best,db,rd,_,j=(sum(z[t] for z in tree.values()) for t in range(7))
            now=[float(cut[k]) for k in ('bits0','bitst','q15_0','q15_t')]
            b0,bt,q0,qt=(x-y for x,y in zip(now,prev))
            prev=now
            check(b0>0 and bt>0,'nonpositive CTU interval')
            dd=bt-b0
            item=dict(index=i,poc=p,ctu=c,trees=len(tree),Dsearch=d,Q15search=r,bestScaled=best,
                      dbOffsetScaled=db,lambda_ctu=lam,lambda_pic=price,Jsearch=d+lam*r/32768,
                      evalScaled=j,scaledGap=best-j,interval0=b0,intervalt=bt,
                      dRinterval=dd,dRrow=(qt-q0)/32768,dJctu=lam*dd,dJpicture=price*dd)
            block.append(item)
            events.append(item)
        shift=int(frame['kt'])-int(frame['k0'])
        delta=int(frame['bitst'])-int(frame['bits0'])
        delta0=prev[1]-prev[0]
        post=delta-delta0
        check(int(cut['end'])+1==int(frame['bins']),'Trm position')
        check(int(cut['q15_0'])==int(frame['q15_0']) and int(cut['q15_t'])==int(frame['q15_t']),'Q15 sum')
        tail=math.log2(float(cut['vt'])/float(cut['v0']))
        check(math.isclose(delta0+tail,shift,abs_tol=1e-8),'width telescope')
        check(math.isclose(sum(b['dJpicture'] for b in block)+price*post,price*delta,abs_tol=1.e-5),'J telescope')
        summary.append(dict(index=i,poc=pic,lambda_pic=price,dRfinal=delta,dJfinal=price*delta,
                     dRinterval=delta0,dRterm=tail,dRclosure=post,Jsearch=sum(b['Jsearch'] for b in block),
                     dJctu=sum(b['dJctu'] for b in block),dJctuWithTail=sum(b['dJctu'] for b in block)+price*post))
    save(dest/'ctu.csv',events)
    save(dest/'J.csv',summary)
    return events,summary

def balance(values):
    wins=-sum(min(0,x) for x in values)
    loss=sum(max(0,x) for x in values)
    return wins,loss,wins/loss if loss>0 else 'inf'

def reconcile(dest,meta,audit=None):
    f=rows(dest/'detail.csv')
    check(len(f)==meta['frames'],'frame count')
    sums=defaultdict(int)
    for i,x in enumerate(f):
        for k,v in x.items():
            if k not in ('index','poc','qp_pic'):sums[k]+=float(v) if k.startswith('nll') else int(v)
        check(int(x['index'])==i and int(x['bins'])==int(x['regular'])+int(x['ep'])+1,'event count')
        for tag in ('0','t'):
            check(int(x['payload'+tag])==8*((int(x['k'+tag])+9)//8),'closure')
        check(int(x['bitst'])-int(x['bits0'])==int(x['payloadt'])-int(x['payload0'])+
              int(x['sps'])+int(x['emulation']),'overhead')
    check(meta['bits']==[sums['bits0'],sums['bitst']],'stream bits')
    vals=[int(x['bitst'])-int(x['bits0']) for x in f]
    win,loss,rho=balance(vals)
    ideal=sums['nllt']-sums['nll0']
    q=(sums['q15_t']-sums['q15_0'])/32768
    shift=sums['kt']-sums['k0']
    payload=sums['payloadt']-sums['payload0']
    result=dict(frames=len(f),regular=sums['regular'],ep=sums['ep'],changed=sums['changes'],mpsFlip=sums['mps_flip'],
                q15Delta=q,idealDelta=ideal,integerDelta=shift-ideal,shiftDelta=shift,paddingDelta=payload-shift,
                payloadDelta=payload,emulationDelta=sums['emulation'],spsDelta=sums['sps'],
                netDelta=sum(vals),baseline=sums['bits0'],final=sums['bitst'],gained=win,lost=loss,rho=rho,
                improved=sum(z<0 for z in vals),unchanged=vals.count(0),worse=sum(z>0 for z in vals))
    check(abs(sum(result[k] for k in ('idealDelta','integerDelta','paddingDelta','emulationDelta','spsDelta'))-sum(vals))<1e-6,'closure')
    if audit:
        ctus,pic=actual(dest,audit,f)
        costs=[r['dJfinal'] for r in pic]
        good,bad,kappa=balance(costs)
        result.update(ctus=len(ctus),trees=sum(r['trees'] for r in ctus),Jsearch=sum(z['Jsearch'] for z in ctus),
                      maxScaledGap=max(abs(z['scaledGap']) for z in ctus),
                      lambdaMin=min(r['lambda_pic'] for r in pic),lambdaMax=max(r['lambda_pic'] for r in pic),
                      dJctu=sum(r['dJctu'] for r in ctus),dJctuWithTail=sum(r['dJctuWithTail'] for r in pic),
                      ctuImproved=sum(r['dJctu']<-1e-10 for r in ctus),ctuWorse=sum(r['dJctu']>1e-10 for r in ctus),
                      dJactual=sum(costs),Jgain=good,Jloss=bad,kappa=kappa,
                      weightedRatePct=100*sum(costs)/sum(r['lambda_pic']*int(x['bits0']) for r,x in zip(pic,f)))
    return result

"""Match a specified pair to diagnostic IDs already present in the old loss tables."""
from pairs import *
def record_id(v):
 # Exactly the tabulation order used for the archived per-path IDs in Measure.h.
 a=1469598103934665603
 for x in v[::-1]:a=((a^(int(x)&4294967295))*1099511628211)&18446744073709551615
 return a
def one(k):
 src=Q/('m1'if prefix(k)=='core'else'validation')/k
 assert sha(src/'paths.csv')==js(src/'receipt.json')['table']
 rec=anchors(k);rows=read(Q/'materials/detail'/k/'audit.csv')
 visits={int(q['visit']):q for q in rows};z,ix,num,j,w,e,a,poc,kn=paths(k)
 pairs={};n0=len(set(a));out=[];allid=0
 for i,(h,q)in enumerate(rec):
    order=q[:,6];v=q[order,3];x=q[order,5];y=q[order,4]
    info={}
    for low in range(1,int(h[6])-2,3):
        high=low+2
        if v[low+1] or (abs(v[low])+abs(v[high])!=1):continue
        w1=v.copy();w1[high],w1[low]=v[low],v[high]
        g=abs(int(y[high]+y[low]));diff=abs(int(x[high]))-abs(int(x[low]));q0=1 if v[high] else -1
        b=int(h[3]*h[4])*2*g/1024*q0*diff
        for sig in [1,-1]:
            if sig<0:w1[high]*=-1;w1[low]*=-1
            tag=record_id(w1)
            assert tag not in info
            info[tag]=(low,sig,b)
    pairs[i]=(record_id(v),info)
 allavail=0;pred=[];pot=[]
 with (src/'paths.csv').open()as fp:
    fp.readline()
    for visit,group in itertools.groupby(fp,key=lambda r:int(r.split(',',1)[0])):
        if visit not in visits:continue
        v=visits[visit];d=int(v['id']);o=int(v['offset']);W=float(v['weight']);lam=float(v['lam']);tag,required=pairs[d];allavail+=W*len(required)/2
        pot.extend((W,low,int(low//16!=(low+2)//16))for low,sig,_ in required.values() if sig==1)
        seen=set()
        for u,line in enumerate(group):
            a0=line.strip().split(',');index=o+u
            if int(a0[2])>3:continue
            ident=int(a0[25])
            if u==0:assert ident==tag;allid+=1
            if ident not in required or ident in seen:continue
            seen.add(ident)
            low,sig,change=required[ident]
            assert int(a0[17])==int(a0[18])==2 and int(a0[19])==low and int(a0[20])==low+2
            assert int(a0[23])==z[index,10]and int(a0[24])==z[index,11] and int(a0[15])==z[o,5] and int(a0[16])==z[o,6]
            deltaD=(int(z[index,10])-int(z[o,10]))/lam
            deltaR=(int(z[index,11])-int(z[o,11]))/32768
            # sign-optimized separable scores for position alternatives
            pred.append((W,deltaD,deltaR,change/lam,visit,d,low,sig))
 assert allid==len(visits)
 r=np.array(pred)
 wh,dd,rr,proxy,vis,tu,loc,sg=r.T
 H=dd+rr
 group=[]
 for kind,mask0 in [('all',np.ones(len(loc),bool)),('inside',loc//16==(loc+2)//16),('across',loc//16!=(loc+2)//16),('flip',sg==-1),('same',sg==1)]:
    mask=np.where(mask0)[0]
    if not len(mask):continue
    weight=wh[mask];val=rr[mask];loss=H[mask];mid=lambda a:abs(a)[np.argsort(abs(a))[min(len(a)-1,int(np.searchsorted(np.cumsum(weight[np.argsort(abs(a))]),.5*weight.sum())))]]
    eligible=sum(u for u,x,isCross in pot if kind not in ('across','inside')or isCross==(kind=='across'))
    group.append(dict(case=k,kind=kind,total=eligible,matched=weight.sum(),rows=len(mask),medR=mid(val),medJ=mid(loss),meanR=np.average(val,weights=weight),p1=np.average(abs(val)>1,weights=weight),near=np.average(abs(loss)<1,weights=weight),medD=mid(dd[mask]),neg=np.average(loss<0,weights=weight)))
 write('obs_'+k,group)
 def over(c):
    a=abs(c);ii=np.argsort(a);v=np.cumsum(wh[ii]);return a[ii[np.searchsorted(v,v[-1]/2)]]
 avg=lambda v:wh@v/wh.sum()
 print(k,len(r),round(wh.sum(),1),allavail,round(over(rr),4),round(avg(abs(rr)>1),4),round(avg((H*proxy)<0),4),flush=True)
 return dict(k=k,current_words=allid,eligible=allavail,rows=len(r),weight=wh.sum(),unique=len(set(zip(tu,loc))),opposite=avg(sg==-1),median_abs_R=over(rr),mean_abs_R=avg(abs(rr)),gt05=avg(abs(rr)>.5),gt1=avg(abs(rr)>1),median_abs_D=over(dd),median_abs_J=over(H),near=avg(abs(H)<1),median_proxy_error=over(H-proxy),ranking_reverse=avg(H*proxy<0),ranking_ties=avg(H*proxy==0),companion_wins=avg(H<0))
if __name__=='__main__':
 with ProcessPoolExecutor(4)as pool:a=list(pool.map(one,main()))
 write('observed_price',a)

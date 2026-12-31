"""TQ1. Read only existing E11 spectrum and E10.4 event archives. No codec execution."""
import extend
import sys, json, csv, hashlib
from pathlib import Path
import numpy as np
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p): return csv.DictReader(p.read_text().splitlines())
def save(p,rows):
    with open(p,'w',newline='') as f:
        wr=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        wr.writeheader();wr.writerows(rows)
import pairs,bridge,cell
cells=[]
bridges=[]
swaps=[]
def frame(a,sp,details):
    c=a[:,:2].view('<u2').ravel()
    sig=((c>=179)&(c<269))|((c>=445)&(c<535))|((c>=837)&(c<927))
    ix=np.flatnonzero(sig); z=a[ix].astype('i4'); v=sp[ix].astype('i4')
    assert np.all((z[:,28]==8)&(z[:,32]==0)&(z[:,39]==0)&(v[:,23]==8))
    ptr=a[ix,20:22].copy().view('<u2').ravel().astype('i4')
    y=z[:,57]; assert (y<=1).all()
    budget=v[:,44]; taps=v[:,24:29]; M=v[:,34]; E=M-(taps!=0).sum(axis=1)
    assert (budget>=8).all() and np.array_equal(taps.sum(1),M)
    charge=np.ones(len(z),dtype='i4')
    alive=np.flatnonzero(y)
    for k in range(1,8):
        b=a[ix[alive]+k]
        assert (b[:,32]==k).all() and (b[:,20:22]==z[alive,20:22]).all()
        charge[alive]+=1
        alive=alive[b[:,57]==1]
    step=z[:,36]; plane=z[:,31]; nz=z[:,37]
    assert np.all((step>=1)&(step<=16))
    pool=(plane==1)&(v[:,6]==0)&(nz>=2)&(step>=2)
    u=np.flatnonzero(pool&(budget-charge>=8))
    assert np.all((step[u+1]==step[u]-1)&(ptr[u+1]==ptr[u]-1)&
                  (nz[u+1]==nz[u]+y[u])&(plane[u+1]==1)&(v[u+1,6]==0))
    assert np.all((budget[u+1]>=budget[u]-charge[u])&
                  ((budget[u]==255)|(budget[u+1]==budget[u]-charge[u])))
    swaps.extend(pairs.test(z,y,budget,taps,M,E,step,pool,charge,details))
    bridges.extend(bridge.test(z,y,budget,taps,M,E,step,pool,charge,details,v,ptr))
    cells.append(cell.test(z,v,ptr,step,budget,charge,taps,details))
    a0=pool&(y==0); ix0=np.flatnonzero(a0)
    possible=(budget>=9)&(budget<=10+8*(step-2))
    switches=np.zeros(len(z),'i4'); ss=switches.copy();gg=ss.copy()
    near=ss.copy(); seen=ss.copy()
    offsets={(1,0):0,(0,1):1,(2,0):2,(0,2):3,(1,1):4}
    # Count affected origin sites, not dependent events, and stay within the same group.
    for t in range(1,16):
        j=ix0+t-1
        ix0=ix0[(step[j]>1)&(budget[j]-charge[j]>=8)]
        j=ix0+t
        assert ((ptr[j]==ptr[ix0]-t)&(step[j]==step[ix0]-t)).all()
        switches[ix0]+=budget[j]<10
        if t==1: near[ix0]=budget[j]<10
        common=ix0[budget[j]>=10]; k=common+t
        dx,dy=(z[common,34:36]-z[k,34:36]).T
        for (m,n),p in offsets.items():
            f=(dx==m)&(dy==n); col=common[f]; w=k[f]
            assert np.all(taps[w,p]==0)
            seen[col]+=1
            ss[col]+=M[w]<=8
            gg[col]+=(E[w]<=5)&(y[w]==1)
    assert (switches<=2).all() and (seen<=5).all()
    assert np.array_equal(near.astype(bool),a0&(budget>=9)&(budget<=10))
    assert not (a0&~possible&(switches>0)).any()
    hit=(ss+gg)>0; flip=switches>0
    def N(t):return int(t.sum())
    return dict(sig=N(sig),pool=N(pool),zero=N(a0),possible=N(a0&possible),
        switched=N(flip),two=N(switches==2),immediate=N(near),contact=N(seen>0),
        sig_change=N(ss>0),greater_change=N(gg>0),either=N(hit),both=N(flip&hit),
        only_stencil=N(hit&~flip),robust_stencil=N(hit&~possible),neither=N(a0&~hit&~flip),
        shifts=N(ss),gshifts=N(gg),max_shift=int(seen.max(initial=0)))
def main():
    root,quad,hdr=map(Path,sys.argv[1:])
    cases={row['case']:row for row in rows(root/'cases.csv')}
    result=[];ident=[]
    for title,at in [('RaceHorsesC',[224,160]),('FourPeople',[512,448])]:
        for start in at:
            for qp in (22,37):
                key=f'lowdelay_{title}_s{start}_f3_q{qp}'
                sc=root/'spectrum/trace'/key; evt=quad/key
                cp=json.loads((sc/'result.json').read_text()); r=cases[key]
                rp=json.loads((evt/'0.events').resolve().with_name('receipt.json').read_text())
                assert json.loads((evt/'result.json').read_text())['src']==cp['src']==r['sha256'] and cp['values']==sha(sc/'records.bin')
                assert cp['pair'].split()[1]==sha(hdr)
                assert rp['case']==cp['case']==key and rp['frames']==cp['frames']==3
                raw=np.fromfile(sc/'records.bin','u1').reshape(-1,52);i0=0
                for i in range(3):
                    p=evt/f'{i}.events'
                    assert sha(p)==rp['files'][p.name]
                    a=np.fromfile(p,'u1').reshape(-1,58);c=a[:,:2].view('<u2').ravel()
                    a=a[((c>=175)&(c<1103))|((c>=1125)&(c<1203))|((c>=1299)&(c<1307))]
                    w=raw[i0:i0+len(a)]; i0+=len(a)
                    assert np.array_equal(w[:,:4],a[:,:4])
                    result.append(dict(case=key,scope=r['scope'],qp=qp,frame=i,**frame(a,w[:,4:],dict(case=key,frame=i,scope=r['scope'],qp=qp))))
                    ident.append(dict(case=key,frame=i,points=len(a),case_sha=r['sha256'],
                        spectrum_sha=cp['values'],events_sha=sha(p),observer_sha=sha(hdr)))
                assert len(raw)==cp['points']==i0
    save('swaps.csv',swaps)
    save('bridges.csv',bridges)
    save('cells.csv',cells)
    save('sums.csv',[dict(zip('scope case qp frame S K even n mass nz near near_fixed'.split(),(*key,*v))) for key,v in sorted(cell.summary.items())])
    save('signals.csv',result);save('sources.csv',ident)
    for k in ['all','main','hold','22','37','first','later','RaceHorsesC','FourPeople']:
        d=[a for a in result if k in ('all',a['scope'],str(a['qp']),'first' if a['frame']==0 else 'later') or k in a['case']]
        print(k,{u:sum(row[u] for row in d) for u in list(result[0])[4:-1]})
if __name__=='__main__':main()

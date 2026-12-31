from base6 import *
def rankdata(k):
 f=directions(k);x=f6(k);h=x['head'];keys=f['ids'];r=f['r'].astype(np.int64);d=f['db'].astype(np.int64)
 assert (keys==x['idx']).all()
 pack=lambda v:np.bincount(keys,v,minlength=len(h)).astype(np.int64)
 norm=pack(r*r);G=pack(r*d);nz=h[:,7];M=h[:,3]*h[:,4]
 w0=wdir(k,3);final=plane(k,wdir(k,0)/'rec.yuv')
 def tiles(a):return np.concatenate([a[p,y:y+height,z:z+w].ravel() for (p,z,y,w,height,*rest)in h])
 ref=tiles(final)
 assert np.array_equal(f['out'],ref)
 target=ref+f['e']
 g05=tiles(np.fromfile(w0/'check/F2.i16','<i2').reshape(final.shape))
 old=tiles(np.fromfile(w0/'check/F1.i16','<i2').reshape(final.shape))
 wt=100/f['lam']/bits(k)
 return keys,r,d,norm,G,wt,target,ref,g05-ref,old-ref,h
def proj(k):
 ids,r,d,norm,G,wt,t,v,f5,f3,h=rankdata(k)
 n=norm[ids].clip(min=1);g=G[ids]
 rho=r*g/n
 round0=lambda v:(np.sign(v)*np.floor(np.abs(v)+.5)).astype('i4')
 action=lambda v:np.clip(round0(v)+ref,0,1023)-ref
 ref=v;err=t-v
 val={'F5':f5,'F3':f3,'R':action((3*rho-d)/8),'Rnofree':action(rho/4),'D':action(-d/8),'Rzero':r*0}
 # conditional project onto a normalized centered residual + DC if coded
 H=h[:,3]*h[:,4];q=f6(k);dc=q['q'][q['start'][:-1]]!=0
 totals=np.bincount(ids,r);totald=np.bincount(ids,d)
 centered=r-totals[ids]/H[ids];D=totald[ids]/H[ids]
 rc=np.bincount(ids,centered*d)[ids]*centered/np.bincount(ids,centered**2)[ids].clip(min=1)
 val['DC_R']=action((3*(rc+D*dc[ids])-d)/8)
 band=h[:,7];rows=[]
 for u,p in val.items():
    gain=wt*p*(2*err-p)
    for label,bit in [('all',band>=0),('1',band==1),('2',band==2),('3-4',(band>2)&(band<=4)),('5-8',(band>4)&(band<=8)),('9+',band>8)]:
        where=bit[ids]
        rows.append(dict(key=k,method=u,stratum=label,tu=int(bit.sum()),pixels=int(where.sum()),eq=float(gain[where].sum()),sse=int((p*(2*err-p))[where].sum()),norm_min=int(norm[bit].min())if bit.any()else 0))
 return rows
if __name__=='__main__':
 rows=[r for k in dev for r in proj(k)];write(F/'ranks.csv',rows)
 for y in ['1','2','3-4','5-8','9+','all']:
    idx=[q for q in rows if q['stratum']==y];print(y,sum(q['tu']for q in idx if q['method']=='F5'),sum(q['pixels']for q in idx if q['method']=='F5'),*['%s %.4f'%(n,st.mean(q['eq']for q in idx if q['method']==n)) for n in dict.fromkeys(q['method']for q in idx)])

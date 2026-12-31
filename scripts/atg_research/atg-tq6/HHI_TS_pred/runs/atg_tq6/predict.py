from compact import *
def readout(k):
 z=rawbank(k);h=z['h'];L=h[:,6];ids=z['i'];e=z['target']-z['v'];wt=z['w'];s4=L<4
 dense=rd(z['b'].astype(np.int64),8);support=z['f5'];old=z['f3'];shape=t(k);indices=shape['C']
 selected=dict((key,r)for key,r in basis_vectors(k,z)if key in ('base','mix','ALF','constant','filtered','curve'))
 vals={}
 for tag,r in selected.items():
    for mode in ('q8','pow'):
        name=tag+'_'+mode
        val=np.where(s4[ids],project(z,r,mode),dense)
        vals[name]=val
 vals['none']=dense*(~s4[ids])
 vals['wide']=dense
 vals['F3']=old
 vals['F5']=support
 vals['F5+reuse']=np.where(s4[ids],project(z,z['r'],'pow'),support)
 vals['F5+base']=np.where(s4[ids],project(z,z['v']+z['d'],'pow'),support)
 rows=[]
 for name,delta in vals.items():
    shift=np.clip(z['v']+delta,0,1023)-z['v']
    g=shift*(2*e-shift)
    W=np.bincount(h[ids,0],weights=g*wt)
    rows.append(dict(key=k,arm=name,eq=g@wt,dSSE=-int(g.sum()),sparse=(g*wt)[s4[ids]].sum(),mycase=float(W[0]),following=float(sum(W[1:])),changed=int(np.count_nonzero(shift))))
 return rows
def overview(keys,name):
 rows=[v for k in keys for v in readout(k)]
 write(F/f'{name}.csv',rows)
 for tag in dict.fromkeys(z['arm']for z in rows):
    x=[r for r in rows if r['arm']==tag];print(tag,round(st.mean(a['eq']for a in x),6),*['%.4f'%r['sparse']for r in x])
if __name__=='__main__':overview(dev,'pre')

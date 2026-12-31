from pathlib import Path as P
p=P('prices.py');s=p.read_text().replace("np.save(B/'condition.npy'",'''# fully normalized, including every zero, pooling positive values into {1..14,>=15}
 exact=u.copy()
 whole=1+np.log2((1-v)/v);whole[:,1::2]=1
 exact[:,:,1:]+=(whole-pen)[:,:,None]
 # original smoothing used a monotone envelope. Undo that for the independent occupancy audit.
 pm=(pooled[:,1:]+128*prior)/(pooled[:,1:].sum(1)[:,None]+128)
 exact[:,:,1:]=z[:,:,None]+whole[:,:,None]-np.log2(pm)
 np.save(B/'exact.npy',exact.reshape(-1,16))
 np.save(B/'condition.npy' ''');p.write_text(s)
p=P('run.py');s=p.read_text().replace('  self.args=ptr','''  self.occ=np.load(B/'exact.npy') if (B/'exact.npy').exists() else None
  self.args=ptr''')
p.write_text(s)
p=P('line.cpp');s=p.read_text().replace('int trace,int stride,int variant){','int trace,int stride,int variant,double* tail){').replace('if(variant){','''if(tail&&k==1)tail[b*12+s*3+p]=v[s]+e.j;
          if(variant){''').replace('double z[4]={BIG,BIG,BIG,BIG}', '''if(tail&&k==0){
        for(int s=0;s<4;s++) for(int p=0;p<3;p++)tail[nt*12+b*4+s]=min(tail[nt*12+b*4+s],best[stride?s:s&1][p].j);
      }
      double z[4]={BIG,BIG,BIG,BIG}''');p.write_text(s)
p=P('run.py');s=p.read_text().replace('+[ct.c_int]*3','+[ct.c_int]*3+[ct.c_void_p]').replace('variant=0,alt=C','variant=0,alt=C,tail=None').replace('else 0,variant)','else 0,variant,None if tail is None else tail.ctypes.data)')
p.write_text(s)

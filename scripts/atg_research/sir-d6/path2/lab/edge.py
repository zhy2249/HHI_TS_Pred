from rank_sign import *
def fit(fset,r,mode):
 a=fields(fset);base0=fset[mode].astype(int)
 p=(base0+.5)/512;g=fset['y']-p;h=p*(1-p)
 v=fset;radius=v['C'].astype(float)+v['D'];margin=v['D'].astype(float)-v['C'];c=v['ctx'].astype(int)-1299;nz=np.minimum(7,np.floor(np.log2(np.maximum(1,v['nz'])))).astype(int)
 pos=(v['j'].astype(int)*4+(v['q']>v['j']));ab=(np.minimum(7,v['w'].astype(int)))
 act=(v['k'].astype(int)+v['l']==0).astype(int)+2*(v['c'].astype(int)==0)
 x=np.minimum(15,(16*margin/(1+radius)).astype(int))
 sy=np.clip((v['p'].astype(int)-64)//6,0,9)
 t=dict(ctx=c,gap=x,spent=pos,detail=act*32+pos,amount=ab*8+c,raw=base0//16,gap_ctx=x*8+c,gap_prob=x*32+base0//16,gap_qp=x*10+sy,gap_type=x*8+act,
        gap_ab=(x*8+c)*8+ab,gap_pos=(x*8+c)*4+v['j'],gap_count=(x*8+c)*8+nz,gap_level=(x*16+pos)*4+act,gap_pctx=(x*8+c)*32+base0//16,gap_qa=(x*8+c)*10+sy)
 return t,g,h
def go(mode):
 d={};train=take('keycheck_train')
 for r in train:
  v=samples(r['i']);t,g,h=fit(v,r,mode)
  for k,x in t.items():
   if k not in d:d[k]=np.zeros((2,8192))
   d[k][0]+=np.bincount(x,g,minlength=8192)
   d[k][1]+=np.bincount(x,h,minlength=8192)
 rows=[]
 ratios=np.array([int(a)/int(b) for a,b in re.findall(r'\{(\d+),(\d+)\}',(d5/'meta/E10Probability.h').read_text())])
 assert len(ratios)==97
 for r in take('keycheck_select'):
  v=samples(r['i']);t,g,h=fit(v,r,mode);p=v[mode].astype(int);md=co[r['i']]
  for k,x in t.items():
   G,H=d[k];step=np.clip(np.rint((16/np.log(2))*G/(H+12)),-32,32).astype(int)
   rs=ratios[48+step[x]]*(p+.5)
   row=np.floor(512*rs/(rs+511.5-p)).clip(0,511)
   cost=-np.log2(np.where(v['y'],(row+.5)/512.,(511.5-row)/512.)).sum()
   factor=100/int(md['bits']);rows.append(dict(i=r['i'],seq=md['seq'],cfg=md['cfg'],model=mode,formula=k,n=int(np.count_nonzero(step)),raw=factor*(float(r['prior'])-cost),delta=factor*(float(r['host'])-cost)))
 export('edge_'+mode,rows);tab=report(rows,['delta','raw','n'],['model','formula']);export('edge_'+mode+'_stat',tab)
 for k,s in sorted(by(tab,lambda q:q['formula']).items(),key=lambda z:-mean(r['delta']for r in z[1])):
  print(mode,k,int(s[0]['n']),*[round(z['delta'],5)for z in s])
if __name__=='__main__':go('u');go('r')

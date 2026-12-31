from freeze import *
from pivot import export2
def nearest(x):
 return min([0]+[y for h in range(5) for y in [1<<h,-(1<<h)]],key=lambda y:abs(y-x))
def tail(tag,typ):
 r=pointer(models/(tag+'-W.adj'))
 dev=idx([q for s in ['price','recover','pivot']for q in get(s+'_summary')if q['model']in [tag,tag+'-W'] and q['part']in [str(i)for i in core]],'model','part','cfg')
 out=[]
 for g,mid,n,k,z,code,data in r:
  checks=[float(dev[tag+'-W',str(g),c]['ret'])-float(dev[tag,str(g),c]['ret'])for c in ['0','1']]
  if (typ in ['auto','safe']and min(checks)<=0)or(typ not in ['auto','safe']and g!=4)or code<0:
   out.append([g,mid,0,0,0,-1,[]]);continue
  v0=data[:]
  if typ in ['safe','bit','partial']:
   v0[1::2]=[nearest(v)for v in data[1::2]]
   if typ=='partial':v0[::2]=[0]*len(v0[::2])
  if typ=='offset':v0[1::2]=[0]*len(v0[::2])
  out.append([g,mid,n,k,z,code,v0])
 return out
def supplementary():
 names=[];files=[]
 for tag in ['tI_F8','P1_6','F1_6','F2_6','J2_6','V3_6']:
  for typ in ['auto','safe','bit','split','partial','offset']:
   name=tag+'-'+typ;export2(name,tail(tag,typ));files.append(models/(name+'.adj'))
   names.append(name)
 doc=dict(reason='Post hoc diagnostics prompted by N07 instability and N02 merge_idx. Only BVI coefficients. Same CTC windows. No new holdout.',main_sha=sha(root/'freeze.json'),models=names,params={f.name:sha(f)for f in files})
 fn=root/'supplement.json'
 if fn.exists():assert pointer(fn)==doc
 else:savejson(fn,doc)
 print(sha(fn),flush=True)
 for src,label in [('b','trial'),('v','follow')]:subprocess.run([work/'joint',src,label,*names],check=True)
 show('trial')
if __name__=='__main__':supplementary()

from batch import *
def index():
 plan,src=pool();rows=[]
 axes={'fit':[],'dev':[]}
 for r in plan:
  d=bvi/f"{r['i']:03d}";k=pointer(d/'kept.json')
  assert all(k[q]==r[q]for q in r)
  assert k['binary']==sha(obs) and k['converter']==sha(comp/'convert')
  assert k['frames_ok']==k['frames']==k['frames_parsed'] and k['aligned']<=k['regular']
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(d/'read.log').read_text())==src[r['case']]['md5']
  for tag in ('rich','extra'):
   h=d/('sample.'+tag)
   assert sha(h)==k[tag],(r,tag)
   with h.open('rb')as f:os.posix_fadvise(f.fileno(),0,0,os.POSIX_FADV_DONTNEED)
  assert (d/'sample.rich').stat().st_size==42*(k['regular']+k['ep'])
  rows.append(k)
  axes[k['fold']].append(f"{k['i']} {d.relative_to(root)}/sample.rich {k['frames']}\n")
 for s,items in axes.items():
  f=meta/('bv_'+s+'.list');write(f,''.join(items));flush(f)
 assert len(rows)==137
 save('bvi',rows);flush(t/'bvi.csv')
 for fold,l in by(rows,lambda r:r['fold']).items():
  print(fold,len(l),len({r['seq']for r in l}),*[sum(r[q]for r in l)for q in ['frames_ok','regular','ep','aligned','reads']])
if __name__=='__main__':index()

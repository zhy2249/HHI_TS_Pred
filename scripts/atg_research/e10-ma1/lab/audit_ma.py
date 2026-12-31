from analysis_ma import *
from alts import program
from prices import folder
import subprocess
def check():
 z=ix(read('work'),'cfg','run')
 out=[];req=[]
 for g in (1,2,3):
  records=rows(meta/'protocol.csv')
  for x in plan(g):
   q=program(g,x);sz=subprocess.check_output(['size','-A',str(q)],text=True)
   seg={a.split()[0]:int(a.split()[1])for a in sz.splitlines() if a.strip().startswith('.')}
   enc=program(g,x,'EncoderApp')
   r0=dict(group=g,run=label(g,x),id=x,decoder=sha(q),text_B=seg['.text'],rodata_B=seg['.rodata'],encoder=sha(enc)if enc.is_file()else'')
   out.append(r0)
  for k,tr in cases.items():
   if tr['role']not in ('dev','test'):continue
   d0=folder(g,k)
   a=rows(d0/'A_work.csv')
   b=rows(d0/'B_work.csv')
   assert len(a)==960 and len(b)==20*len(extra(g))
   pr=ix(a,'id','family')
   slots=(d0/'A.log').read_text().strip().split(' slots ')[1]
   if g==2:assert [int(j)for j in slots.split()]==[h if int(pr['0',str(h)]['feedback']) else -1 for h in [5,10,11,12,13,17]],slots
   else:assert set(slots.split())=={'-1'}
   for r in a:
    h=int(r['family']);x=int(r['id'])
    base=pr['0',str(h)]
    for c in ['applied','changed','feedback','reads','comparisons','max_reads']:
     assert int(r[c])==(int(base[c])if (choices(g,x)>>h)&1 else 0),(k,g,x,h,c)
   for r in b:
    h=int(r['family']);x=int(r['id'])
    if x!=68:
     for c in ['reads','applied','max_reads']:
      assert int(r[c])==(int(pr['0',str(h)][c])if (choices(g,x)>>h)&1 else 0),(k,g,x,h,c)
   for st in ['A','B']:
    obj=rd(d0/(st+'.json'))
    assert sha(d0/(st+'_work.csv'))==obj['stats']and sha(d0/(st+'_points.csv'))==obj['points']
    assert obj['hash']['source']==tr['sha256']
    req.append(dict(group=g,key=k,stage=st,role=tr['role'],cmt=obj['hash']['cmt'],trace_digest=obj['hash']['trace'],raw=tr['sha256'],points=obj['points'],work=obj['stats'],slots=slots,valid='integer_inverse_pass'))
 write(tables/'programs.csv',out);write(tables/'observed.csv',req)
 all0=[]
 for g in [1,2,3]:
  items=rows(root/'models'/f'g{g}_steps.csv')
  assert len(items)==len(ret[g])*2
  for t in items:
   assert int(t['accepted'])==int(float(t['bits_after'])<float(t['bits_before'])and float(t['bytes_after'])<=float(t['bytes_before']))
   all0.append(t)
 write(tables/'fitting.csv',all0)
 print('checked',len(req),'reports',len(out),'versions',len(all0),'training steps')
if __name__=='__main__':check()

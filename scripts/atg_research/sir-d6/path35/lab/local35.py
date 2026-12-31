from out35 import *
from curves35 import recalc
from leave35 import compute
from time35 import report
from struct import unpack
def example35():
 v=read35('example');p=read35('basis')
 assert len(p)==32 and [int(z['k'])for z in v]==list(range(1,8))
 a=sum(int(z['x'])*int(z['intercept'])for z in p[1:])
 b=sum(int(z['x'])*int(z['delta'])for z in p[1:])
 assert int(p[0]['x'])==64
 amount=0
 for u in v:
  q={k:int(t)for k,t in u.items()}
  if q['k']>1:
   j=q['k']-2;x=(q['raw']>>1)-128
   expected=a+b*j+64*q['bias']+q['scale']*x+q['square']*((x*x)>>7)
   assert q['score']==expected
  amount+=q['y']*1024-2*q['q']-1
  assert q['sum']==amount
  d=(amount*q['step0']+512)>>10 if q['k']==7 else 0
  assert q['initial']+d==q['post']
 assert amount==729
 return a,b
def layout():
 plan=json.loads((pub35/'frozen.json').read_text())
 assert sha(pub35/'frozen.json')=='1ae5beec67a2caf802ade6e804d7d04ef1d93fd1e28691a940cf31294d3df5e8'
 for f,h in plan['files'].items():
  if Path(f).suffix not in ('','.o'):assert sha(root/f)==h,f
 for t in read35('versions'):
  k=int(t['mode']);f=wk35/(t['label']+'.bin')
  src=wk35/'P16e1.bin'if k else root/'path34/work/R2p0.bin'
  assert sha(src)==t['source']and sha(f)==t['packed']and len(f.read_bytes())+14134==int(t['fixed'])
  raw=src.read_bytes();v=f.read_bytes()
  short=lambda offset:raw[offset:offset+224]+raw[offset+272:offset+592]
  head=raw[:9042]+short(9042)+(short(9634)if k==2 else raw[9634:10226])+raw[10226:10522]
  assert v[:len(head)]==head
  lut=v[len(head):len(head)+64];words=v[len(head)+64:]
  for i in range(512):
   z=i if i<240 else 240 if i<256 else i+71 if i<384 else 240+lut[i-384]if i<448 else i-185
   assert words[4*z:4*z+4]==raw[10522+4*i:10526+4*i]
  if k==2:
   w=unpack('66b',words[1820:]);size=34*6*2
   whole=unpack('<204h',(wk35/'fit.i16').read_bytes()[size*21:size*22])
   for j in range(6):
    row=whole[34*j:34*(j+1)]
    assert list(row[25:32])==[0]*7
    assert list(w[48+3*j:51+3*j])==[row[0],row[32],row[33]]
    assert [w[h]+j*w[h+24]for h in range(24)]==[row[24],*row[1:24]]
  assert t['live']=='640'and t['total']=='1744'
  assert plan['files']['path35/work/'+t['layout']+'/Read'+t['layout']]==t['app']
 return plan
def check():
 plan=layout();example35()
 panel=json.loads((pub35/'matrix35.json').read_text())
 assert panel['src']==sha(root/'path35/lab/panel35.cpp') and panel['plan']==sha(pub35/'frozen.json')and panel['order']==labels
 for part,steps in [('select',588),('check',2496)]:
  entries=read35('deployed'if part=='select'else'native_check')
  assert sum(int(r['checked'])for r in entries)==steps and len(entries)==(48 if part=='select'else 210)
  for r in entries:
   if r['label']in labels[3:]:assert r['program']==panel['apps'][r['label']] and r['checked']==r['frames']
  account35(part)
 assert len(read35('negative'))==18 and read35('negative')==read35('final_negative')
 assert all(int(v['code'])and int(v['frames'])==0 for v in read35('negative'))
 assert len(read35('flat_time'))==168 and len(read35('pilot_time'))==288
 summary=read35('versions')
 assert all(one['app']==panel['apps'][one['label']]for one in summary)
 assert len(read35('more'))==925 and len(read35('score'))==925 and len(read35('chain'))==525
 assert len(read35('assay_select'))==600
 for r in read35('operations'):
  assert abs(float(r['path'])+float(r['repeats'])-float(r['coefficient']))<1.e-8 if 'repeats'in r else float(r['path'])<=float(r['coefficient'])
 v=read35('ctc');assert len(v)==264 and sum(int(x['checked'])for x in v if x['label']in labels[3:])==4272
 for r in v:
  assert r['decoder']==panel['apps'][r['label']] and r['checked']==r['frames']
  assert len(r['log'])==len(r['stream'])==64 and int(r['header'])in ([0]if r['label']=='Current'else [24,48])
 files=[{r['seq']for r in read35('split')if r['part']==k}for k in ('train','select','check')]
 assert [len(s)for s in files]==[19,4,6] and len(set.union(*files))==29
 recalc();compute();report()
 assert len(read35('bd'))==308 and len(read35('qp'))==1232
 print('Verified three model layouts, 43 BVI flows, 44 CTC flows, 308 direct RD curves, 1232 single-QP contributions and six CPU points.')
if __name__=='__main__':check()

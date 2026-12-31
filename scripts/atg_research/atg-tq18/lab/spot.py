from smoke import *
def spot(seq):
 y=crop() if seq==titles[0] else root/'data/face.yuv'
 if not y.exists():
  p=source('AI',seq)
  with open(p['file'],'rb')as v,y.open('wb') as z:
   v.seek(p['w']*p['h']*3//2*p['start'])
   for div in [1,2,2]:
    w=p['w']//div;h=p['h']//div;a=v.read(w*h)
    for j in range(224//div,352//div):
      s=j*w+640//div;z.write(a[s:s+128//div])
 assert y.stat().st_size>=128*128*3//2
 dst=root/'spot'/seq;dst.mkdir(exist_ok=True,parents=True)
 wraps=[]
 modes=['Current','B0','D0']
 for it in range(6):
  order=(modes if it%2==0 else list(reversed(modes)))
  for k,v in enumerate(order):
   d=dst/f'{it}_{v}';d.mkdir(exist_ok=True)
   _,m=makejob(v,'AI',seq,27,9);cmd=m['cmd']
   cmd[cmd.index('-i')+1]=str(y);cmd[cmd.index('-fs')+1]='0';cmd[cmd.index('-f')+1]='1'
   cmd[cmd.index('--TemporalSubsampleRatio=8')]='--TemporalSubsampleRatio=1'
   cmd+=['--SourceWidth=128','--SourceHeight=128'];m.update(n=1,w=128,h=128,ts=1,file=str(y),start=0,video=sha(y))
   put(d/'plan.json',m)
   if not (d/'ok.json').exists():
    run(cmd,9,d,'enc.log');run(m['decode'],9,d,'dec.log')
    r=verify(d,m)
   else:r=load(d/'ok.json')
   wraps.append(dict(run=it,rank=k,**r))
   print(stamp(),seq,it,v,round(r['cpu'],3),round(r['app'],3),flush=True)
   write(dst/'check.csv',wraps)
 for nm in modes:
  assert len(set(t['stream']for t in wraps if t['mode']==nm))==1
 for t in modes[1:]:
  print('summary',seq,t,stat.median([a['app']/b['app']*100 for a,b in zip([u for u in wraps if u['mode']==t],[u for u in wraps if u['mode']=='Current'])]),flush=True)
if __name__=='__main__':
 for t in titles:spot(t)

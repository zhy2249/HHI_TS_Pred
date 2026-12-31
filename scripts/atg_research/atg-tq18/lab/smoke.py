from runner import *
def crop():
 f=root/'data/crop.yuv'
 if f.exists():return f
 x=source('AI','RaceHorsesC'); w=x['w'];h=x['h']
 with open(x['file'],'rb') as y,f.open('wb')as z:
  y.seek(64*w*h*3//2)
  for i in range(4):
   for div in [1,2,2]:
    a=y.read(w*h//(div*div));stride=w//div
    for r in range(160//div,288//div):
     start=r*stride+320//div
     z.write(a[start:start+128//div])
 return f
def smoke(m,c='AI',qp=27,rev='a'):
 y=crop();n={'AI':1,'LB':3,'RA':3}[c];core=9
 p=root/'smoke'/m/(c+str(qp)+'_'+rev);p.mkdir(exist_ok=True,parents=True)
 _,u=makejob(m,c,titles[0],qp,core);enc=u['cmd']
 enc[enc.index('-i')+1]=str(y);enc[enc.index('-fs')+1]='0';enc[enc.index('-f')+1]=str(n)
 enc[enc.index('--TemporalSubsampleRatio='+str(u['ts']))]='--TemporalSubsampleRatio=1'
 enc+=['--SourceWidth=128','--SourceHeight=128']
 u.update(n=n,w=128,h=128,ts=1,file=str(y),start=0,video=sha(y))
 put(p/'plan.json',u)
 run(enc,core,p,'enc.log')
 run(u['decode'],core,p,'dec.log')
 if n==3 and c=='RA':u['cfg']='RA'
 x=verify(p,u)if c!='RA'else None
 print(m,c,qp,x,flush=True)
if __name__=='__main__':smoke(sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4])

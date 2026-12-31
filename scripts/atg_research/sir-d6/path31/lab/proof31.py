from thirtyone import *
from charge21 import source
from streams import nal,typ
from check31 import codes,exe
from charge21 import signal
import struct
def refuse():
 rows=[];w=work31/'select/030'
 from charge21 import source
 for n in list(codes.values())[1:]:
  for other in ['Current','Tiny31','Pair31','Quad31','Lean29','Unknown']:
   if other==n:continue
   if other in ('Current','Unknown'):src=Path(source[co['30']['source']]['file'])
   elif other=='Lean29':src=work29/'dev/030/Lean29.bin'
   else:src=w/(other+'.bin')
   h,b=nal(src.read_bytes())[0];assert typ(b)==17
   f=work31/f'bad_{other}.sps';f.write_bytes(signal(h+b,0xd7ee) if other=='Unknown'else h+b)
   r=subprocess.run([exe(n),'-b',f],cwd=w,text=True,capture_output=True)
   reason='expected SIR-D6-31 signal' if other=='Current'else 'expected SIR-D6-31 identity'
   assert r.returncode!=0 and 'POC 'not in r.stdout and reason in r.stdout+r.stderr,(n,other,r.stdout[:210],r.stderr[:210])
   rows.append(dict(label=n,source=other,rc=r.returncode,decoded=0,reason=reason))
 save31('negative',rows)
def group(c):
 if c<25:return 0
 if c<70:return 1
 if c<109:return 2
 if c<168:return 3
 if c<211:return 4
 if c<711:return 6 if (269<=c<445 or c>=535)else 5
 if c<833:return 7
 if c<1125:return 6 if 927<=c<1103 else 5
 return 7 if c<1203 else 8
def observe(save=True):
 d=d5/'bvi/030/sample.rich';f=root/'work/bvi/030/fields.bin'
 weights=[0]*288;digest=0;frames=0;sample=[]
 with d.open('rb')as dat,f.open('rb')as side:
  for j in range(int(co['30']['regular'])+int(co['30']['ep'])):
   b=dat.read(42);v=side.read(24);c,u=struct.unpack_from('<HH',b);g=group(c);y=b[8];t=v[4:];p=b[9]
   if v[2]&32:weights=[0]*288;frames+=1
   if p==37:q=512
   else:
    if p==31 or 13<=p<=16:
     i=min(15,t[2]+t[3]);k=4*min(3,t[15])+min(3,(t[14]-t[15])>>1)
    else:i=max(0,min(15,min(8,b[12])+min(8,b[13])-2));k=b[30+7]>>2
    a=g*32+i;z=g*32+16+k
    w0=weights[a];w1=weights[z];total=max(-32768,min(32767,w0+w1))
    odd=2*u+1;dq=(odd*(1024-odd)*total+(1<<25))>>26;q=u+dq
    err=y*1024-2*q-1;delta=(err+2)>>2
    for index in (a,z):
     w=weights[index];weights[index]=max(-32768,min(32767,w+delta-((w+256)>>9)))
    if frames==1 and abs(dq)>=2 and len(sample)<8:
     sample.append(dict(i=30,frame=0,ordinal=j,c=c,u=u,role=p,group=g,firstKey=i,secondKey=k,index0=a,index1=z,w0=w0,w1=w1,total=total,row=q,bin=y,error=err,push=delta,next0=weights[a],next1=weights[z]))
   digest=(digest*11400714819323198485+q)%(1<<64)
 assert len(sample)==8 and frames==16
 ref,=[q for q in tab31('select_actual')if q['i']=='30'and q['label']=='Pair31']
 assert digest==int(ref['digest']),(digest,ref['digest'])
 if save:save31('example',sample)
 else:assert tab31('example')==[{k:str(v)for k,v in z.items()}for z in sample]
 print('independent trajectory',digest)
if __name__=='__main__':refuse();observe()

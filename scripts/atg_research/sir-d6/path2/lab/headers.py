from panel import *
from streams import nal,typ
def run():
 packets=[]
 for name,reader,pattern in [('Current','Flux8','expected D6-02 signal'),('567','Flux8','expected unique SIR-D6-02 identity'),('A4','Flux8','expected unique SIR-D6-02 identity'),('Unknown','Flux8','expected unique SIR-D6-02 identity'),('Flux8','567','model mismatch'),('Mix4','A4','expected unique SIR-D5 identity')]:
  u=file0(points[0],name if name!='Unknown' else 'Current').read_bytes()
  a,b0=nal(u)[0];assert typ(b0)==17
  h=a+b0 if name!='Unknown'else signal(a+b0,0xd6ff)
  path=wk/'bits'/('negative_'+name+'.sps');path.write_bytes(h)
  v=subprocess.run([decoders[reader],'-b',path],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  assert v.returncode!=0 and 'POC 'not in v.stdout and pattern in v.stdout,(name,v.stdout[-240:])
  packets.append(dict(source=name,app=reader,bytes=len(h),exit=v.returncode,frames=0,matched=pattern))
 export('negative',packets)
 print('rejected',len(packets))
if __name__=='__main__':run()

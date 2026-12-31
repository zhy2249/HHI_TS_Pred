from jobs import *
import numpy as np
def test(app,tag,kind='LB',n=3,qp=32):
   folder=R/'pilot'/tag;folder.mkdir(exist_ok=True,parents=True)
   info=sequence(kind,titles[0]).copy()
   rng=np.random.default_rng(329)
   Y,X=np.indices((128,128))
   with open(folder/'x.yuv','wb')as f:
        for i in range(n):
            y=((X*4+np.roll((Y*3+X*Y//13)%110,i,axis=1))%227+8+rng.integers(-5,6,(128,128))).astype('u1')
            f.write(y.tobytes()+y[::2,::2].tobytes()+y[1::2,1::2].tobytes())
   info.update(start=0,n=n,input='x.yuv')
   args=buildargs(app,info,qp)+['-wdt','128','-hgt','128','--TemporalFilter=0']
   rec=folder/'stream.bin'
   with open(folder/'enc.log','wb')as f:subprocess.run(args,cwd=folder,check=True,stdout=f,stderr=subprocess.STDOUT,env=cleanenv())
   doc=(folder/'enc.log').read_text(errors='replace')
   with open(folder/'decode.log','wb') as f:subprocess.run([orig/'DecoderApp','-b','stream.bin','-o','dec.yuv','--OutputBitDepth=10'],cwd=folder,check=True,stdout=f,stderr=subprocess.STDOUT,env=cleanenv())
   a=(folder/'decode.log').read_text(errors='replace')
   assert a.count('(OK)')==n and sha(folder/'rec.yuv')==sha(folder/'dec.yuv')
   print(tag,sha(rec),re.findall(r'DQ8_SEARCH .*',doc),re.search(r'Total Time:\s*([\d.]+) sec',doc)[1],flush=True)
if __name__=='__main__':
 test(R/sys.argv[1],sys.argv[1]+sys.argv[2],sys.argv[2],int(sys.argv[3]))

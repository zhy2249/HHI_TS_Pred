from price_run import *
import time,statistics
def test():
    core=min(os.sched_getaffinity(0));rows=[]
    for i in range(-1,4):
       for j,k in enumerate(keys):
          for side in (['Current','R2'] if (i+j)%2==0 else ['R2','Current']):
             base=side=='Current';prog=R/('off'if base else 'clean')/'HHI/bin/release/DecoderApp'
             data=(R/'price'/k/'stream.bin')if base else R/'inter'/k/'new.bin'
             args=['taskset','-c',str(core),prog,'-b',data]
             t=time.monotonic()
             out=subprocess.run(args,cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True)
             dt=time.monotonic()-t
             s=out.stdout.decode(errors='replace')
             h=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)
             assert len(h)==3 and h==[z['md5']for z in read(R/'inter'/k/'frames.csv')if z['method']==side]
             cpu=float(re.search(r'Total Time:\s*([\d.]+) sec',s)[1])
             rows.append(dict(case=k,repeat=i,method=side,processor=core,cpu=cpu,wall=dt,binary=sha(prog),md5=len(h)))
    save(R/'runtime.csv',rows)
    summ=[]
    for k in keys:
        v=lambda tag:np.array([x['cpu']for x in rows if x['case']==k and x['method']==tag and x['repeat']>=0])
        a=v('Current');b=v('R2')
        summ.append(dict(case=k,cur=np.median(a),new=np.median(b),ratio=100*np.median(b)/np.median(a),minPair=min(100*b/a),maxPair=max(100*b/a)))
    save(R/'timepoints.csv',summ)
    print('sum medians',sum(t['new']for t in summ)/sum(t['cur']for t in summ))
if __name__=='__main__':
 import numpy as np
 test()

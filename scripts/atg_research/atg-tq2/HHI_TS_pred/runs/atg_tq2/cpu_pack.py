from common import *
import resource,time
def clock(k,v,core):
    test=R/'H8/HHI/bin/release/DecoderApp'
    root,a=area(k)
    stream=root/'input.bin'
    if v=='original': test=R/'restore/HHI/bin/release/DecoderApp'
    if v=='U32':stream=R/'shared'/k/'127/stream.bin'
    if v=='G4':test=R/'TQ2Fast';stream=R/'lattice'/k/'0/stream.bin'
    if v=='H8':test=R/'H8/HHI/bin/release/DecoderApp';stream=R/'h8'/k/'15/stream.bin'
    if v=='joint-fast':test=R/'TQ2Fast';stream=R/'shared'/k/'127/stream.bin'
    if v=='OFF-fast':test=R/'TQ2Fast'
    t0=time.monotonic();r0=resource.getrusage(resource.RUSAGE_CHILDREN)
    proc=subprocess.run(['/usr/bin/taskset','-c',str(core),str(test),'-b',str(stream)],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(PATH='/usr/bin:/bin',HOME=str(P.home())))
    r1=resource.getrusage(resource.RUSAGE_CHILDREN);elapsed=time.monotonic()-t0
    txt=proc.stdout.decode(errors='replace')
    assert proc.returncode==0 and re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',txt)==a['md5'],(k,v,txt[-460:])
    return dict(case=k,method=v,core=core,cpu=round((r1.ru_utime+r1.ru_stime)-(r0.ru_utime+r0.ru_stime),7),app_sec=float(re.search(r'Total Time:\s+([0-9.]+)',txt)[1]),wall=round(elapsed,6),frames=len(a['md5']),bin=sha(test),stream=sha(stream))
if __name__=='__main__':
    keys=[k for k in jsonfile(R/'u32.json')['native'] if int(cat[k]['frames'])==32];assert len(keys)==4
    exp=sys.argv[1];names=sys.argv[2:]
    rows=[]
    for j in range(len(names)):
        for index,k in enumerate(keys if j%2==0 else keys[::-1]):
            off=(j+keys.index(k))%len(names)
            for v in names[off:]+names[:off]:
                z=clock(k,v,3);z.update(round=j+1)
                print(z['case'],v,z['cpu'],flush=True)
                rows.append(z);save(R/('cpu'+exp+'.csv'),rows)

from launch7 import *
from off7 import C0
import statistics as st
def measure(cmd,d,core):
 with (d/'wall.log').open('wb')as fp:
    p=subprocess.Popen(['taskset','-c',str(core),*cmd],cwd=d,env=old.env(),stdout=fp,stderr=fp)
    pid,status,usage=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(status)
 t=(d/'wall.log').read_text()
 assert p.returncode==0,(p.returncode,t[-260:])
 return usage.ru_utime+usage.ru_stime,t
def dec(t):
 core=[0,2,4,6][t];ks=feedback4.cases()[t::4];rows=[]
 st=0
 for r in range(7):
    names=['Current','C2','C2off'];order=names[r%3:]+names[:r%3]
    if r>=4:order=order[::-1]
    for k in ks[::1 if r%2 else -1]:
        src=H/k/'C2';ref=feedback4.info(k)
        for j,m in enumerate(order):
            root={'Current':e_base,'C2':L2,'C2off':C0}[m];exe=root/'bin/release/DecoderApp'
            stream=ref['stream'] if m!='C2'else src/'loop.bin'
            d=f/'bench'/str(core);d.mkdir(parents=True,exist_ok=True)
            cpu,txt=measure([exe,'-b',stream,'--SEIDecodedPictureHash=1'],d,core)
            assert txt.count('(OK)')==3
            if r>0:rows.append(dict(key=k,mode=m,round=r,order=j,core=core,cpu=cpu,sha=sha(exe),md5=3))
    write(f/'bench'/str(core)/'dec.csv',rows or [dict(warmup=1)])
    print(time.ctime(),core,r,'decode',flush=True)
 return rows
def enc(t):
 core=[0,2,4,6][t];k=[feedback4.cases()[i]for i in (0,3,4,7)][t]
 rows=[];d=f/'bench'/str(core);d.mkdir(parents=True,exist_ok=True)
 for r in range(4):
    for i,m in enumerate(['Current','C2'] if (t+r)%2==0 else ['C2','Current']):
        label='ref' if m=='Current'else m
        inp=f/'center'/k/label;args=load(inp/'plan.json')['cmd']
        args[args.index('-i')+1]=str(inp/'crop.yuv')
        cpu,txt=measure(args,d,core)
        assert sha(d/'loop.bin')==sha(inp/'loop.bin')and sha(d/'enc.yuv')==sha(inp/'dec.yuv')
        rows.append(dict(key=k,mode=m,core=core,round=r,order=i,cpu=cpu,sha=sha(args[0]),bitExact=1))
        write(d/'enc.csv',rows)
    print(time.ctime(),core,r,'encode',flush=True)
 return rows
def report(rows,label):
 write(label+'_rounds.csv',rows)
 dst=[]
 for k in sorted({r['key']for r in rows}):
    for m in ['Current','C2','C2off'][:(3 if label=='decode'else 2)]:
        w=[p for p in rows if p['key']==k and p['mode']==m]
        assert len(w)==(6 if label=='decode'else 4)
        s=[p['cpu']for p in w];t=st.median(s)
        if m=='Current':b=t
        dst.append(dict(key=k,mode=m,core=w[0]['core'],median=t,relative=100*t/b,minimum=min(s),maximum=max(s)))
 write(label+'_summary.csv',dst)
 for m in ('Current','C2','C2off')[:(3 if label=='decode'else 2)]:
    s=sum(t['median']for t in dst if t['mode']==m)
    if m=='Current':b=s
    print(label,m,s,s/b*100,flush=True)
if __name__=='__main__':
 for fun,tag in [(dec,'decode'),(enc,'encode')]:
    if tag in sys.argv:
        with cf.ThreadPoolExecutor(4)as p:t=list(p.map(fun,range(4)))
        report(sum(t,[]),tag)

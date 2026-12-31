from rd6 import *
def setup(k,tag):
 bs,img,prog=source(k,tag)
 if tag=='S1':prog=deploy/'bin/release/DecoderApp'
 return bs,prog
def task(core):
 keys=[k for k in cases if ('RaceHorsesC'in k)==(core==2)]
 profiles=['Current','S1','S2','S3','F5']
 table=[]
 for rnd in range(6):
    # Warm up once; rotate the order so every version visits every position.
    roll=max(0,rnd-1)
    order=profiles[roll:]+profiles[:roll]
    for k in keys if rnd%2 else keys[::-1]:
        for i,tag in enumerate(order):
            inp,prog=setup(k,tag);sha0=sha(inp)
            d=F/f'wall{core}';d.mkdir(exist_ok=True)
            with (d/'last.log').open('wb')as f:
                p=subprocess.Popen(['taskset','-c',str(core),prog,'-b',inp,'--SEIDecodedPictureHash=1'],cwd=d,env=old.env(),stdout=f,stderr=f)
                _,status,count=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(status)
            txt=(d/'last.log').read_text();assert p.returncode==0 and txt.count('(OK)')==3
            if tag.startswith('S'):assert stamp(int(tag[1]))in txt
            if tag=='F5':assert 'D605'in txt
            if rnd:
                table.append(dict(key=k,core=core,profile=tag,round=rnd,order=i,cpu=count.ru_stime+count.ru_utime,rssKiB=count.ru_maxrss,stream=sha0,decoder=sha(prog),md5=3))
        if rnd:write(d/'points.csv',table)
    print(time.ctime(),core,rnd,flush=True)
 return table
def collect():
 a=[r for c in [2,8]for r in csvread(F/f'wall{c}/points.csv')];assert len(a)==200
 write(F/'cpu.csv',a)
 rows=[];sumrows=[]
 for k in cases:
    pts={}
    for tag in ['Current','F5','S2','S3','S1']:
        v=[r for r in a if r['key']==k and r['profile']==tag]
        assert sorted(int(x['order'])for x in v)==list(range(5))
        b=[float(z['cpu'])for z in v]
        pts[tag]=st.median(b)
        rows.append(dict(key=k,profile=tag,cpu=pts[tag],minimum=min(b),maximum=max(b),relative=100*pts[tag]/pts['Current']))
 write(F/'times.csv',rows)
 agg={}
 for tag in ['Current','F5','S2','S3','S1']:
    f=[z for z in rows if z['profile']==tag];seq=sum(z['cpu']for z in f);agg[tag]=seq
 for tag,c in agg.items():
    q=[z['relative']for z in rows if z['profile']==tag]
    sumrows.append(dict(profile=tag,seconds=c,vs_current=100*c/agg['Current'],vs_F5=100*c/agg['F5'],vs_S2=100*c/agg['S2'],vs_S3=100*c/agg['S3'],low=min(q),high=max(q)))
 write(F/'times_summary.csv',sumrows)
 for a in sumrows:print(a)
if __name__=='__main__':
 if 'run'in sys.argv:
    with cf.ThreadPoolExecutor(2)as pool:list(pool.map(task,[2,8]))
 collect()

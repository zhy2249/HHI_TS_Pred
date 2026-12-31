from allcurves import *
import transfer as longref
def jobs(k):
 if k.startswith('LB_'):
    z=longref.meta(k);n=32
    return [(m,n,prog,file) for m,prog,file in [('J3',m1(3)/'bin/release/DecoderApp',longref.oldfile(k,3)),('F1',V/'final/HHI/bin/release/DecoderApp',V/f'recheck/{k}/1/test.bin'),('F4',root(3,4)/'bin/release/DecoderApp',V/f'recheck/{k}/4/test.bin')]]
 return [(m,3,prog,file)for m,prog,file in [('J3',m1(3)/'bin/release/DecoderApp',wdir(k,3)/'stream.bin'),('F3',V/'checked/HHI/bin/release/DecoderApp',V/f'loop/{k}/loop.bin'),('F5',root(3,5)/'bin/release/DecoderApp',V/f'no_mark/{k}/loop.bin')]]
def bench(core):
 longnames=[k for k in longref.keys if ('PartyScene'in k)==(core==2)and k.endswith(('q22','q37'))]
 short=[k for k in cases() if ('RaceHorsesC'in k)==(core==2)]
 tasks=short+longnames;log=V/f'watch{core}.txt';rows=[]
 schedules=[[0,1,2],[0,1,2],[1,2,0],[2,0,1],[2,1,0],[0,2,1],[1,0,2]]
 for rnd,order in enumerate(schedules):
    for k in tasks if rnd%2 else tasks[::-1]:
        if rnd>4 and k in longnames:continue
        cases0=jobs(k)
        for pos,i in enumerate(order):
            a,n,p,f=cases0[i]
            with log.open('wb')as fp:
                proc=subprocess.Popen(['taskset','-c',str(core),p,'-b',f,'--SEIDecodedPictureHash=1'],cwd=V,stdout=fp,stderr=fp,env=old.env())
                _,s,t=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(s)
            text=log.read_text()
            assert proc.returncode==0 and text.count('(OK)')==n and ('identity=0x'+{'J3':'B501','F1':'D513','F4':'D543','F3':'D533','F5':'D553'}[a]) in text,(k,a,text[-206:])
            if rnd:rows.append(dict(key=k,frames=n,core=core,group=3,profile=a,round=rnd,order=pos,seconds=t.ru_utime+t.ru_stime,rss=t.ru_maxrss,stream=sha(f),decoder=sha(p),md5=n))
        if rnd:write(V/f'time{core}.csv',rows)
    print(time.ctime(),core,'round',rnd,flush=True)
def finish():
 a=[r for c in [2,8]for r in csvread(V/f'time{c}.csv')]
 assert len(a)==192,len(a)
 write(V/'extra_clock.csv',a)
 cost=[];summary=[]
 for f in ['3','32']:
    profiles=['J3','F3','F5']if f=='3'else['J3','F1','F4']
    names=sorted({t['key']for t in a if t['frames']==f})
    total={p:0.0 for p in profiles}
    for k in names:
        for p in profiles:
            v=[float(t['seconds'])for t in a if t['key']==k and t['profile']==p]
            assert len(v)==(6 if f=='3'else 4)
            med=st.median(v)
            if p=='J3':refcpu=med
            total[p]+=med
            cost.append(dict(key=k,frames=f,profile=p,median=med,minimum=min(v),maximum=max(v),ratio=100*med/refcpu))
    for p,m in total.items():
        row=dict(frames=f,profile=p,points=len(names),seconds=m,ratio=100*m/total['J3'],worst=max(q['ratio']for q in cost if q['frames']==f and q['profile']==p));summary.append(row);print(row)
 write(V/'extra_cost.csv',cost);write(V/'time_summary.csv',summary)
if __name__=='__main__':
 if 'run'in sys.argv:
    with cf.ThreadPoolExecutor(2)as p:list(p.map(bench,(2,8)))
 finish()

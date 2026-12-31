from native101 import *
def clock(tag,flavour,n,cpu):
    os.sched_setaffinity(0,{cpu});assert os.sched_getaffinity(0)=={cpu}
    folder=R/tag/('clock_'+flavour)
    exe=checkapp(tag);pool=roster(tag);assert sha(REF/'DecoderApp')==sha_ref
    names={-1:'Current',0:'off',**pool}
    if flavour=='base':names={v:k for v,k in names.items()if v in (-1,0,4,5,6,7,8,9,10,11,12,15,16,17)}
    group=[x for x in sources(PRIMARY) if ('RaceHorsesC'in x[1]or 'FourPeople'in x[1])and x[1].endswith(('22','37'))] if flavour in ('base','pilot')else list(sources(PRIMARY))
    record=[]
    for r in range(n):
        for ix,(sc,k,fn,p) in enumerate(group if r%2==0 else reversed(group)):
            seq=list(names.items());off=((r//2)*3+sum(k.encode()))%len(seq);seq=seq[off:]+seq[:off]
            if r%2:seq.reverse()
            for pos,(v,m) in enumerate(seq):
                folder0=folder/k/str(r)/m
                bit=R/tag/'streams'/m/k/'stream.bin' if v>0 else p/'input.bin'
                u=decode(tag,REF/'DecoderApp' if v<0 else exe,v,bit,folder0,k,fn,p,rawout=False)
                assert u['md5']==fn and u['cpu']>0
                record.append(dict(method=m,round=r,slot=pos,cpu_id=cpu,**u))
            dump(folder/'clock.csv',record)
            print(time.asctime(),tag,flavour,k,r,'checked',len(record),flush=True)
    ref=sum(u['cpu']for u in record if u['profile']==-1)
    summary=[]
    for v,m in names.items():
        seq=[u for u in record if u['profile']==v]
        assert len(seq)==n*len(group)
        cpuall=sum(u['cpu']for u in seq)
        summary.append(dict(tag=tag,plan=flavour,method=m,points=len(group),passes=n,total_s=cpuall,rel=cpuall*100/ref,peak_kib=max(u['rss']for u in seq)))
        print(tag,m,round(cpuall,3),round(cpuall*100/ref,2))
    dump(folder/'means.csv',summary);sync()
if __name__=='__main__':clock(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))


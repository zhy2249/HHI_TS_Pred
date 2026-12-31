from deploy11 import *
def loadcheck():
    bad=[]
    for q in P('/proc').glob('[0-9]*/comm'):
        try:
            n=q.read_text().strip()
            if n.startswith(('EncoderApp','DecoderApp','cc1plus','DMTCP:','lto1','dmtcp_restart')):bad.append(n)
        except (OSError,ValueError):pass
    return bad
def inputs(tag,k,p):
    if tag=='Current':return 'Current',REF/'DecoderApp',-1,p/'input.bin'
    if tag in ('L1','M4','L3','K2'):
        exe=R4/'versions'/tag/'DecoderApp'
        assert sha(exe)==json.loads((exe.parent/'identity.json').read_text())['apps']['DecoderApp']
        nm=json.loads((R4/tag/'version.json').read_text())['model']
        return tag,exe,-1,R4/tag/'streams'/nm/k/'stream.bin'
    if tag in ('E2','C1'):
        src=R3/'versions'/tag;exe=src/'DecoderApp'
        assert sha(exe)==json.loads((src/'identity.json').read_text())['apps']['DecoderApp']
        meta=json.loads((R3/tag/'version.json').read_text())
        bit=R3/tag/'streams'/meta['model']/k/'stream.bin'
        return tag,exe,-1,bit
    if tag in ('W1','U2'):
        src=R2/'versions'/tag;exe=src/'DecoderApp'
        assert sha(exe)==json.loads((src/'identity.json').read_text())['apps']['DecoderApp']
        meta=json.loads((R2/tag/'version.json').read_text())
        return tag,exe,-1,R2/tag/'streams'/meta['model']/k/'stream.bin'
    if tag in ('E101','E10-syntax'):
        return ('E2',R1/'versions/E2/DecoderApp',-1,R1/'E/streams/carry'/k/'stream.bin')if tag=='E101'else ('U3',R10/'versions/U3p/DecoderApp',-1,R10/'U3/streams/syntax'/k/'stream.bin')
    if tag=='E41':return 'S17',S17/'DecoderApp',-1,R10/'hist'/k/'stream.bin'
    if tag=='D101':return 'D1',R1/'versions/D1/DecoderApp',-1,R1/'D/streams/edge'/k/'stream.bin'
    if tag.endswith('_0'):
        name=tag[:-2];return name,checkapp(name),0,p/'input.bin'
    return tag,checkapp(tag),1,R/tag/'streams'/roster(tag)[1]/k/'stream.bin'
def run(label,cycles,keys,short=False):
    assert sha(REF/'DecoderApp')==sha_ref
    z=list(sources(PRIMARY))
    if short:z=[q for q in z if ('FourPeople'in q[1]or 'RaceHorsesC'in q[1])and q[1].endswith(('22','37'))]
    assert len(z)==(4 if short else 28)
    boot=P('/proc/sys/kernel/random/boot_id').read_text().strip()[:8];dest=R/'timing'/label
    target=dest/'clock.csv'
    prev=rows(target)if target.is_file()and target.stat().st_size else []
    lookup={(x['case'],int(x['cycle']),x['method']):x for x in prev}
    todo=[];os.sched_setaffinity(0,{4});assert os.sched_getaffinity(0)=={4}
    # No concurrently active encoder, other decoder or compiler. Recheck before each complete stratum.
    for it in range(cycles):
        for sc,k,n,p in (z if it%2==0 else reversed(z)):
            off=(sum(k.encode())+it//2)%len(keys)
            order=keys[off:]+keys[:off]
            if it%2:order=order[::-1]
            complete=all((k,it,t)in lookup for t in keys)
            if not complete:
                while loadcheck():time.sleep(4)
                start=P('/proc/loadavg').read_text().split()[0]
            for j,tag in enumerate(order):
                actual,exe,mode,bit=inputs(tag,k,p)
                if complete:
                    v=lookup[k,it,tag]
                    assert int(v['slot'])==j and v['decoder']==sha(exe)and v['input']==sha(bit)and int(v['md5'])==n
                    v['cpu']=float(v['cpu']);todo.append(v);continue
                sub=dest/boot/k/str(it)/tag
                x=decode(actual,exe,mode,bit,sub,k,n,p,rawout=False)
                todo.append(dict(method=tag,cycle=it,core=4,boot=boot,slot=j,load_before=start,**x))
            if not complete:
                dump(target,todo)
                print(time.asctime(),label,k,it,len(todo),flush=True)
                sync()
    data=[]
    for tag in keys:
        v=[x for x in todo if x['method']==tag];assert len(v)==cycles*len(z)
        s=sum(x['cpu']for x in v)
        data.append(dict(tag=tag,cpu=s,rel=100*s/data[0]['cpu']if data else 100.,points=len(z),cycles=cycles))
    dump(dest/'totals.csv',data);print(data,flush=True);sync()
if __name__=='__main__':
    k=sys.argv[1]
    run(k,int(sys.argv[2]),['Current',*sys.argv[3:]],k.startswith('pilot'))





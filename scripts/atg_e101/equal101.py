from native101 import *
def main(tags,plan='paired',passes=2):
    os.sched_setaffinity(0,{4})
    assert os.sched_getaffinity(0)=={4} and sha(REF/'DecoderApp')==sha_ref
    for _ in range(400):
        if all((R/tag/'decoded.csv').exists()for tag in tags):break
        time.sleep(3)
    else:raise RuntimeError('missing decoder')
    where=R/plan;sources0=list(sources(PRIMARY))
    sk=tuple(['Current']+tags)
    records=[];order=[]
    # Retain complete six-program strata only. A broken stratum is re-run in its entirety.
    boot=P('/proc/sys/kernel/random/boot_id').read_text().strip()[:8]
    prior=rows(where/'time.csv')if (where/'time.csv').is_file() else []
    banks={(v['case'],int(v['cycle']),v['method']):v for v in prior}
    for i in range(passes):
        for sc,k,n,p in (sources0 if i%2==0 else reversed(sources0)):
            pos=(sum(k.encode())+i//2)%len(sk)
            seq=sk[pos:]+sk[:pos]
            if i%2:seq=seq[::-1]
            done=all((k,i,tag) in banks for tag in seq)
            for slot,tag in enumerate(seq):
                profile=1 if tag!='Current'else -1
                binfile=REF/'DecoderApp'if tag=='Current'else checkapp(tag)
                bit=p/'input.bin'if tag=='Current'else R/tag/'streams'/roster(tag)[1]/k/'stream.bin'
                if done:
                    v=banks[k,i,tag];assert int(v['slot'])==slot and int(v['md5'])==n and v['decoder']==sha(binfile) and v['input']==sha(bit)
                    v['cpu']=float(v['cpu']);v['boot']=v.get('boot','b1b9539c');records.append(v)
                else:
                    rec=decode(tag,binfile,profile,bit,where/boot/tag/k/str(i),k,n,p,rawout=False)
                    records.append(dict(method=tag,cycle=i,slot=slot,core=4,**rec,boot=boot))
            if done:continue
            dump(where/'time.csv',records);sync();print(time.asctime(),plan,k,i,len(records),flush=True)
    out=[]
    for t in sk:
        a=[x for x in records if x['method']==t];s=sum(x['cpu']for x in a)
        assert len(a)==passes*28
        out.append(dict(method=t,total=s,ratio=(100*s/out[0]['total']if out else 100.),rounds=passes,count=len(a)))
    dump(where/'summary.csv',out);sync();print(out,flush=True)
if __name__=='__main__':main(sys.argv[2:],sys.argv[1])


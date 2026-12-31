from models import *
from score import study,sets
def freeze():
    stop=time.time()+900
    while not (out/'weights.json').exists():
        if time.time()>stop:raise RuntimeError('weights incomplete')
        time.sleep(4)
    assert json.loads((out/'fixed.json').read_text())==spec()
    weights=json.loads((out/'weights.json').read_text());assert len(weights)==len(names)*20
    entries=[]
    for m in names:
        for g in range(20):
            path=f'{m}/{g}.trees'
            assert sha(out/path)==weights[path]
            data=list(map(int,(out/path).read_text().split()));n=data[0];i=1;conditions=leaves=0
            for k in range(n):
                size=data[i];i+=1
                for _ in range(size):
                    key,thr,l,rr,value=data[i:i+5];i+=5
                    if key==65535:leaves+=1
                    else:
                        assert key in fields(m)
                        conditions+=1
            assert i==len(data)
            entries.append(dict(name=m,g=g,trees=n,tests=conditions,leaves=leaves,storage=8*(leaves+conditions)))
    dump(out/'sizes.csv',entries)
    write(out/'order.txt',''.join(m+' '+str(int(m in temporal))+'\n'for m in names))
def go():
    compile_cpp('replay_a0')
    freeze();sync()
    for label,tags in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        subprocess.run([R/'replay_a0',R,','.join(tags),'A0'],check=True,env=dict(clean(),OMP_NUM_THREADS='4'))
        for sc,k,n,p in sources(tags):
            assert len(rows(out/'priced'/k/'complete.csv'))==n*len(names)
        study([(m,'A0/streams/'+m,0x6a01+j)for j,m in enumerate(names)],'A0/'+label,[s for s,group in sets.items()if set(group).issubset(tags)])
        print('integer and curve complete',label,flush=True)
if __name__=='__main__':go()


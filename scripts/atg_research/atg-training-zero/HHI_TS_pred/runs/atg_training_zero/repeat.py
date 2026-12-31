from runs import *
def repeat(item):
    part,m=item
    name=f'{part}{m}'
    rev=R/'reruns'/name;rev.mkdir(exist_ok=True,parents=True)
    klist=[k for k in reversed(list(stored)) if stored[k]['part']==part]
    f=R/f'reverse{name}.tsv';synced(f,''.join(f'train\t{stored[k]["cfg"]}\t1\t{task(m,k).relative_to(R)}\n'for k in klist))
    start=Y/'fitted'/f'g{m}.inl'
    ref=R/'solve/upper'/name/'weights.inl'
    dest=rev/'repeated.inl'
    assert sha(start)!=sha(ref)
    if not dest.exists():run(R,[train,'fit','--from-zero','--balance-labels','--group',str(m),'--manifest',f,'--initial',start,'--out',dest],rev/'log')
    print(name,sha(dest)==sha(ref),sha(dest),flush=True)
    assert sha(dest)==sha(ref)
    save(rev/'pass.json',dict(label=name,model=sha(dest),manifest=sha(f),alternative=sha(start),binary=sha(train)))
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(repeat,[(name,m)for name in ('A','B')for m in (1,2,3)]))

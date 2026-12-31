from metrics101 import *
def go(tag,groups):
    a=R/tag
    meta=json.loads((a/'spec.json').read_text());ws=json.loads((a/'weights.json').read_text())
    for k,h in ws.items():assert sha(a/k)==h
    labels=meta['methods']
    write(a/'order.txt',''.join(k+' 0\n'for k in labels))
    compile_cpp('replay101')
    for subset,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if subset not in groups:continue
        subprocess.run([R/'replay101',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
        for sc,k,n,p in sources(scopes):assert len(rows(a/'priced'/k/'complete.csv'))==n*len(labels)
        study([(m,f'{tag}/streams/{m}',int(j,0))for m,j in zip(labels,meta['tags'])],tag+'/'+subset,[g for g,h in sets.items()if set(h).issubset(scopes)])
    print('checked',tag,flush=True)
if __name__=='__main__':go(sys.argv[1],sys.argv[2:])

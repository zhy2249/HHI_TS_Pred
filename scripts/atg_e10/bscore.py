from hub import *
from score import study,sets
def replay(name,parts):
    a=R/name
    manifest=json.loads((a/'fixed.json').read_text());profs=manifest['profiles']
    weights=json.loads((a/'weights.json').read_text())
    for m in profs:
        for g in range(20):
            path=m+'/'+str(g)+'.bound'
            assert sha(a/path)==weights[path]
    write(a/'order.txt',''.join(f'{k} 0\n'for k in profs))
    compile_cpp('replay_bound')
    for label,tags in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if label not in parts:continue
        subprocess.run([R/'replay_bound',R,','.join(tags),name],check=True,env=dict(clean(),OMP_NUM_THREADS='4'))
        for sc,k,n,p in sources(tags):
            assert len(rows(a/'priced'/k/'complete.csv'))==n*len(profs)
        study([(m,name+'/streams/'+m,int(code,0))for m,code in zip(profs,manifest['markers'])],name+'/'+label,[s for s,group in sets.items()if set(group).issubset(tags)])
        print('end',label,flush=True)
if __name__=='__main__':replay(sys.argv[1],sys.argv[2:])

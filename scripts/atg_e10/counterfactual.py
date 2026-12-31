from hub import *
from score import study
def test():
    compile_cpp('proof_opt');compile_cpp('intervene')
    s=subprocess.check_output([R/'proof_opt'],text=True)
    print(s,flush=True)
    write(R/'math.txt',s)
    subprocess.run(['nice','-n','6','taskset','-c','1,3,9,10,11',R/'intervene',R,','.join(PRIMARY)],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
    out=R/'controls'
    data=[x for sc,k,n,p in sources(PRIMARY)for x in rows(out/(k+'.csv'))]
    dump(out/'support.csv',data)
    agg={key:sum(int(v[key])for v in data)for key in list(data[0])[2:]}
    print(agg,flush=True);write(out/'usage.json',json.dumps(agg,indent=2))
    controls=[('deep','U3/streams/deep',0x6d01)]+[(k,'controls/'+k,0x6ef1+i)for i,k in enumerate(['plain','sum','reverse','floorceil'])]
    study(controls,'controls',['CE32'],keep=False)
    match={x['case']:x['sha256']for x in rows(R/'U3/ce/points.csv') if x['name']=='deep'}
    for x in rows(out/'points.csv'):
        if x['name']=='deep':assert match[x['case']]==x['sha256']
    print('controls verified',flush=True)
if __name__=='__main__':test()

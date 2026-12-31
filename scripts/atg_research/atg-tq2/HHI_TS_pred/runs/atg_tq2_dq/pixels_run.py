from ref import *
def go(k):
    d=R/'pixels'/k
    a=run(k,R/'Pixels',d,source(k))
    a.update(values=sha(d/'sse.csv'),rule=sha(R/'weights.h'))
    (d/'verify.json').write_text(json.dumps(a,indent=2))
    v=read(d/'sse.csv')
    sums=[sum(int(row['Y'+str(j)]) for row in v)for j in range(8)]
    print(k,len(v),*(round((x/sums[0]-1)*100,5)for x in sums[1:]),flush=True)
if __name__=='__main__':
    plan=jsonfile(R/'freeze.json');assert sha(R/'weights.h')==plan['hash']
    for k in plan['fitted']+plan['validation']:go(k)

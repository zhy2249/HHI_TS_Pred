"""Same-decoder clock test with and without early DQ repricing. No changes to model between each pair."""
from timing11 import *
def paired():
    current=[x for x in sources(DEV)]
    assert len(current)==8
    os.sched_setaffinity(0,{4});dest=R/'timing/selection'
    records=[];table=rows(M/'decisions/reuse_points.csv')
    for it in range(2):
        for sc,k,n,raw in (current if it==0 else reversed(current)):
            tags=['Current','K2','W1','M4','H1']
            h=sum(k.encode())%len(tags);tags=tags[h:]+tags[:h]
            serial=[(name,b)for name in tags for b in (0,1)]
            for pos,(tag,choice)in enumerate(serial if it==0 else reversed(serial)):
                if tag=='Current':actual,exe,mode,old=inputs(tag,k,raw);latest=R/'native/Q3'/k/'stream.bin'
                else:
                    actual,exe,mode,old=inputs(tag,k,raw)
                    r=R2 if tag=='W1'else R if tag=='H1'else R4
                    model=json.loads((r/tag/'version.json').read_text())['model']
                    home=R/'side'if tag=='W1'else R/'side/quad'
                    latest=home/tag/'streams'/model/k/'stream.bin'
                bit,meta=(latest,R/'side/trace'/k)if choice else (old,raw)
                name=tag if not choice else 'Q3'if tag=='Current'else tag+'+Q3'
                row,=[x for x in table if x['case']==k and x['name']==name]
                assert sha(bit)==row['sha256']
                while loadcheck():time.sleep(2)
                v=decode(actual,exe,mode,bit,dest/str(it)/k/name,k,n,meta,rawout=False)
                records.append(dict(parent=tag,name=name,core=4,choice=choice,round=it,slot=pos,**v))
            dump(dest/'clock.csv',records);print('CPU',k,it,len(records),flush=True);sync()
    pairs=[]
    for tag in ['Current','K2','W1','M4','H1']:
        r=[x for x in records if x['parent']==tag]
        assert len({x['decoder']for x in r})==1
        a,b,c,d=[sum(x['cpu']for x in r if x['round']==j and x['choice']==h)for j in range(2)for h in range(2)]
        pairs.append(dict(tag=tag,count=len(r),original=a+c,new=b+d,ratio=100*(b+d)/(a+c),forward=100*b/a,reverse=100*d/c))
    dump(dest/'pairs.csv',pairs);sync()
if __name__=='__main__':
    while not(R/'timing/increment/totals.csv').is_file()or not(M/'decisions/reuse_decoded.csv').is_file():time.sleep(5)
    paired()

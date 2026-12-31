from trees import *
def samples(m):
    lb=next(P(x.split()[-1])for x in (A/'files.txt').read_text().splitlines()if x.split()[1]=='BasketballDrill_s192_q27')/'input.bin'
    ra=X/'anchors/RA_Johnny_s352_n33_q37/stream.bin'
    samples=[('train','LB_HIGH',lb,8),('train','RA_HIGH',ra,33),('valid','LB_crop',X/'pilot/LB/old0/v.bin',9),('test','RA_crop',X/'pilot/RA/old0/v.bin',41)]
    prog=tree(m)/'bin/release/CabacModelCollect';out=R/'examples'/f'g{m}';out.mkdir(exist_ok=True,parents=True)
    rows=[];items=[]
    for split,tag,src,n in samples:
        target=out/(tag+'.cmt')
        if not target.exists():
            run(R,[prog,'-b',src,'-o',target],out/(tag+'.log'))
        log=(out/(tag+'.log')).read_text()
        assert log.count('(OK)')==n and f'CabacModelCollect group={m} substreams={n}'in log,log[-340:]
        print(m,tag,log.splitlines()[-1],target.stat().st_size,flush=True)
        rows.append(f'{split}\t{tag}\t1\t{target.name}\n')
        items.append(dict(group=m,split=split,tag=tag,input=sha(src),trace=sha(target),frames=n))
    synced(out/'train.tsv',''.join(rows));save(out/'inputs.json',items)
if __name__=='__main__':
 for i in sys.argv[1:]:samples(int(i))

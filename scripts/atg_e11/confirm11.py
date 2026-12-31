"""Fail before timing if a legacy short name would select a different program or stream."""
from timing11 import *
methods=['Current','K2','W1','M4','B2','F4','F5','V2','V3','V4']
def confirm():
    bykey={(x['case'],x['name']):x for x in rows(M/'main/points.csv')}
    previous={};verified=[]
    for tag in methods:
        base=R2 if tag=='W1'else R4 if tag in ('K2','M4')else R
        prog=sha_ref if tag=='Current'else json.loads((base/'versions'/tag/'identity.json').read_text())['apps']['DecoderApp']
        for _,k,n,p in sources(PRIMARY):
            nm,exe,mode,blob=inputs(tag,k,p)
            u=bykey[k,tag]
            assert nm==tag and sha(exe)==prog and sha(blob)==u['sha256'] and int(u['frames'])==n==32,(k,tag)
            assert mode==(1 if tag in ['B2','F4','F5','V2','V3','V4']else -1)
            previous[tag,k]=(prog,u['sha256'])
            verified.append(dict(method=tag,case=k,decoder=prog,input=u['sha256'],frames=n))
    assert len(verified)==280
    dest=M/'time/identity'
    dump(dest/'before.csv',verified)
    orig=rows(R/'timing/increment/clock.csv');notes=[]
    for x in orig:
        a,k=x['method'],x['case']
        wrong=a in ('V2','V3')
        ref=previous[a,k]
        assert (ref==(x['decoder'],x['input']))!=wrong
        if wrong:
            hdr=json.loads((R2/a/'version.json').read_text())
            assert sha(R2/'versions'/a/'DecoderApp')==x['decoder'] and sha(R2/a/'streams'/hdr['model']/k/'stream.bin')==x['input']
        notes.append(dict(actual_method=('E10.2-'+a if wrong else a),matched=int(not wrong),**x))
    assert len(notes)==560 and sum(u['matched']for u in notes)==448
    dump(dest/'superseded.csv',notes)
    print('verified all',len(verified),'program and stream pairs; superseded',len(notes),flush=True);sync()
if __name__=='__main__':
    confirm()
    while not (R/'fallback/complete.txt').exists():time.sleep(4)
    run('confirmed',2,methods)


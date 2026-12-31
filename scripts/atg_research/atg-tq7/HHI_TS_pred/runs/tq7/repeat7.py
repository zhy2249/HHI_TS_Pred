from bench7 import *
def verify():
 data=csvread('decode_rounds.csv');out=[]
 for stage in range(1,4):
    def one(t):
        old=[0,2,4,6][(t+stage)%4];rows=[];d=f/'bench'/('second'+str(old));d.mkdir(exist_ok=True)
        for j in range(7):
            order=['Current','C2off','C2']
            spin=(2*stage+j)%3;order=order[spin:]+order[:spin]
            if j>3:order=order[::-1]
            for k in feedback4.cases()[t::4][::1 if j%2 else -1]:
                for i,mode in enumerate(order):
                    b={'Current':e_base,'C2':L2,'C2off':C0}[mode]/'bin/release/DecoderApp'
                    ip=H/k/'C2/loop.bin' if mode=='C2'else feedback4.info(k)['stream']
                    c,tx=measure([b,'-b',ip,'--SEIDecodedPictureHash=1'],d,old)
                    assert tx.count('(OK)')==3
                    if j:rows.append(dict(key=k,mode=mode,round=j,order=i,core=old,cpu=c,sha=sha(b),md5=3))
        return rows
    with cf.ThreadPoolExecutor(4)as pool:ds=sum(pool.map(one,range(4)),[])
    out.extend([dict(**q,batch=stage)for q in ds]);write('decode_more.csv',out)
    print(time.ctime(),stage,'done',flush=True)
def collect():
 d=[dict(**v,batch='0')for v in csvread('decode_rounds.csv')]+csvread('decode_more.csv')
 assert len(d)==576
 res=[];summary=[];pair=[]
 for stage in range(4):
    q=[r for r in d if int(r['batch'])==stage]
    for k in feedback4.cases():
        for tag in ('Current','C2off','C2'):
            p=[r for r in q if r['key']==k and r['mode']==tag]
            assert len(p)==6 and len(set(r['core']for r in p))==1
            assert all([r['order']for r in p].count(str(i))==2 for i in range(3))
            v=[float(r['cpu'])for r in p]
            res.append(dict(batch=stage,key=k,mode=tag,core=int(p[0]['core']),cpu=st.median(v),minimum=min(v),maximum=max(v)))
 for k in feedback4.cases():
    t={m:sum(g['cpu']for g in res if g['key']==k and g['mode']==m)for m in ['Current','C2','C2off']}
    pair.append(dict(key=k,**t,relative=100*t['C2']/t['Current'],relativeOff=100*t['C2']/t['C2off']))
 for j in [0,1,2,3,'all']:
    q=[r for r in res if j=='all'or j==r['batch']]
    t={m:sum(g['cpu']for g in q if g['mode']==m)for m in ['Current','C2','C2off']}
    summary.append(dict(batch=j,**t,relative=100*t['C2']/t['Current'],relativeOff=100*t['C2']/t['C2off']))
 write('decode_medians.csv',res);write('decode_pairs.csv',pair);write('decode_all.csv',summary);print(summary[-1])
if __name__=='__main__':
 if 'run'in sys.argv:verify()
 collect()

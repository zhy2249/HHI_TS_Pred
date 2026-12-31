from stream import *
F=W/'runs/atg_training_cv2'
sys.path.insert(0,str(F))
import folds
ledger=codec.ledger
ledger.self_test()
keys=[k for k,z in folds.data.items()if z['title'] in ['PartyScene','KristenAndSara']and z['cfg']=='LB']
assert len(keys)==8
def meta(k):
 v=folds.data[k]
 src,md=old.checks(v);p=load(F/f'anchors/{k}/done.json')
 assert sha(v['file'])==p['source']==p['stream'] and len(md)==32
 return dict(key=k,n=32,title=v['title'],width=p['w'],height=p['h'],fps=p['fps'],qp=v['q'],ref=v['file'],md=md,start=v['start'],anchor=p)
def oldfile(k,g):return F/f'streams/M1/{g}/{k}/stream.bin'
def folder(k,g,e):return V/f'long/{k}/{g}{e}'
def exe(g,e):
 if not g:return ref
 if not e:return m1(g)/'bin/release/DecoderApp'
 return root(g,e)/'bin/release/DecoderApp'
def stream(k,g,e):
 if not g:return meta(k)['ref']
 if not e:return oldfile(k,g)
 return folder(k,g,e)/'stream.bin'
variants=[(0,0),(2,0),(2,1),(3,0),(3,1),(3,2)]
def pictures(k):
 a=meta(k);seq=U/f'cfg/per-sequence/{a["title"]}.cfg';txt=seq.read_text()
 path=P.home()/'videos'/('classC'if a['title']=='PartyScene'else'classE')/re.search(r'^InputFile\s*:\s*(\S+)',txt,re.M)[1]
 n=a['width']*a['height'];sz=n*3//2
 with path.open('rb')as fp:fp.seek(sz*a['start']);s=fp.read(sz*32)
 assert hashlib.sha256(s).hexdigest()==a['anchor']['raw']
 return np.frombuffer(s,'u1').reshape(32,sz)[:,:n].astype(np.int32)*4
def verify(k):
 a=meta(k);r=a['anchor'];raw0=pictures(k);N=raw0.shape[1];qb=a['qp']
 rows=[];frames=[];yref=None;gold={};md=a['md']
 for g,e in variants:
    d=folder(k,g,e);d.mkdir(exist_ok=True,parents=True)
    if g:
        sm=load(oldfile(k,g).with_name('ok.json'))
        assert sm['stream']==sha(oldfile(k,g))and sm['recon']==r['rec']and sm['verified']==32
    if e:
        actual(dict(a,stream=oldfile(k,g)),g,e)
    compressed=stream(k,g,e);dec=exe(g,e);bits=old.count(compressed.read_bytes())
    with tempfile.TemporaryDirectory(dir=d)as tmp:
        target=P(tmp)/'output.yuv'
        text=codec.decoded(dec,compressed,d,md,'decode',target)
        if g:assert f'identity=0x{marker(g,e):04X}'in text
        rec=sha(target);img=np.fromfile(target,'<i2').reshape(32,-1)
        assert img.size==32*N*3//2
        if not e:
            assert rec==r['rec']
            yref=img
        else:
            assert np.array_equal(yref[:,N:],img[:,N:])
            if e in gold:assert rec==gold[e]
            gold[e]=rec
        diff=(raw0-img[:,:N]).astype(np.int64);sse=(diff*diff).sum(1)
        ps=10*np.log10(N*1020**2/sse);Y=float(ps.mean())
        if e==0:assert abs(Y-r['y'])<1e-8,(k,Y,r['y'])
        if not g:assert bits==r['bits']
        changed=(yref[:,:N]!=img[:,:N]).sum(1)
        for i in range(32):frames.append(dict(key=k,group=g,rule=e,poc=i,changed=int(changed[i]),sse=int(sse[i]),Y=float(ps[i])))
    row=dict(key=k,sequence=a['title'],start=a['start'],qp=qb,group=g,rule=e,n=32,tag=f'{marker(g,e):04X}'if g else'Current',stream=sha(compressed),decoder=sha(dec),hashes=len(md),reconstruction=rec,base_rec=r['rec'],changes=int(sum(changed)),bits=bits,rate_kbps=bits*r['fps']/32000,Y=Y,U=r['u'],V=r['v'],delta_y=Y-r['y'],header_vs_m1=bits-sm['bits']if g else 0,anchor=r['stream'],rawhash=r['raw'],config=r['config_sha'],seq=r['seq_sha'])
    rows.append(row);save(d/'ok.json',row)
    print(k,g,e,'bits',bits,'deltaY',round(row['delta_y'],6),flush=True)
 write(V/'long'/k/'frames.csv',frames)
 return rows
pairs=[((2,0),(0,0)),((3,0),(0,0)),((2,1),(2,0)),((3,1),(3,0)),((3,2),(3,0)),((3,1),(3,2)),((2,1),(0,0)),((3,1),(0,0))]
def report():
 data=[load(folder(k,g,e)/'ok.json')for k in keys for g,e in variants]
 write(V/'signals.csv',data)
 results=[];points=[];qpout=[];sums=[]
 for new,oldid in pairs:
    get=lambda k,profile:next(s for s in data if s['key']==k and (s['group'],s['rule'])==profile)
    def label(spec):
        g,e=spec;return 'Current'if not g else ('W1'if g==2 else'J3-Add')+(''if not e else '+F'+str(e))
    base=dict(model=label(new),ref=label(oldid))
    for name in ['PartyScene','KristenAndSara']:
        pts=[]
        for k in keys:
            t=get(k,new);p=get(k,oldid)
            if t['sequence']!=name:continue
            row=dict(**base,sequence=name,key=k,qp=t['qp'],status='measured',anchor_record_status='pass',test_record_status='pass',anchor_rate_kbps=p['rate_kbps'],test_rate_kbps=t['rate_kbps'],anchor_bits=p['bits'],test_bits=t['bits'],anchor_sha=p['stream'],test_sha=t['stream'])
            for c in 'YUV':row['anchor_psnr_'+c.lower()+'_db']=p[c];row['test_psnr_'+c.lower()+'_db']=t[c]
            pts.append(row)
        points.extend(pts);m=ledger.sequence_result(pts);assert m['status']=='complete',m
        results.append(dict(**base,sequence=name,**m))
        for q in old.qps:
            v=ledger.qp_result(pts,q);assert v['status']=='calculated';qpout.append(dict(**base,sequence=name,**v))
    avg=dict(**base,**{c:st.mean(r[c]for r in results[-2:])for c in ledger.BD})
    sums.append(avg);print(base,*[round(u['bd_611_pct'],6)for u in results[-2:]],round(avg['bd_611_pct'],6))
 for name,rows in [('curves',results),('points',points),('qps',qpout),('results',sums)]:write(V/(name+'.csv'),rows)
if __name__=='__main__':
 if 'collect'in sys.argv:
    with cf.ThreadPoolExecutor(3)as pool:list(pool.map(verify,keys))
 report()

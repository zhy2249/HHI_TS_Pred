from data import *
import data as archive
import collect,feedback4
f=P(__file__).resolve().parent
proj=f.parents[1];oldroot=root
deploy=proj.parent
e_base=f/'anchorApp'
heads={'learn':['BQMall','Johnny','PartyScene'],'select':['BasketballDrill','KristenAndSara'],'eval':['RaceHorsesC','FourPeople']}
groups=transfer.folds.data
def ids(role,cfg='LB',Q=(22,27,32,37)):
 return [k for k,a in groups.items()if a['cfg']==cfg and a['title']in heads[role]and a['q']in Q]
learn=ids('learn','LB',(22,32,37))+ids('learn','RA',(27,))
dev7=ids('select','LB',(27,37))+ids('select','RA',(32,))
eval7=ids('eval')+ids('eval','RA',(32,))
def cd(k):return f/'data'/k
def role(k):
 for part in heads:
    if groups[k]['title']in heads[part]:return part
 raise ValueError(k)
def rawinfo(k,media=False):
 a=groups[k];r=load(transfer.F/f'anchors/{k}/done.json')
 raw,md=old.checks(a);n=a['n'];assert len(md)==n and r['stream']==r['source']==sha(a['file'])==a['digest'] and r['bits']==old.count(raw)
 h,w=r['h'],r['w'];seq=proj/f"cfg/per-sequence/{a['title']}.cfg"
 conf=proj/('cfg/encoder_lowdelay_nx2High.cfg'if a['cfg']=='LB'else'cfg/encoder_randomaccess_nx2High.cfg')
 assert sha(seq)==r['seq_sha'] and sha(conf)==r['config_sha']
 rawfile=re.search(r'^InputFile\s*:\s*(\S+)',seq.read_text(),re.M)[1]
 src=next(t for t in [P.home()/'videos'/q/rawfile for q in ('classC','classE')]if t.is_file())
 info=dict(case=k,role=role(k),title=a['title'],cfg=a['cfg'],start=a['start'],n=n,qp=a['q'],fps=r['fps'],w=w,h=h,bits=r['bits'],raw=r['raw'],stream=r['stream'],reference=r['rec'],config=r['config_sha'],seq=r['seq_sha'])
 if media:
    size=w*h*3//2
    with src.open('rb')as fp:fp.seek(size*a['start']);chunk=fp.read(size*n)
    assert len(chunk)==size*n and hashlib.sha256(chunk).hexdigest()==info['raw']
    return info,md,a['file'],np.frombuffer(chunk,'u1').reshape(n,size)
 return info
def trace(k):
 a,md,s,src=rawinfo(k,True)
 z=cd(k);z.mkdir(exist_ok=True,parents=True)
 pr=here/'reader/Trace'
 snap=here/'capture'/k
 if (z/'start.json').exists():
    b=load(z/'start.json')
    assert b['stream']==a['stream']and b['hash']==sha(z/'tu.bin');return b
 if (snap/'tu.bin').exists():
    oldm=load(snap/'record.json')
    assert oldm['tu']==sha(snap/'tu.bin') and a['reference']==oldm['r']and a['stream']==oldm['p'] and a['raw']==oldm['raw']
    for n in ['tu.bin','sign.bin']: (z/n).symlink_to(snap/n)
    a.update(origin='PD',decoder=oldm['decoder'])
 else:
    with tempfile.TemporaryDirectory(dir=z)as wd:
        temp=P(wd);src[:,:a['w']*a['h']].tofile(temp/'Y.bin')
        (temp/'size.txt').write_text(f"{a['w']} {a['h']} {a['n']}\n")
        y=temp/'recon.yuv';codec.decoded(pr,s,temp,md,'collect',y)
        assert sha(y)==a['reference']
        for n in ['tu.bin','sign.bin','collect.log']:(temp/n).replace(z/n)
    a.update(origin='TQ7',decoder=sha(pr))
 a.update(md5=len(md),hash=sha(z/'tu.bin'),cost=sha(z/'sign.bin'))
 save(z/'start.json',a)
 print(k,'PASS',a['bits'],a['origin'],flush=True);return a
def block7(k):
 fl=cd(k);p=fl/'tu.bin';assert sha(p)==load(fl/'start.json')['hash']
 u=np.fromfile(p,'<i4');i=0
 while i<len(u):
    h=tuple(map(int,u[i:i+26]));i+=26
    N=h[3]*h[4];b=u[i:i+6*N].reshape(N,6);i+=6*N
    if not h[12]:yield h,b
 assert i==len(u)
if __name__=='__main__':
 if 'dev' in sys.argv:series=learn+dev7
 elif 'eval'in sys.argv:series=eval7
 else:raise SystemExit()
 with cf.ThreadPoolExecutor(3)as pool:rows=list(pool.map(trace,series))
 write(f/('train_obs.csv'if 'dev'in sys.argv else 'hold_obs.csv'),rows)

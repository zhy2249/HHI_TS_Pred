from shared import *
from collections import Counter
sys.path.insert(0,str(T/'atg-e9-lab/HHI_TS_pred/scripts/atg_e81'))
from streams import nal,typ,escape,count,rewrite
def signal(data,version):
 out=bytearray();n=0
 for pre,u in nal(data):
    if typ(u)==17:
        n+=1;head=u[:1+(u[0]&1)]
        raw=u[len(head):].replace(b'\0\0\3',b'\0\0');x=int.from_bytes(raw,'big')
        k=(x&-x).bit_length()-1
        assert 0<=k<8 and not ((x>>(k+1))&1)
        x=(((x>>(k+2))<<25)|(1<<24)|(1<<16)|version)*2+1
        u=head+escape((x<<k).to_bytes(len(raw)+3,'big'))
    out+=pre+u
 assert n>=1
 return bytes(out)
def catalog():
 refs={x['case']:x for x in rows(A/'cases.csv')}
 data={}
 for l in (A/'files.txt').read_text().splitlines():
    tag,key,n,p=l.split();z=refs[key];t=z['title'];q=int(z['qp']);s=int(z['start'])
    role='fit'if tag in ['fit','transfer']else'dev'if tag=='extra'and q in [27,37]else'test'if (t,s) in [('BQMall',64),('Johnny',64)]else None
    if role:data[key]=dict(role=role,cfg='LB',title=t,start=s,n=int(n),q=q,file=P(p)/'input.bin',log=P(p)/'encode.log',digest=z['sha256'],kind='legacy',ip=-1)
 for t,s,qs,role in [('BasketballDrill',192,qps,'fit'),('PartyScene',96,qps,'fit'),('RaceHorsesC',128,[27,37],'dev'),('BQMall',256,qps,'test'),('FourPeople',320,[27,37],'fit'),('Johnny',352,qps,'fit'),('Johnny',64,qps,'test')]:
    for q in qs:
        key=f'RA_{t}_s{s}_n33_q{q}'
        if t in ['FourPeople','Johnny']:
            p=R/'anchors'/key; h=load(p/'done.json')['hash'] if (p/'done.json').exists()else'';kind='native';ip=32 if s==64 else 64
            if s==64 and q==22:
                p=Q/'round/Current/RA_Johnny_s64_f33_q22'; kind='readOnlyCurrent';hold=load(p/'verify.json');h=hold['hash']
                assert hold['frames']==hold['md5ok']==33 and hold['encoder']==sha(baseline/'EncoderApp') and hold['cfg']==sha(W/'cfg/encoder_randomaccess_nx2High.cfg')and hold['cfgseq']==sha(W/'cfg/per-sequence/Johnny.cfg')
        else:
            d=TS/key/'reference';item=load(d/'ok.json');p=d/item['attempt']
            sig=item['signature'];h=item['outputs']['stream.bin'];kind='RA_reference';ip=int(next(x for x in sig['flags']if 'IntraPeriod'in x).split('=')[1])
            assert sig['tree']=='6d0082bf83a83b4e286d80cffacb7cd1a6adaa93' and sig['role']=='reference'
            assert [sig[x]for x in ('sequence','start','frames','qp')]==[t,s,33,q]
            assert sha(p/'encode.log')==item['outputs']['encode.log']
        data[key]=dict(role=role,cfg='RA',title=t,start=s,n=33,q=q,file=p/'stream.bin',log=p/('enc.log'if kind=='readOnlyCurrent'else'encode.log'),digest=h,kind=kind,ip=ip)
 for x,y in itertools.combinations(data.values(),2):
    if x['title']!=y['title']or x['role']==y['role']:continue
    assert x['start']+x['n']<=y['start']or y['start']+y['n']<=x['start']
 return data
cases=catalog()
def checks(z):
 src=z['file'].read_bytes()
 assert hashlib.sha256(src).hexdigest()==z['digest'],z['file']
 if z['kind']=='legacy':
    h=load(z['file'].parent/'ready.json')
    assert h['hash']==z['digest']
    md=h['md5']
 else:
    s=z['log'].read_text(errors='replace')
    md=re.findall(r'\[MD5:([0-9a-f,]+)\]',s)
    assert 'SignPred:4'in s
    if z['kind']in ('native','readOnlyCurrent'):assert 'TS_FIXED_PREDICTOR=current'in s
    else:
        sig=load(z['file'].parent.parent/'ok.json')['signature']
        assert sig['programs']['EncoderApp']==sha(P.home()/'HHI/HHI_TS_pred/build/retrained-cabac-20261211-verified/reference-bin/EncoderApp')
 assert len(md)==z['n'] and sum(bool(typ(u)&8)for a,u in nal(src))==z['n'],(len(md),z['file'])
 return src,md
ids={'old1':(0xA201,0xA211),'old2':(0x5D01,0x5D01),'old3':(0xB401,0xB421),'mix1':(0xA301,)*2,'mix3':(0xB501,)*2}
ids.update({'prod1':ids['mix1'],'prod3':ids['mix3'],'prod2':ids['old2']})
def trans(name,version,k,z,dump=False):
 f=R/'probe'/name/version
 target=name+'_'+version
 out=R/'tapes'/target/k;out.mkdir(exist_ok=True,parents=True)
 (out/'alt').mkdir(exist_ok=True)
 stamp=out/'ok.json'
 if stamp.exists():
    info=load(stamp)
    assert info['exe']==sha(f)and info['input']==z['digest']and(not dump or info['trace'])and sha(out/'test.bin')==info['hash']
    return info
 src,md=checks(z)
 with open(out/'log','wb')as log:
    task=subprocess.run([f,'-b',z['file']],cwd=out,stdout=log,stderr=log,env=dict(env(),**({'MX_DUMP':'1'}if dump else{})))
 txt=(out/'log').read_text(errors='replace')
 assert task.returncode==0,(target,k,txt[-320:])
 hit=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',txt)
 assert hit==md,(k,len(hit),len(md))
 same,d=rewrite(src,out,out,z['n']);assert same==src and not any(d)
 obj,changes=rewrite(src,out,out/'alt',z['n'])
 marker=ids[name][z['cfg']=='RA']
 packed=signal(obj,marker)
 (out/'test.bin').write_bytes(packed)
 for path in ([out/'test.bin']+([out/'trace.dat']if dump else [])):
    with path.open('rb')as fh:os.fsync(fh.fileno())
 r=dict(key=k,exe=sha(f),input=z['digest'],hash=sha(out/'test.bin'),bits=count(src),newbits=count(packed),delta=100*(count(packed)/count(src)-1),frames=changes,trace=(out/'trace.dat').stat().st_size if dump else 0)
 put(stamp,r)
 print(target,k,round(r['delta'],4),r['trace'],flush=True)
 return r
if __name__=='__main__':
 print(Counter(z['role'] for z in cases.values()))
 if len(sys.argv)==1:
    for k,z in cases.items():
        if z['digest']:checks(z)
    print('validated inputs')
 else:
    key=sys.argv[3]
    trans(sys.argv[1],sys.argv[2],key,cases[key],True)

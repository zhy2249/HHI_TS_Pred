from combine import *
from streams import read
import land,land2,more,time,shutil
def create(name):
    ext=r/'ce';items=[]
    root=r/'independent' if name=='market'else r/'fresh'
    for q in ([37]if name=='market'else [22,27,32,37]):
        key='lowdelay_MarketPlace_s160_f3_q37' if name=='market'else f'lowdelay_RitualDance_s256_f8_q{q}'
        size=3 if name=='market'else 8
        a=root/key/'Current'if name=='market'else root/key
        proof=json.loads((a/'ok.json').read_text())
        assert proof['job']['encoder']==sha(src/'EncoderApp') and proof['job']['decoder']==sha(src/'DecoderApp')
        assert proof['sha']==sha(a/'stream.bin') and proof['rec']==sha(a/'rec.yuv')==sha(a/'verify.yuv')
        samples=a/'encode.log'
        x=ext/'data'/key;x.mkdir(exist_ok=True,parents=True)
        for u,v in [('input.bin','stream.bin'),('encode.log','encode.log')]:
            if (x/u).exists():assert sha(x/u)==sha(a/v)
            else:shutil.copyfile(a/v,x/u)
        ready=x/'ready.json'
        if not ready.exists() or not ready.stat().st_size:
            md=read(r8/'probe/observer',x/'input.bin',x,size)
            assert md==re.findall(r'\[MD5:([0-9a-f,]+)\]',samples.read_text())
            ready.write_text(json.dumps(dict(hash=sha(x/'input.bin'),md5=md,reader=sha(r8/'probe/observer'))))
        price9.digits.update(RitualDance=60,MarketPlace=60)
        price9.data(name,key,size,x)
        items.append(f'{name} {key} {size} {ext}\n')
    (ext/(name+'.txt')).write_text(''.join(items))
    more.extend(name)
    for sample in [x for x in inventory()if x[0]==name]:
        land.run(sample);land2.run(sample)
    subprocess.run(['sync','-f',r],check=True)
    def invoke(exe,*args):
        subprocess.run([r/exe,r,name,*args],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    invoke('basis');more.refresh(name)
    invoke('prj','s1')
    invoke('temporal9','s2')
    price('actual_'+name,[name],'s1_med')
    load()
    for version,system,folder,mode in [('E85-M',m,'rows',-1),('S1-med',r/'versions/S1','s1_med',3),('S2-high',r/'versions/S2','s2_high',5),('S2-med',r/'versions/S2','s2_med',6),('S2-lite',r/'versions/S2','s2_lite',7)]:
        results=[]
        for sc,k,n,p in inventory():
            if sc!=name:continue
            dst=r/('actual_'+name)/k/version
            f=r/folder/k/'stream.bin'
            z=check_native.decode(system/'DecoderApp',f,dst,k,n,p,mode)
            ref=root/k/'Current' if name=='market'else root/k
            assert z['output']==sha(ref/'rec.yuv')
            (dst/'rec.yuv').unlink()
            if version=='E85-M':assert 'ATG E8.5 SPS profile=5' in (dst/'decoder.log').read_text()
            if name=='market'and version in ('E85-M','S1-med','S2-med'):
                other=root/k/version/'stream.bin';assert f.read_bytes()==other.read_bytes(),(version,k)
            results.append(z)
        save(r/('actual_'+name)/(version+'_validation.csv'),results)
    print('independent check complete',name)
if __name__=='__main__':create(sys.argv[1])

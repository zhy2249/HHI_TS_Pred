"""Read candidate streams with the instrumented HHI decoder. Model selected out of band."""
import sys,json,re,csv
from pathlib import Path
from streams import sha,read,rewrite,count,nal,typ,escape
def signal(data,version):
    out=bytearray()
    n=0
    for pre,unit in nal(data):
        if typ(unit)==17:
            n+=1
            preamble=unit[:1+(unit[0]&1)]
            raw=unit[len(preamble):].replace(b'\0\0\3',b'\0\0')
            x=int.from_bytes(raw,'big')
            k=(x&-x).bit_length()-1
            assert (0<=k<8) and not ((x>>(k+1))&1)
            suffix=((x>>(k+2))<<25)|(1<<24)|(1<<16)|version
            marked=((suffix*2+1)<<k).to_bytes(len(raw)+3,'big')
            unit=preamble+escape(marked)
        out+=pre+unit
    assert n==1
    return bytes(out)

def check(root,stage,dest,er,models):
    rows=[]
    probe=root/'live/pathReader'
    for role,name,k in (s.split() for s in (root/(stage+'.txt')).read_text().splitlines()):
        k=int(k);folder=root/'data'/name
        a=json.loads((folder/'ready.json').read_text())
        for model in models:
            alt=root/dest/name/model
            current=(folder/'input.bin').read_bytes()
            blob,gain=rewrite(current,folder,alt,k)
            (alt/'trial.bin').write_bytes(blob)
            signed=signal(blob,0xe414 if model=='e41' else 0xe801)
            # The marked image is a measurement of signaling overhead only.
            # A matching prototype reads trial.bin with this same model out-of-band.
            check=alt/'checked'
            md5=read(probe,alt/'trial.bin',check,k,dict(E8_POLICY=str((root/(model+'.tbl')).resolve()),
              E8_BASE=str((root/'base.tbl').resolve())))
            assert a['md5']==md5
            delta=[];vcl=[]
            for i in range(k):
                for ext in ('ev','rbsp'):
                    p=f'{i}.{ext}'
                    assert (alt/p).read_bytes()==(check/p).read_bytes(),(name,model,p)
                for ext in ('view','gates'):
                    p=f'{i}.{ext}'
                    b=(check/p).read_bytes() if (check/p).exists() else b''
                    assert (folder/p).read_bytes()==b
                delta.append(8*((folder/f'{i}.rbsp').stat().st_size-(alt/f'{i}.rbsp').stat().st_size))
            old=None
            if model=='e41':
                if role in ('test','move'): old=er/'verified/CE/d4'/name/'captured'
                else: old=er/'verified/archive/d4'/name/'captured'
                if not (old/'0.rbsp').exists():old=None
                if old:
                    for i in range(k):
                        assert (old/f'{i}.rbsp').read_bytes()==(alt/f'{i}.rbsp').read_bytes(),(old,i)
            rows.append(dict(role=role,case=name,model=model,frames=k,current=count(current),
                 saved_rbsp=sum(delta),saved_vcl=sum(gain),epb_saving=sum(gain)-sum(delta),
                 signal=count(signed)-count(blob),net_saving=count(current)-count(signed),per_vcl=gain,
                 md5=md5,input_hash=sha(current),trial_hash=sha(blob),archive_checked=bool(old)))
            print(role,name,model,rows[-1]['current'],sum(delta),sum(gain),rows[-1]['net_saving'],flush=True)
    (root/dest/'native.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError("enable assertions")
    root,stage,dest,er=sys.argv[1:5]
    check(Path(root),stage,dest,Path(er),sys.argv[5:])

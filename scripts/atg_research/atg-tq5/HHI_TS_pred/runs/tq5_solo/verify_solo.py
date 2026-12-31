from solo import *
from zipfile import ZipFile,ZIP_DEFLATED
import difflib
def check():
    for g in (3,5):
        for name in ['EncoderApp','DecoderApp']:
            b=prod(g)/name
            sym=subprocess.check_output(['nm','-C',b],text=True)
            assert all(s not in sym for s in ['e10::','e10weights::','e10::State::run','e10::modelFingerprint'])
            assert 'TrQuant::tq5Project' in sym
    report=[]
    for e in (3,5):
        dec=prod(e)/'DecoderApp'
        for k in cases():
            m=info(k);d=base/f'out/{e}/{k}';q=load(d/'pass.json')
            assert q['decoder']==sha(dec)and q['output']==sha(d/'checked.yuv')and q['stream']==sha(d/'test.bin')
            with tempfile.TemporaryDirectory(dir=d)as scratch:
                td=P(scratch);out=td/'current.yuv'
                codec.decoded(dec,m['stream'],td,m['hashes'],'baseline',out)
                assert sha(out)==sha(wdir(k,0)/'rec.yuv')
                for name,f in [('cross',base/f'out/{8-e}/{k}/test.bin'),('joint',parent(k,e)/'loop.bin')]:
                    trial=subprocess.run([dec,'-b',f],cwd=td,env=old.env(),capture_output=True)
                    assert trial.returncode!=0 and b'TQ5 standalone profile mismatch'in trial.stdout+trial.stderr
                # Return only the first Current VCL to verify a fixed entrance, charge complete SPS.
                current=m['stream'].read_bytes();solo=(d/'test.bin').read_bytes()
                select=lambda buf:[u for p,u in old.nal(buf)if old.typ(u)==17]
                assert len(select(current))==len(select(solo))==1
                header=8*(len(select(solo)[0])-len(select(current)[0]))
                assert old.count(current)==q['current_bits']and old.count(solo)==q['test_bits']
                report.append(dict(case=k,method=f'F{e}',tag=q['tag'],source='Current',current_compatible=True,m1_rejected=True,cross_rejected=True,header_vs_current=header,frames=q['md5'],encoder=sha(prod(e)/'EncoderApp'),decoder=q['decoder'],identity='E10=0',raw_stream=sha(m['stream']),new_stream=sha(d/'test.bin'),weighted_tables='absent'))
    write(base/'control.csv',report)
    print('verified',len(report),'trials, headers',set(i['header_vs_current']for i in report))
def pack():
    parent=U.parent/'TQ5-source.zip'
    assert sha(parent)=='b827e6cb287567a62515f23d8fc8f88841c8210c3ecaa2191bc269a18252020e'
    dest=U.parent/'TQ5-solo-source.zip';changes=[]
    diff=''
    with ZipFile(parent)as o:
        with ZipFile(dest,'w',ZIP_DEFLATED)as f:
            for key in o.namelist():
                x=base/'F5'/key;b=x.read_bytes();a=o.read(key)
                c=(base/'F3'/key).read_bytes()
                assert c.replace(b'#define JVET_BJUT_TQ5 3',b'#define JVET_BJUT_TQ5 5')==b
                f.write(x,key)
                if a!=b:
                    diff+=''.join(difflib.unified_diff(a.decode().splitlines(keepends=True),b.decode().splitlines(keepends=True),fromfile='a/'+key,tofile='b/'+key))
                    changes.append(dict(file=key,before=hashlib.sha256(a).hexdigest(),F5=sha(x),F3=hashlib.sha256(c).hexdigest()))
        with ZipFile(dest)as z:
            assert z.namelist()==o.namelist()and z.testzip()is None
            for key in z.namelist():assert z.read(key)==(base/'F5'/key).read_bytes()
            num=len(z.namelist())
    write(base/'changes.csv',changes);synced(base/'TQ5-solo.patch',diff)
    save(base/'package.json',dict(parent=sha(parent),source=sha(dest),files=num,changed=len(changes),patch=sha(base/'TQ5-solo.patch')))
    print('code',num,len(changes),sha(dest))
if __name__=='__main__':pack();check()

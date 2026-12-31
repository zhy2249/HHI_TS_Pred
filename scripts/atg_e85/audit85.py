"""Direct reference decoding, model identification, and native encoding checks for CP1."""
from pathlib import Path
import sys,os,re,json,subprocess,csv,tempfile,hashlib
from time85 import clean,sha,save,run
from remux import count
from ledger import summary
names={0:'Current',1:'E4.1',3:'E8.2',5:'E8.3-F',7:'E85-B',8:'E85-H'}
def source(s):
    a=json.loads((s/'cases.json').read_text())
    assert len(a)==26 and sum(x['frames'] for x in a)==309
    assert len(set(x['case'] for x in a))==26
    for v in a:
        assert v['revision']=='CP1' and len(v['ref'])==v['frames']
        for m in names:
            assert sha(s/v['case']/f'v{m}.bin')==v[str(m)]
    return a

def audit(s,new,old,f2,cold,dest):
    table=source(s)
    signatures={p:sha(p) for p in (new,old,f2,cold)}
    rows=[]
    with tempfile.TemporaryDirectory()as tmp:
        raw=Path(tmp)/'decode.yuv'
        for v in table:
            key=v['case']; base=s/key
            checkpoint=dest.parent/'audit-resume'/(key+'.json')
            checkpoint.parent.mkdir(exist_ok=True,parents=True)
            if checkpoint.exists():
                saved=json.loads(checkpoint.read_text())
                assert len(saved)==10 and len({z['output_sha'] for z in saved})==1
                expected={(m,signatures[new])for m in names}|{(m,signatures[cold])for m in (7,8)}|{(5,signatures[old]),(5,signatures[f2])}
                assert {(z['mode'],z['exe']) for z in saved}==expected
                assert all(z['case']==key and z['input_sha']==v[str(z['mode'])] and z['md5_ok']==v['frames'] for z in saved)
                rows.extend(saved)
                continue
            code=''
            for m in names:
                for exe,tag in ([(new,'new'),(cold,'new')] if m>6 else [(new,'new'),(old,'J1'),(f2,'F2')] if m==5 else [(new,'new')]):
                    path=base/f'v{m}.bin'
                    if raw.exists():raw.unlink()
                    z=run(exe,path,m,v,tag,raw)
                    sig=sha(raw)
                    if not code:code=sig
                    assert code==sig and z['md5']==v['frames'],(key,m)
                    rows.append(dict(scope=v['scope'],case=key,frames=v['frames'],mode=m,model=names[m],
                           program='cold' if exe==cold else 'CP1' if exe==new else tag,
                           input_sha=v[str(m)],output_sha=sig,md5_ok=z['md5'],exe=signatures[exe]))
            temp=checkpoint.with_suffix('.tmp')
            with temp.open('w') as fp:
                json.dump(rows[-10:],fp);fp.flush();os.fsync(fp.fileno())
            temp.replace(checkpoint)
            print(key,'verified',flush=True)
    for p,h in signatures.items():assert sha(p)==h
    save(dest/'decode.csv',rows)

def gates(s,new,disabled,second,analyse,dest):
    table=source(s)
    item=next(x for x in table if x['scope']=='smoke')
    rows=[]
    def app(path,m,expect,extra=None):
        z=subprocess.run([str(path),'-b',str(s/item['case']/f'v{m}.bin')],env=(clean() if extra is None else dict(clean(),**extra)),capture_output=True)
        log=(z.stdout+z.stderr).decode(errors='replace')
        if expect:
            assert z.returncode==0 and f'ATG E8.5 SPS profile={max(m-6,0)}' in log and log.count('(OK)')==2,(path,m,z.returncode,log[-400:])
            assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',log)==item['ref']
        else:
            assert z.returncode and 'unknown ATG path model' in log,(z.returncode,log[-310:])
        rows.append(dict(component='decoder',binary=sha(path),condition=str(extra or '-'),mode=m,exit=z.returncode,hashes=log.count('(OK)')))
    for m in [7,8]:
        app(disabled/'DecoderApp',m,False)
        app(new/'DecoderApp',m,True,dict(HHI_ATG_E82='0',HHI_ATG_E84='0'))
        app(second/'DecoderApp',m,True)
        app(analyse,m,True)
    for m in [0,1,3,5]:app(disabled/'DecoderApp',m,True)
    for binpath,want in [(new,1),(disabled,0),(second,2)]:
        cases=[({},6+want if want else 5),({'HHI_ATG_E85':'0'},5),({'HHI_ATG_E81':'0'},0),({'HHI_ATG_E83':'1'},5),({'HHI_ATG_E81':'1'},1),({'HHI_ATG_E81':'3'},3)]
        for x in ('1','2'):cases.append(({'HHI_ATG_E85':x},6+int(x) if want else -1))
        cases += [({'HHI_ATG_E85':v},-1) for v in ('','-1','0x1','01','3','+1','7')]
        cases += [({'HHI_ATG_E85':'1','HHI_ATG_E81':'0'},-1),({'HHI_ATG_E85':'2','HHI_ATG_E83':'1'},-1)]
        exe=binpath/'EncoderApp';sig=sha(exe)
        for env,v in cases:
            z=subprocess.run([str(exe),'--help'],env=dict(clean(),**env),capture_output=True)
            text=(z.stdout+z.stderr).decode(errors='replace')
            assert f'ATG E8.5 encoder compiled={want} profile={max(0,v-6)} revision=CP1' in text
            if v<0:assert z.returncode==2 and 'Invalid, conflicting or unavailable' in text
            else:assert f'ATG E8.1 encoder compiled=3 mode={v}\n' in text and z.returncode in (0,1)
            rows.append(dict(component='encoder',binary=sig,condition=str(env),mode=v,exit=z.returncode,hashes=0))
    save(dest/'controls.csv',rows)
    print('control checks',len(rows))

def verify_native(r,ref3,ref1,dest):
    items=source(r/'streams')
    refsha={v['case']:v['output_sha'] for v in csv.DictReader((dest/'decode.csv').open()) if v['mode']=='0'}
    assert len(refsha)==26
    rows=[]
    for item in items:
        case=item['case'];scope=item['scope'];n=item['frames']
        if scope=='history':continue
        group=case.split('_');title=group[1];qp=int(group[-1][1:])
        expected=None
        for mode in names:
            if scope=='hold' and mode>3:continue
            if scope in ('main','hold') and mode<7:
                path=(ref3 if scope=='main' else ref1)/'native'
            elif mode>=7:
                path=r/('native' if scope=='main' else 'small')
            elif scope=='smoke':path=ref3/'Dfix'
            else:path=ref3/'cross' if mode==5 else ref1/'ra'
            folder=path/case/f'v{mode}'
            b=folder/'stream.bin'
            rec=folder/'rec.yuv'
            log=folder/'encode.log'
            runinfo=json.loads((folder/'run.json').read_text())
            job=runinfo['job']
            v=b.read_bytes()
            assert v==(r/'streams'/case/f'v{mode}.bin').read_bytes()
            assert sha(rec)==refsha[case]
            txt=log.read_text()
            md=re.findall(r'\[MD5:([0-9a-f,]+)\]',txt)
            assert md==item['ref'],(case,mode,len(md))
            assert 'SignPred:4' in txt and 'TS_FIXED_PREDICTOR=current' in txt
            clock=float(re.search(r'Total Time:\s+([\d.]+) sec',txt)[1])
            if scope in ('main','hold'):
                q,quality,clock=summary(log,n,v,60 if title=='FourPeople' else 30)
                if expected is None:expected=(q,quality)
                assert expected==(q,quality)
            sourcekey='native' if scope=='main' else 'small'
            if mode>=7:
                assert job['mode']==mode and job['profile']=='CP1' and job['frames']==n and job['qp']==qp and job['start']==int(group[2][1:])
                assert job['encoder']==sha(r/'CP1/EncoderApp') and job['decoder']==sha(r/'CP1/DecoderApp')
                assert job['cfg']==sha(Path('cfg')/f'encoder_{group[0]}_nx2High.cfg') and job['seq']==sha(Path('cfg/per-sequence')/(title+'.cfg'))
                assert runinfo['stream']==sha(b) and runinfo['rec']==sha(rec)==sha(folder/'verify.yuv')
                assert f'ATG E8.5 encoder compiled=1 profile={mode-6} revision=CP1' in txt
                exe=job['encoder']
                tag='E85/'+sourcekey
            else:
                exe=job['sha']
                tag=('E83/' if str(path).startswith(str(ref3)) else 'E81/')+path.name
            rows.append(dict(scope=scope,case=case,mode=mode,name=names[mode],pictures=n,rate_bits=count(v),file_bytes=len(v),
                  seconds=clock,sha256=sha(b),rec=sha(rec),exe=exe,source=f'{tag}/{case}/v{mode}',check='remux_bytes_rec_md5'))
    save(dest/'native.csv',rows)
    print('native',len(rows),'new',sum(x['mode']>=7 for x in rows))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('checks must be enabled')
    mode=sys.argv[1]
    funcs={'audit':audit,'gates':gates,'native':verify_native}
    funcs[mode](*map(Path,sys.argv[2:]))

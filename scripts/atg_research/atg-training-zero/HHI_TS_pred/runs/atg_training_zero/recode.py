from bank import *
import shlex,tempfile
sys.path.insert(0,str(W/'scripts'))
import ts_results_ledger as ledger
def compile_src(repo,src,lib,out,extras=()):
 flags=(repo/f'build/source/Lib/{lib}/CMakeFiles/{lib}.dir/flags.make').read_text()
 opts=[a for l in flags.splitlines()if re.match('CXX_(DEFINES|INCLUDES|FLAGS) = ',l)for a in shlex.split(l.split(' = ')[1])]
 subprocess.run(['g++',*extras,'-I'+str(src.parent),'-I'+str(repo/'source/Lib'/lib),*opts,'-c',src,'-o',out],check=True)
def link(repo,app,objects,dest):
 w=repo/('build/source/App/'+app)
 cmd=shlex.split((w/('CMakeFiles/'+app+'.dir/link.txt')).read_text())
 cmd[cmd.index('-o')+1]=str(dest);cmd[cmd.index('-o'):cmd.index('-o')]=[str(x)for x in objects]
 subprocess.run(cmd,check=True,cwd=w)
def probe(i):
 d=R/f'compile{i}';out=R/'probes'/str(i);out.mkdir(exist_ok=True,parents=True)
 for fn in ('inline_capture.h','hooks.h','writer.inc'):synced(out/fn,(X/fn).read_bytes())
 synced(out/'BinDecoder.cpp',(X/'probe'/f'prod{i}/BinDecoder.cpp').read_bytes())
 compile_src(d,out/'BinDecoder.cpp','DecoderLib',out/'mirror.o')
 compile_src(d,d/'source/Lib/DecoderLib/CABACReader.cpp','DecoderLib',out/'activate.o',['-DCM_COLLECT=1'])
 link(d,'DecoderApp',[out/'mirror.o',out/'activate.o'],out/'reference')
 print('baseline mirror built',i,flush=True)
def buildCandidate(key):
 parts=key.split('-');i=int(parts[-1]);base=R/f'compile{i}';d=R/'program'/key;d.mkdir(exist_ok=True,parents=True)
 descr=load(R/'freeze.json')[key]
 f=R/descr['path'];assert sha(f)==descr['sha256']
 assert sha(H/'source/Lib/CommonLib/E10Models.inl')==sha(base/'source/Lib/CommonLib/E10Models.inl')
 for name in ['E10Models.inl','Contexts.cpp']:synced(d/name,(base/'source/Lib/CommonLib'/name).read_bytes())
 synced(d/'E10ModelWeights.inl',f.read_bytes())
 compile_src(base,d/'Contexts.cpp','CommonLib',d/'model.o')
 out=R/'probes'/str(i)
 link(base,'DecoderApp',[d/'model.o'],d/'DecoderApp')
 link(base,'EncoderApp',[d/'model.o'],d/'EncoderApp')
 link(base,'DecoderApp',[out/'mirror.o',out/'activate.o',d/'model.o'],d/'Mirror')
 save(d/'build.json',{p:sha(d/p)for p in ('EncoderApp','DecoderApp','Mirror','E10ModelWeights.inl')})
 print('built',key,flush=True)
def signal(data,version,stamp):
 if stamp==0:return old.signal(data,version)
 out=bytearray();n=0
 for pre,u in old.nal(data):
    if old.typ(u)==17:
        n+=1;head=u[:1+(u[0]&1)]
        raw=u[len(head):].replace(b'\x00\x00\x03',b'\x00\x00')
        x=int.from_bytes(raw,'big')
        k=(x&-x).bit_length()-1
        assert 0<=k<8 and not ((x>>(k+1))&1)
        t=(((x>>(k+2))<<25)|(1<<24)|(1<<16)|version)
        u=head+old.escape((((t<<65)|(stamp<<1)|1)<<k).to_bytes(len(raw)+11,'big'))
    out+=pre+u
 assert n
 return bytes(out)
def decoded(exe,source,wd,md,tag,outname=None):
 args=[exe,'-b',source,'--OutputBitDepth=10','--SEIDecodedPictureHash=1']
 if outname:args+=['-o',outname]
 r=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=wd,env=old.env())
 s=r.stdout.decode(errors='replace')
 assert r.returncode==0 and re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)==md,(tag,source,s[-500:])
 synced(wd/(tag+'.log'),s)
 return s
cases=[k for k,z in stored.items()if z['part']=='test']
def recode(t):
 key,k=t;group=int(key.split('-')[-1]);z=stored[k];cur,md=old.checks(z)
 dst=R/'streams'/key/k;dst.mkdir(exist_ok=True,parents=True);(dst/'alt').mkdir(exist_ok=True)
 seed=key.startswith('seed')
 if seed:
    exe=R/'probes'/str(group)/'reference';deco=R/f'compile{group}/bin/release/DecoderApp'
    stamp=0;version=old.ids[f'prod{group}'][0]
 else:
    info=load('freeze.json')[key];version=int(info['identity'],16);stamp=int(info['tag'],16)
    d=R/'program'/key;exe=d/'Mirror';deco=d/'DecoderApp'
 proof=dst/'pass.json'
 if proof.exists():
    prev=load(proof);assert prev['sha']==sha(dst/'v.bin')and prev['decoder']==sha(deco)
    return
 decoded(exe,z['file'],dst,md,'source')
 same,d=old.rewrite(cur,dst,dst,z['n']);assert same==cur and not any(d)
 body,d=old.rewrite(cur,dst,dst/'alt',z['n'])
 out=signal(body,version,stamp)
 synced(dst/'v.bin',out)
 ref=load(X/'verify'/f'prod{group}'/k/'complete.json');p=ref['prices']
 if seed:
    assert ref['stream']==sha(dst/'v.bin') and ref['bits']==old.count(out),(key,k,ref['bits'],old.count(out))
 with tempfile.TemporaryDirectory(dir=dst)as temp:
    yuv=P(temp)/'test.yuv'
    txt=decoded(deco,dst/'v.bin',dst,md,'decode',yuv)
    assert 'identity=0x%04X'%version in txt and (not stamp or 'weights=%016X'%stamp in txt)
    assert sha(yuv)==ref['rec']and yuv.stat().st_size==p['w']*p['h']*3*z['n']
 payload=sum((dst/'alt'/f'{j}.rbsp').stat().st_size for j in range(z['n']))
 hdr=old.count(out)-old.count(body)
 record=dict(method=key,case=k,group=group,cfg=z['cfg'],sequence=z['title'],qp=z['q'],frames=z['n'],start=z['start'],ip=z['ip'],bits=old.count(out),current=old.count(cur),bytes=len(out),header=hdr,raw_payload=payload,sha=sha(dst/'v.bin'),decoder=sha(deco),recon=ref['rec'],verified=len(md),rate=old.count(out)*p['fps']/(1000*z['n']),anchor=old.count(cur)*p['fps']/(1000*z['n']),y=p['y'],u=p['u'],v=p['v'])
 save(proof,record)
 print(key,k,'ok',record['bits'],flush=True)
if __name__=='__main__':
 def pool(n,fn,x):
    with cf.ThreadPoolExecutor(n)as p:list(p.map(fn,x))
 if sys.argv[1]=='prepare':pool(3,probe,[1,2,3])
 if sys.argv[1]=='build':pool(3,buildCandidate,sys.argv[2:])
 if sys.argv[1]=='test':pool(3,recode,[(name,k)for name in sys.argv[2:]for k in cases])

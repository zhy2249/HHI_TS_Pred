from feedback4 import *
import loop
import allcurves
from stream import marker
loop.case=info
base=Path0=P(__file__).resolve().parent
allcurves.V=base
def prod(e):return base/f'F{e}/bin/release'
def start(e):
 r=Z/'probes/3'; d=base/f'reverse{e}';d.mkdir(exist_ok=True)
 for n in ('writer.inc','inline_capture.h','hooks.h'):synced(d/n,(r/n).read_bytes())
 code=(r/'BinDecoder.cpp').read_text()
 key='  const unsigned row=raw;\n  uint32_t lpsRange=probModel.getLPS(m_range);'
 assert code.count(key)==2
 code=code.replace(key,'''  const unsigned row=requested;
  uint32_t lpsRange=path.mode ? 1+((m_range*std::min(row,511u-row))>>9):probModel.getLPS(m_range);''',1).replace('mixlab::observe(raw,requested,bin','mixlab::observe(requested,raw,bin')
 orig=root(3,e)
 synced(d/'BinDecoder.cpp',code)
 codec.compile_src(orig,d/'BinDecoder.cpp','DecoderLib',d/'r.o')
 codec.link(orig,'DecoderApp',[d/'r.o'],d/'Recode')
def change(bs,e):
 out=bytearray();n=0
 for p,u in old.nal(bs):
    if old.typ(u)==17:
        head=u[:1+(u[0]&1)];raw=u[len(head):].replace(b'\x00\x00\x03',b'\x00\x00')
        x=int.from_bytes(raw,'big');s=(x&-x).bit_length()
        assert ((x>>s)&65535)==marker(3,e)
        u=head+old.escape((x^((marker(3,e)^(0xD600+e))<<s)).to_bytes(len(raw),'big'));n+=1
    out+=p+u
 assert n==1;return bytes(out)
def parent(k,e):return V/('loop'if e==3 else'no_mark')/k
def hashes(k,e):
 a=parent(k,e);f=a/('enc.log'if e==3 else'encode.log')
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',f.read_text());assert len(md)==3
 return md
def recode(job):
 k,e=job;orig=parent(k,e);src=orig/'loop.bin';wd=base/f'out/{e}/{k}';wd.mkdir(exist_ok=True,parents=True)
 (wd/'alt').mkdir(exist_ok=True)
 bs=src.read_bytes();a=load(orig/('record.json'if e==3 else 'ok.json'))
 assert a['stream']==sha(src)and sha(orig/'dec.yuv')==sha(orig/'enc.yuv')
 mirror=base/f'reverse{e}/Recode'
 codec.decoded(mirror,src,wd,hashes(k,e),'check',wd/'rewrite.yuv')
 assert sha(wd/'rewrite.yuv')==sha(orig/'enc.yuv')
 same,d=old.rewrite(bs,wd,wd,3)
 assert same==bs and not any(d)
 trial,d=old.rewrite(bs,wd,wd/'alt',3)
 output=change(trial,e);synced(wd/'test.bin',output)
 assert sum(d)==old.count(bs)-old.count(trial)
 current=info(k)['stream'].read_bytes()
 assert next(u for p,u in old.nal(current)if old.typ(u)&8)==next(u for p,u in old.nal(output)if old.typ(u)&8)
 rec=dict(case=k,profile=e,input=sha(src),mirror=sha(mirror),stream=sha(wd/'test.bin'),current_bits=old.count(current),test_bits=old.count(output),change_header=old.count(output)-old.count(trial),source_bits=old.count(bs),first_equal=True)
 save(wd/'prepared.json',rec)
 print('rewritten',k,e,rec['test_bits'],flush=True)
 return rec
def check(job):
 k,e=job;orig=parent(k,e);wd=base/f'out/{e}/{k}';row=load(wd/'prepared.json')
 dest=wd/'test.bin';dapp=prod(e)/'DecoderApp'
 text=codec.decoded(dapp,dest,wd,hashes(k,e),'ordinary',wd/'checked.yuv')
 expected=f'Current + TQ5 F{e} E10=0 identity=0xD60{e}';assert expected in text
 assert sha(dest)==row['stream']and sha(wd/'checked.yuv')==sha(orig/'enc.yuv')
 assert sha(wd/'checked.yuv')!=sha(wdir(k,0)/'rec.yuv')
 row.update(md5=3,output=sha(wd/'checked.yuv'),decoder=sha(dapp),tag=f'D60{e}')
 save(wd/'pass.json',row);print('passed',k,e,flush=True);return row
def sums():
 results=[]
 for k in cases():
    m=info(k)
    for e in [0,3,5]:
        wd=base/f'out/{e}/{k}'
        if not e:
            stream=m['stream'];img=wdir(k,0)/'rec.yuv';signal='Current'
            assert sha(stream)==records[k]['sha256']
            target=base/'current'/k;target.mkdir(parents=True,exist_ok=True)
            codec.decoded(ref,stream,target,m['hashes'],'reference',target/'rec.yuv')
            assert sha(img)==sha(target/'rec.yuv')
        else:
            stream=wd/'test.bin';img=wd/'checked.yuv';signal=f'F{e}'
            assert sha(img)==load(wd/'pass.json')['output']
        bits=old.count(stream.read_bytes())
        score=metrics(k,img).mean(0)
        results.append(dict(key=k,method=signal,sequence=m['title'],start=m['offset'],frames=3,qp=m['qp'],bits=bits,rate_kbps=bits*m['fps']/3000,Y=score[0],U=score[1],V=score[2],stream=sha(stream),recon=sha(img)))
 write(base/'signals.csv',results)
 allcurves.direct(results,[('Current','F3'),('Current','F5'),('F5','F3')],'solo')
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:
    if 'setup'in sys.argv:list(pool.map(start,[3,5]))
    jobs=[(k,e)for k in cases()for e in (3,5)]
    if 'replay'in sys.argv:write(base/'prepared.csv',list(pool.map(recode,jobs)))
    if 'verify'in sys.argv:write(base/'checked.csv',list(pool.map(check,jobs)))
 if 'score'in sys.argv:sums()

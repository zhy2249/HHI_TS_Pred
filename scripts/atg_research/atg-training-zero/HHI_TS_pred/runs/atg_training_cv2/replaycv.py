from deploycv import *
def inputs(f,g):
 if f=='M1':
    return Z1/f'probes/{g}/reference',Z1/f'compile{g}/bin/release/DecoderApp',old.ids[f'prod{g}'][0],0
 b=model(g,f)/'bin';mm=load(b/'built.json')
 assert mm['mirror']==digest(b/'Mirror')and mm['decoder']==digest(b/'DecoderApp')and mm['tag']==load(F/'frozen.json')['stamps'][f+str(g)]
 return b/'Mirror',b/'DecoderApp',int(mm['identity'],16),int(mm['tag'],16)
def do(job):
 kind,g,k=job;z=data[k];owner=z['fold'];f='M1' if kind=='M1'else (opposite[owner]if kind=='held'else owner)
 writer,decoder,identity,tag=inputs(f,g)
 a=load(F/f'anchors/{k}/done.json')
 assert a['source']==z['digest']and a['md5']==z['n']
 dest=F/f'streams/{kind}/{g}/{k}';target=dest/'ok.json';sfile=dest/'stream.bin'
 if target.is_file():
    row=load(target)
    assert row['fit']==f and row['stream']==sha(sfile)and row['decoder']==digest(decoder)and row['writer']==digest(writer)
    return row
 dest.mkdir(exist_ok=True,parents=True)
 src,md=old.checks(z)
 with tempfile.TemporaryDirectory(dir=dest)as scratch:
    d=P(scratch);(d/'alt').mkdir()
    codec.decoded(writer,z['file'],d,md,'trace')
    same,dr=old.rewrite(src,d,d,z['n']);assert same==src and not any(dr)
    body,steps=old.rewrite(src,d,d/'alt',z['n'])
    out=codec.signal(body,identity,tag)
    synced(sfile,out)
    assert a['bits']==old.count(src)and sum(steps)==a['bits']-old.count(body)
    yuv=d/'test.yuv'
    txt=codec.decoded(decoder,sfile,dest,md,'decoder',yuv)
    assert f'group={g} identity=0x{identity:04X}' in txt and (not tag or f'weights={tag:016X}'in txt)
    assert yuv.stat().st_size==z['n']*a['w']*a['h']*3 and sha(yuv)==a['rec'],(k,g,kind)
    cabac=sum((d/'alt'/f'{i}.rbsp').stat().st_size for i in range(z['n']))
    if f=='M1' and (X/f'verify/prod{g}/{k}/complete.json').is_file():
        prior=load(X/f'verify/prod{g}/{k}/complete.json')
        assert prior['stream']==sha(sfile) and prior['bits']==old.count(out)and prior['rec']==a['rec']
    hr=old.count(out)-old.count(body)
    assert hr>=(24+64*bool(tag))*a['sps']
    row=dict(method=kind,group=g,member=owner,fit=f,case=k,identity=f'{identity:04X}',tag=f'{tag:016X}'if tag else'original',stream=sha(sfile),writer=digest(writer),decoder=digest(decoder),recon=a['rec'],verified=len(md),bytes=len(out),bits=old.count(out),header_bits=hr,cabac=cabac,anchor_bits=a['bits'],sps=a['sps'],id_cost=hr-24*a['sps'],anchor_sha=a['stream'])
    save(target,row)
 print(time.strftime('%H:%M:%S'),kind,g,k,'ok',row['bits'],flush=True)
 return row
def main():
 assert audit()and len(csvread(F/'builds.csv'))==6
 assert len(csvread(F/'anchors.csv'))==48
 jobs=[(kind,g,k)for kind in ('held','M1','inside') for k in data for g in (1,2,3)]
 with cf.ThreadPoolExecutor(6)as pool:
    fut=[pool.submit(do,j)for j in jobs]
    try:
        for t in cf.as_completed(fut): t.result()
    except BaseException:
        for t in fut:t.cancel()
        raise
 rows=[t.result()for t in fut]
 assert len(rows)==432 and sum(r['verified']for r in rows)==14004
 write(F/'checks.csv',rows)
if __name__=='__main__':main()

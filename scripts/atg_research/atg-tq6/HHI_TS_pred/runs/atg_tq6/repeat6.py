from combined6 import *
def repeat(k):
 wd=F/'repeat'/k;wd.mkdir(exist_ok=True,parents=True)
 first=dest(1,k);cmd=load(first/'job.json')['cmd']
 cmd[0]=str(deploy/'bin/release/EncoderApp')
 cmd[2]=str(deploy/'cfg/encoder_lowdelay_nx2High.cfg')
 cmd[4]=str(deploy/'cfg/per-sequence'/P(cmd[4]).name)
 if not (wd/'plan.json').exists():
    with (wd/'encode.log').open('wb')as fp:subprocess.run(cmd,cwd=wd,env=old.env(),stdout=fp,stderr=fp,check=True)
    save(wd/'plan.json',dict(cmd=cmd,encoder=sha(cmd[0])))
 assert stamp(1)in (wd/'encode.log').read_text()
 assert sha(wd/'loop.bin')==sha(first/'loop.bin')and sha(wd/'enc.yuv')==sha(first/'enc.yuv')
 save(wd/'ok.json',dict(key=k,published=True,encoder=sha(cmd[0]),stream=sha(wd/'loop.bin'),recon=sha(wd/'enc.yuv'),frames=3,byte_equal=True))
 print('compacted build matches frame/block decisions',k,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as p:
    futures=[p.submit(func,dev[1])for func in [repeat,native]]
    for q in futures:q.result()

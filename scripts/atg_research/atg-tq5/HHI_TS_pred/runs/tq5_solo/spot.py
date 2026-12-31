from solo import *
def encode(pair):
 k,e=pair;m=info(k);wd=base/f'native/{e}/{k}';wd.mkdir(exist_ok=True,parents=True)
 prev=parent(k,e)
 cmd=load(V/f'loop/{k}/plan.json')['cmd']
 app=prod(e);enc=app/'EncoderApp';dec=app/'DecoderApp'
 assert enc.is_file()
 cmd[0]=str(enc);cmd[2]=str(base/f'F{e}/cfg/encoder_lowdelay_nx2High.cfg');cmd[4]=str(base/f'F{e}/cfg/per-sequence/{m["title"]}.cfg')
 assert sha(cmd[2])==sha(U/'cfg/encoder_lowdelay_nx2High.cfg')and sha(cmd[4])==sha(U/'cfg/per-sequence'/P(cmd[4]).name)
 assert cmd[cmd.index('-q')+1]=='37' and cmd[cmd.index('-f')+1]=='3'
 save(wd/'plan.json',dict(cmd=cmd,encoder=sha(enc),decoder=sha(dec)))
 if not (wd/'encoded').exists():
    print('native start',k,e,flush=True)
    with (wd/'native.log').open('wb')as fp:subprocess.run(cmd,cwd=wd,env=old.env(),stdout=fp,stderr=fp,check=True)
    synced(wd/'encoded',sha(enc))
 txt=(wd/'native.log').read_text()
 assert f'Current + TQ5 F{e} E10=0 identity=0xD60{e}'in txt
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',txt);assert len(md)==3
 codec.decoded(dec,wd/'loop.bin',wd,md,'decode',wd/'out.yuv')
 result=dict(key=k,method=f'F{e}',tag=f'D60{e}',encoder=sha(enc),decoder=sha(dec),hashes=len(md),bits=old.count((wd/'loop.bin').read_bytes()),stream=sha(wd/'loop.bin'),recon=sha(wd/'out.yuv'),replay_equal=sha(wd/'loop.bin')==sha(base/f'out/{e}/{k}/test.bin'),prior_pixels_equal=sha(wd/'out.yuv')==sha(prev/'enc.yuv'))
 assert sha(wd/'out.yuv')==sha(wd/'enc.yuv')
 save(wd/'native.json',result)
 print('native',k,e,result['replay_equal'],result['prior_pixels_equal'],flush=True)
 return result
if __name__=='__main__':
 keys=[k for k in cases() if k.endswith('q37')]
 with cf.ThreadPoolExecutor(4)as pool:rows=list(pool.map(encode,[(k,e)for k in keys for e in (3,5)]))
 write(base/'native.csv',rows);assert all(a['replay_equal']and a['prior_pixels_equal']for a in rows)

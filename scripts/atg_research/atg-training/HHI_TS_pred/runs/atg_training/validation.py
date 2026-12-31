from trees import *
import re
def program(group,tuned=False):return R/('tuned' if tuned else 'seed')/str(group)
def snapshot(i,tuned=False):
    dst=program(i,tuned)
    src=(R/'G3'if tuned and i==3 else tree(i))/'bin/release'
    for name in ['EncoderApp','DecoderApp']+(['CabacModelCollect']if i else []):
        dst.mkdir(parents=True,exist_ok=True)
        if (dst/name).is_file():assert sha(dst/name)==sha(src/name)
        else:shutil.copy2(src/name,dst/name)
        with (dst/name).open('rb')as f:os.fsync(f.fileno())
def recheck(i,tuned,cfg):
    prog=program(i,tuned);role='trained'if tuned else 'init'
    runDir=R/'verify'/role/f'g{i}'/cfg;runDir.mkdir(exist_ok=True,parents=True)
    old=X/'pilot'/cfg/f'prod{i}'
    cur=X/'pilot'/cfg/'old0'
    n=41 if cfg=='RA'else 9
    meta=runDir/'pass.json'
    if meta.exists():assert json.loads(meta.read_text())['encoder']==sha(prog/'EncoderApp');return
    args=json.loads((cur/'command.json').read_text())
    args[0]=str(prog/'EncoderApp')
    run(runDir,args,runDir/'enc.log')
    binfile=runDir/'v.bin'
    st=(runDir/'enc.log').read_text(errors='replace')
    assert st.count('[MD5:')==n and 'Total Time:'in st
    assert ('E10 tuned identity'in st)==tuned
    run(runDir,[prog/'DecoderApp','-b',binfile,'--SEIDecodedPictureHash=1','--OutputBitDepth=10','-o','out.yuv'],runDir/'dec.log')
    txt=(runDir/'dec.log').read_text(errors='replace')
    marker=('%04X'%(0xC710+i))if tuned else ['','A301','5D01','B501'][i]
    assert txt.count('(OK)')==n and (not marker or 'identity=0x'+marker in txt)
    digest=sha(runDir/'enc.yuv')
    assert digest==sha(runDir/'out.yuv')==sha(cur/'rec.yuv')
    same=sha(binfile)==sha(old/'v.bin')
    assert same!=tuned
    seek=0
    if cfg=='RA':
        blob=binfile.read_bytes()
        units=[m.start()for m in re.finditer(b'\x00\x00\x00?\x01',blob)if (blob[m.end()]>>7)*16+(blob[m.end()]&8)+((blob[m.end()]>>1)&3)+(((blob[m.end()+1]&2)<<1)if blob[m.end()]&1 else 0)==17]
        assert len(units)==2
        synced(runDir/'cra.bin',blob[units[1]:])
        run(runDir,[prog/'DecoderApp','-b','cra.bin','--OutputBitDepth=10','-o','tail.yuv'],runDir/'cra.log')
        seek=(runDir/'cra.log').read_text(errors='ignore').count('(OK)')
        assert seek==9 and (runDir/'tail.yuv').read_bytes()==(runDir/'out.yuv').read_bytes()[32*128*128*3:]
    row=dict(group=i,mode=role,configuration=cfg,marker=marker,frames=n,seek=seek,bytes=binfile.stat().st_size,seed_equal=same,rec=digest,stream=sha(binfile),encoder=sha(prog/'EncoderApp'),decoder=sha(prog/'DecoderApp'))
    save(meta,row)
    print(time.ctime(),role,i,cfg,n,seek,row['bytes'],flush=True)
def start(tuned=False):
    items=[(i,tuned,cfg) for cfg in ['RA','LB']for i in range(1 if tuned else 0,4)]
    with cf.ThreadPoolExecutor(4)as pool:list(pool.map(lambda x:recheck(*x),items))
if __name__=='__main__':
 for i in range(4):snapshot(i)
 start()

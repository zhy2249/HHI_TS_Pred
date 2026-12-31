from native import *
def full():
    src=R/'versions/U3/HHI';dest=R/'restore/HHI';base=R/'restore'
    m=json.loads((src.parent/'identity.json').read_text())
    assert sha(src/'E10-SHA256SUMS')==m['pack']
    subprocess.run(['sha256sum','--status','-c','E10-SHA256SUMS'],cwd=src,check=True)
    if not dest.exists():shutil.copytree(src,dest)
    rel='source/Lib/CommonLib/TypeDef.h'
    ctrl=dest/rel
    old=(src/rel).read_text();new=old.replace('#define JVET_BJUT_ATG_E10 1\n','#define JVET_BJUT_ATG_E10 0\n')
    assert old!=new and ctrl.read_text()in(old,new)
    if ctrl.read_text()!=new:write(ctrl,new)
    subprocess.run(['nice','-n','15','taskset','-c','1,3,9,10,11','make','-j'],check=True,cwd=dest,env=dict(clean(),HHI_JOBS='3'))
    exe=dest/'bin/release'
    programs=['EncoderApp','DecoderApp','DecoderAnalyserApp']
    for app in programs:assert (exe/app).stat().st_size>1000000
    states=[]
    for k in ['lowdelay_RaceHorsesC_s224_f3_q37','LB_Johnny_s64_f32_q27']:
        sc,k,n,p=at(k)
        out=decode('off',exe/'DecoderApp',-1,p/'input.bin',base/k,k,n,p,baseline()[k])
        states.append(out)
    for j,(prog,settings)in enumerate([(exe/'EncoderApp',{'HHI_ATG_E10':'1'}),(checkapp('U3','EncoderApp'),{'HHI_ATG_E10':'5'}),(checkapp('U3','EncoderApp'),{'HHI_ATG_E9':'36'})]):
        t=subprocess.run([prog,'--help'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(clean(),**settings))
        assert t.returncode and b'Unsupported or conflicting' in t.stdout,t.stdout[:256]
    log=base/'reject.log'
    with log.open('wb')as raw: v=subprocess.run([exe/'DecoderApp','-b',R/'U3/streams/deep/lowdelay_RaceHorsesC_s224_f3_q37/stream.bin'],stdout=raw,stderr=raw,cwd=base,env=clean())
    assert v.returncode and 'requires E10 support'in log.read_text(errors='ignore')
    write(base/'proof.json',json.dumps(dict(archive=m['pack'],header=sha(ctrl),apps={x:sha(exe/x)for x in programs},fallback=states,invalid_profiles=3,reject_unsupported=True),indent=2));sync()
    print('full off verified',flush=True)
if __name__=='__main__':full()

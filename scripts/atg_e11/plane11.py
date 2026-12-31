"""Recover local transform-domain observations on frozen Current. This is offline measurement only."""
from driver11 import *
import shlex
root=R/'complete'
def build():
    root.mkdir(exist_ok=True)
    if(root/'seal.json').is_file():return
    bd=W/'build/vscode-r';db=json.loads((bd/'compile_commands.json').read_text())
    d,=[x for x in db if x['file'].endswith('/DecCu.cpp')and'/DecoderLib.dir/'in x['command']]
    old=P(d['file']);prog=root/'DecoderApp';dst=root/'DecCu.cpp';src=old.read_text()
    a='    m_pcTrQuant->invTransformNxN(tu, compID, piResi, cQP, hasSignPred);'
    b='    m_pcTrQuant->invTransformNxN(currTU, compID, resiBuf, cQP, hasSignPred);'
    assert src.count(a)==src.count(b)==1
    src=src.replace(a,a+'''
    if(isLuma(compID))E11Measure::observe(*m_pcTrQuant,tu,piPred,piResi,cQP,m_pcReshape->m_fwdLUT,slice.m_lmcsEnabledFlag&&(m_pcReshape->m_ctuFlag||slice.isIntra()),false,1);''')
    src=src.replace(b,b+'''
    if(isLuma(compID))E11Measure::observe(*m_pcTrQuant,currTU,cs.getPredBuf(currTU.blocks[compID]),resiBuf,cQP,m_pcReshape->m_fwdLUT,cs.slice->m_lmcsEnabledFlag&&(m_pcReshape->m_ctuFlag||cs.slice->isIntra()),lumaReshape,0);''')
# Link only the frozen Q1 object layout, no changes to the reference paths.
    write(dst,'#include "E11Plane.h"\n'+src)
    cmd=shlex.split(d['command']);obj=dst.with_suffix('.o')
    cmd=cmd[:cmd.index('-o')]+['-I'+str(old.parent),'-I'+str(T),'-c',str(dst),'-o',str(obj)]
    subprocess.run(cmd,check=True,cwd=bd)
    cwd=bd/'source/App/DecoderApp';cmd=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(prog);cmd.insert(cmd.index('-o'),str(obj));subprocess.run(cmd,cwd=cwd,check=True)
    write(root/'seal.json',json.dumps(dict(binary=sha(prog),source=sha(dst),head=sha(T/'E11Plane.h'))));sync()
def observe(arg):
    sc,k,n,p=arg;z=next(x for x in rows(R/'cases.csv')if x['case']==k)
    dst=root/k;dst.mkdir(exist_ok=True);a=dst/'record.json'
    b=root/'DecoderApp';v=dst/'moments.bin'
    x=read_valid(a)
    if x and x['sha']==sha(v)and x['decoder']==sha(b):return x
    assert sha(b)==json.loads((root/'seal.json').read_text())['binary']
    src,seq,cfg,fps,data=device(z['title'],int(z['start']),n)
    dim=lambda key:re.search(key+r'\s*:\s*(\d+)',seq.read_text())[1]
    env=dict(clean(),E11_RAW=str(src),E11_W=dim('SourceWidth'),E11_H=dim('SourceHeight'),E11_START=z['start'])
    ss,_,_=exec_checked([b,'-b',p/'input.bin'],dst,env=env)
    md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',ss)
    assert len(md)==n and md==json.loads((p/'ready.json').read_text())['md5']
    assert v.stat().st_size>0 and v.stat().st_size%16==0
    x=dict(scope=sc,case=k,decoder=sha(b),raw=data,input=sha(p/'input.bin'),md5=n,sha=sha(v))
    write(a,json.dumps(x));sync();print('verified',sc,k,v.stat().st_size,flush=True);return x
if __name__=='__main__':
    build()
    jobs=list(sources(FITTING+DEV+PRIMARY+CHECK))
    observe(jobs[0])
    with futures.ThreadPoolExecutor(2)as pool:a=list(pool.map(observe,jobs))
    dump(R/'planes.csv',a);sync()



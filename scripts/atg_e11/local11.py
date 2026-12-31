"""Recover local transform-domain observations on frozen Current. This is offline measurement only."""
from driver11 import *
import shlex
root=R/'local'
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
    write(dst,'#include "E11Local.h"\n'+src)
    cmd=shlex.split(d['command']);obj=dst.with_suffix('.o')
    cmd=cmd[:cmd.index('-o')]+['-I'+str(old.parent),'-I'+str(T),'-c',str(dst),'-o',str(obj)]
    subprocess.run(cmd,check=True,cwd=bd)
    u,=[y for y in db if y['file'].endswith('/TrQuant.cpp')and '/CommonLib.dir/' in y['command']]
    impl=P(u['file'])
    assert sha(impl)==sha(R/'versions/R1/HHI/source/Lib/CommonLib/TrQuant.cpp')
    cp=root/'TrQuant.cpp';obj2=cp.with_suffix('.o')
    target='  if (tu.cs->sps->m_e11Mode != 0 && isLuma(compID))'
    txt=impl.read_text();assert txt.count(target)==1
    write(cp,'#include "E11Local.h"\n'+txt.replace(target,'''  if(E11Measure::option){
    e11::refine(tu,compID,tempCoeff,cQP,E11Measure::option&7u);
  }
'''+target))
    c=shlex.split(u['command']);subprocess.run(c[:c.index('-o')]+['-I'+str(impl.parent),'-I'+str(T),'-c',str(cp),'-o',str(obj2)],cwd=bd,check=True)
    cwd=bd/'source/App/DecoderApp';cmd=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(prog);cmd[cmd.index('-o'):cmd.index('-o')]=[str(obj),str(obj2)];subprocess.run(cmd,cwd=cwd,check=True)
    write(root/'seal.json',json.dumps(dict(binary=sha(prog),source=sha(dst),head=sha(T/'E11Local.h'))));sync()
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
    dump(root/'cases.csv',a)
    import numpy as np
    result=[]
    expected={x['case']:x for x in rows(R/'centreB/audit.csv')}
    for v in a:
        k=v['case'];z=np.fromfile(root/k/'moments.bin','<i8').reshape(-1,14)
        assert z[:,4].sum()==int(expected[k]['sse'])and np.array_equal(z[:,6],z[:,4])and np.array_equal(z[:,12],z[:,13])
        for p in [None,0,1]:
            x=z if p==None else z[(z[:,0]==0)if not p else(z[:,0]>0)]
            if not len(x):continue
            s=x[:,4].sum()
            for i,m in enumerate(['original','zero','active','both','zeroCorr','activeCorr','project']):
                t=x[:,6+i].sum()
                result.append(dict(case=k,scope=v['scope'],position=['first','later'][p]if p!=None else 'all',method=m,tu=len(x),samples=int(x[:,5].sum()),sse=int(s),altered=int(t),change_pct=(t/s-1)*100,better=int(np.sum(x[:,6+i]<x[:,4])),worse=int(np.sum(x[:,6+i]>x[:,4]))))
    dump(root/'scores.csv',result);sync()
    for name in ['zero','active','both','zeroCorr','activeCorr','project']:
       print(name,[round(stat.mean(x['change_pct']for x in result if x['scope']in a and x['position']=='all'and x['method']==name),5) for a in [FITTING,DEV,PRIMARY,CHECK]])


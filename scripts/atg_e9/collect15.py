"""Observe only normal transform sign words outside the prediction region. Original streams are immutable."""
from combine import *
import shlex,struct
from tags6 import screen
from common_report import app_info
import numpy as np
area=r/'sign15';unit=area/'probe';exe15=unit/'EpSigns'
tags=['fit','transfer']+screen
def build():
    info=app_info('S14')
    assert info['source']=='bd8c84bfb171d7db66a972159082b936994c9cfeb5935928d55c1793a4965856'
    for line in (r/'versions/S14/HHI/E9-SHA256SUMS').read_text().splitlines():
        h,path=line.split('  ',1);assert sha(w/path)==h
    unit.mkdir(parents=True,exist_ok=True)
    header=r'''
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
namespace Word15 {
inline unsigned frame=0,tu=0,plane=0,qp=0,intra=0,inter=0,depth=0;
inline void record(const uint32_t *v){
    static auto *stream=std::fopen(std::getenv("EP15_FILE"),"wb");
    if(!stream||std::fwrite(v,sizeof(uint32_t),44,stream)!=44)std::abort();
}
}
'''
    (unit/'word15.h').write_text(header)
    bd=w/'build/vscode-r'
    db=json.loads((bd/'compile_commands.json').read_text());objs=[]
    for name in ('CABACReader.cpp','BinDecoder.cpp'):
        obj,=[v for v in db if v['file'].endswith('/'+name)and '/DecoderLib.dir/'in v['command']]
        source=Path(obj['file']);data='#include "word15.h"\n'+source.read_text()
        def after(key,ad):
            nonlocal data
            assert data.count(key)==1,key
            data=data.replace(key,key+'\n'+ad)
        if name=='BinDecoder.cpp':
            after('void BinDecoderBase::start()\n{','  ++Word15::frame; Word15::tu=0;')
        else:
            after('  cctx.setScanPosLast(tu.lastPos[compID]);',r'''  ++Word15::tu;
  Word15::plane=unsigned(compID)+1;
  Word15::qp=unsigned(int(cu.qp)+64);
  Word15::intra=unsigned(CU::isIntra(cu));
  Word15::inter=unsigned(!cu.cs->slice->isIntra());
  Word15::depth=unsigned(tu.depth);''')
            after('  unsigned       signPattern = (signPred ? 0 : m_binDecoder.decodeBinsEP(numSigns) << (32 - numSigns));',r'''  if(!signPred && numSigns){
    uint32_t packet[44]={Word15::frame,Word15::tu,Word15::plane,Word15::qp,Word15::intra,Word15::inter,Word15::depth,cctx.width(),cctx.height(),unsigned(cctx.minSubPos()),numSigns,signPattern};
    if(numSigns>16)std::abort();
    for(unsigned id=0;id<numSigns;id++){
       packet[12+id]=unsigned(sigBlkPos[id]);
       packet[28+id]=unsigned(std::abs(coeff[sigBlkPos[id]]));
    }
    Word15::record(packet);
  }''')
        dst=unit/name;dst.write_text(data)
        cmd=shlex.split(obj['command']);out=dst.with_suffix('.o')
        args=cmd[:cmd.index('-o')]+['-I'+str(source.parent),'-c',str(dst),'-o',str(out)]
        subprocess.run(args,cwd=bd,check=True)
        objs.append(str(out))
    cwd=bd/'source/App/DecoderApp'
    link=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    link[link.index('-o')+1]=str(exe15)
    link[link.index('-o'):link.index('-o')]=objs
    subprocess.run(link,check=True,cwd=cwd)
    print('reader',sha(exe15),flush=True)
    subprocess.run(['sync','-f',unit],check=True)
def observe(task):
    sc,k,n,p=task
    dest=area/k;dest.mkdir(parents=True,exist_ok=True)
    out=dest/'words.u32';status=dest/'proof.json';log=dest/'decoder.log'
    srcfile=p/'input.bin'
    appid=sha(exe15);sid=sha(srcfile)
    if status.exists() and status.stat().st_size:
        v=json.loads(status.read_text())
        if v['binary']==appid and v['input']==sid and out.is_file() and sha(out)==v['words'] and sha(log)==v['log']:return v
    with log.open('wb')as l:
        subprocess.run([exe15,'-b',srcfile],stdout=l,stderr=l,env=dict(clean(),EP15_FILE=str(out)),cwd=dest,check=True)
    md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',log.read_text())
    assert len(md)==n and md==json.loads((p/'ready.json').read_text())['md5']
    a=np.fromfile(out,'<u4').reshape(-1,44)
    assert (a[:,0]>=1).all() and (a[:,0]<=n).all() and (a[:-1,0]<=a[1:,0]).all()
    total=0
    for j in range(n):
        z=a[a[:,0]==j+1];assert np.all(z[:,5]==int(j>0))
        cols=np.arange(16)
        mask=(cols<z[:,10,None])
        words=((z[:,11,None]>>(31-cols))&1)[mask]
        assert np.all(z[:,10]<=16)and np.all(z[:,28:][mask]>0)
        assert np.all((z[:,12:28]<(z[:,7]*z[:,8])[:,None])[mask])
        origin=np.fromfile(p/f'{j}.ep',dtype='<u2').reshape(-1,8)
        ref=origin[origin[:,0]==4433]
        assert len(words)==len(ref) and np.array_equal(words,ref[:,7]),(k,j,len(words),len(ref))
        assert np.array_equal(np.repeat(z[:,2],z[:,10]),ref[:,6]),(k,'planes')
        assert np.array_equal(np.repeat(z[:,10],z[:,10]),ref[:,4]+ref[:,1]+1),(k,'group width')
        total+=len(words)
    v=dict(scope=sc,case=k,frames=n,binary=appid,input=sid,words=sha(out),log=sha(log),groups=len(a),bits=total)
    status.write_text(json.dumps(v,indent=2))
    print(k,len(a),total,flush=True)
    return v
def run():
    tasks=[x for x in inventory()if x[0]in tags];assert len(tasks)==57
    trial=observe(tasks[0])
    with futures.ThreadPoolExecutor(3)as pool:rec=list(pool.map(observe,tasks))
    assert sum(x['bits']for x in rec)==sum(int(x['sign_tail'])for x in rows(r/'map15/audit.csv'))
    save(area/'verified.csv',rec)
    subprocess.run(['sync','-f',r],check=True)
    print('complete',len(rec),sum(x['bits'] for x in rec),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='build':build()
    if sys.argv[1]=='run':run()

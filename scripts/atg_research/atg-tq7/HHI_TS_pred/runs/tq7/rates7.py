from measure7 import *
Z=f/'tarif';Z.mkdir(exist_ok=True)
def buildp():
 bp=(A/'DecoderLib/BinDecoder.cpp').read_text()
 cr=(A/'DecoderLib/CABACReader.cpp').read_text()
 ds=(A/'DecoderLib/DecSlice.cpp').read_text()
 ew=(A/'EncoderLib/CABACWriter.cpp').read_text()
 c=ew.index('void CABACWriter::last_sig_coeff(');a=ew.index('  unsigned ctxLast;',c);b=ew.index('  unsigned zoTbWdith ',a)
 g=ew.index('  for (ctxLast = 0;',b);end=ew.index('\n}',g)
 imp=ew[a:b]+ew[g:end].replace('m_binEncoder.','')
 synced(Z/'patcher7.h',(f/'patcher7.h').read_text().replace('// IMPLEMENTATION',imp).replace(' void endPoint(', (f/'tariff.inc').read_text()+' void endPoint(').replace('    mute=false;', '    alt[0]->record(cctx,comp);mute=false;'))
 shutil.copy(P(codec.X)/'writer.inc',Z/'writer.inc')
 def after(s,x,y):
    assert s.count(x)==1,x
    return s.replace(x,x+'\n'+y)
 bp=after(bp,'void BinDecoderBase::finish()\n{','  patcher::s().end();')
 for k in ('bin,1','value,numBins','bins,numBins'):
    bp=after(bp,'if (tsAudit) { tsAudit->ep('+k+'); }','    patcher::s().ep('+k+');')
 bp=after(bp,'if (tsAudit) { tsAudit->bin(ctxId,bin,probModel.estFracBits(bin)); }','  patcher::s().regular(bin,ctxId,probModel.state()>>6);')
 cr=after(cr,'  m_binDecoder.reset(qp, (int)sliceType);','  patcher::s().begin(slice,qp,(int)sliceType);')
 for t in ['CU::isOnCtuBottom(cu)','false']:
    cr=after(cr,'m_binDecoder.setBinBufferActive('+t+');','    for(auto &a:patcher::s().alt)a->buffer.setActive('+t+');')
 cr=after(cr,'  unsigned posLastX = 0, posLastY = 0;','  patcher::s().mute=true;')
 i=cr.index('  if (tu.cu->slice->m_reverseLastSigCoeffFlag)',cr.index('int CABACReader::last_sig_coeff'))
 cr=cr[:i]+'  patcher::s().finishPoint(cctx,tu,compID,posLastX,posLastY);\n'+cr[i:]
 for x,y in [('cabacReader.m_CABACDataStore->updateBufferState(slice);','a->data.updateBufferState(slice);'),('cabacReader.updateCtxs(getBinVector(ctuXPosInCtus));','a->models.updateCtxs(&a->vec[ctuXPosInCtus]);'),('cabacReader.setBinBuffer(getBinVector(ctuXPosInCtus));','a->buffer.setBinStoreVector(&a->vec[ctuXPosInCtus]);'),('cabacReader.setBinBuffer(nullptr);','a->buffer.setBinStoreVector(nullptr);'),('storedCtx = cabacReader.getCtx();','a->stash=a->ctx;'),('cabacReader.m_CABACDataStore->storeCtxStates(slice, storedCtx);','a->data.storeCtxStates(slice,a->stash);')]:
    ds=after(ds,x,'    for(auto&a:patcher::s().alt)'+y)
 def gcc(k):
    name,src=k;p=Z/(name+'.cpp');synced(p,'#include "patcher7.h"\n'+src)
    codec.compile_src(e_base,p,'DecoderLib',p.with_suffix('.o'));return p.with_suffix('.o')
 with cf.ThreadPoolExecutor(3)as pool:obj=list(pool.map(gcc,[('DecSlice',ds),('BinDecoder',bp),('CABACReader',cr)]))
 codec.link(e_base,'DecoderApp',obj,Z/'Read')
def watch(k):
 a,md,s,_=rawinfo(k,True);d=cd(k);pr=Z/'Read';dest=d/'terms.bin'
 if not (d/'rate.json').exists():
    with tempfile.TemporaryDirectory(dir=d)as p:
        p=P(p);y=p/'out.yuv';codec.decoded(pr,s,p,md,'check',y);assert sha(y)==a['reference']
        data=s.read_bytes();assert old.rewrite(data,p,p,a['n'])[0]==data
        assert sha(p/'terms.bin')==sha(dest);(p/'tariff.bin').replace(d/'tariff.bin')
        save(d/'rate.json',dict(sha=sha(dest),pr=sha(pr),base=sha(s),rec=sha(y)))
 meta=load(d/'rate.json');assert meta['sha']==sha(dest)and meta['pr']==sha(pr)
 print(k,dest.stat().st_size//96,flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:buildp()
 if 'test'in sys.argv:watch(learn[1])
 if 'dev'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:list(pool.map(watch,learn+dev7))

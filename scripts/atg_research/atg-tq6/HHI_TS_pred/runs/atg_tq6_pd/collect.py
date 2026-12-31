from base import *
import transfer
here=P(__file__).resolve().parent
root=here.parent/'atg_tq6/S0G0'
bat=here/'reader';bat.mkdir(exist_ok=True)
long=[k for k in transfer.keys if k.endswith('q32')]
keys=dev+test+long
def sourceinfo(k):
 if k in long:
    q=transfer.meta(k);ref=q['anchor'];pic=transfer.pictures(k)
    return dict(k=k,p=ref['stream'],s=q['ref'],h=q['md'],r=ref['rec'],raw=ref['raw'],bits=ref['bits'],title=q['title'],ss=q['start'],width=q['width'],height=q['height'],qp=q['qp'],n=32,x=pic,conf=ref['config_sha'])
 m=case(k);q=load(wdir(k,0)/'meta.json');pic=raw(k)
 assert sha(m['stream'])==q['stream']and hashlib.sha256(pic.tobytes()).hexdigest()==q['source']
 conf=next(v for v in csvread(here.parent/'atg_tq6/inputs.csv')if v['key']==k)
 return dict(k=k,p=q['stream'],s=m['stream'],h=m['hashes'],r=q['rec'],raw=conf['raw'],bits=q['bits'],title=m['title'],ss=m['offset'],width=m['width'],height=m['height'],qp=m['qp'],n=3,x=pic,conf=conf['config'])
def mod(name):
 lib='DecoderLib'if name=='DecCu'else'CommonLib'
 src=(root/f'source/Lib/{lib}/{name}.cpp').read_text()
 def rep(a,b):
    nonlocal src
    assert src.count(a)==1,a
    src=src.replace(a,b)
 if name=='DecCu':
    rep('      m_pcInterPred->motionCompensation(cu, predBuf, RPLX, true, chroma, nullptr, false);','''      pd::enter(cu);
      m_pcInterPred->motionCompensation(cu, predBuf, RPLX, true, chroma, nullptr, false);
      pd::finish(cu,predBuf);''')
    rep('void DecCu::xReconInter(CodingUnit &cu)\n{','void DecCu::xReconInter(CodingUnit &cu)\n{\n  pd::reset();')
    rep('    m_pcTrQuant->invTransformNxN(currTU, compID, resiBuf, cQP, hasSignPred);','''    m_pcTrQuant->invTransformNxN(currTU, compID, resiBuf, cQP, hasSignPred);
    if(isLuma(compID)) pd::saveTU(currTU,cs.getPredBuf(area),resiBuf,cQP,m_pcReshape->m_fwdLUT,cs.slice->m_lmcsEnabledFlag&&m_pcReshape->m_ctuFlag,lumaReshape,0);''')
    rep('    m_pcTrQuant->invTransformNxN(tu, compID, piResi, cQP, hasSignPred);','''    m_pcTrQuant->invTransformNxN(tu, compID, piResi, cQP, hasSignPred);
    if(isLuma(compID)) pd::saveTU(tu,piPred,piResi,cQP,m_pcReshape->m_fwdLUT,slice.m_lmcsEnabledFlag&&(m_pcReshape->m_ctuFlag||slice.isIntra()),false,1);''')
 if name=='InterPrediction':
    rep('  PROFILER_SCOPE(1, g_timeProfiler, P_MOTION_COMP_WEIGHT_AVG);','''  PROFILER_SCOPE(1, g_timeProfiler, P_MOTION_COMP_WEIGHT_AVG);
  if (!chromaOnly && cu.refIdx[0]>=0 && cu.refIdx[1]>=0)
     pd::before(cu,pcYuvSrc0,pcYuvSrc1,bioApplied,isOOB && (isOOB[0]||isOOB[1]));''')
 if name=='TrQuant':
    a='  const auto sgnPrdCosts = xCalcSignPredCosts(tu, resCompID, predSignPositions, fwdLUT);'
    rep(a,a+'''
  if(isLuma(resCompID)) pd::costs(tu,predSignPositions,sgnPrdCosts);''')
 f=bat/(name+'.cpp');o=f.with_suffix('.o')
 synced(f,'#include "pd.h"\n'+src)
 codec.compile_src(root,f,lib,o)
 return o
def build():
 src=(root/'source/Lib/CommonLib/TypeDef.h').read_text()
 for macro,value in [('JVET_BJUT_ATG_E10',0),('JVET_BJUT_TQ5',0),('JVET_BJUT_TQ6',0),('CABAC_RETRAINED_INIT',1)]:
    assert re.search(r'^#define\s+'+macro+r'\s+'+str(value)+r'\s*$',src,re.M)
 shutil.copy(here/'pd.h',bat/'pd.h')
 with cf.ThreadPoolExecutor(3)as p:objs=list(p.map(mod,['InterPrediction','TrQuant','DecCu']))
 codec.link(root,'DecoderApp',objs,bat/'Trace')
def run(k):
 d=here/'capture'/k;d.mkdir(exist_ok=True,parents=True)
 q=sourceinfo(k);h,w=q['height'],q['width'];pr=bat/'Trace'
 assert sha(q['s'])==q['p'] and old.count(q['s'].read_bytes())==q['bits']
 assert sha(root/'cfg/encoder_lowdelay_nx2High.cfg')==q['conf']
 print(k,'read',flush=True)
 with tempfile.TemporaryDirectory(dir=d)as temp:
    dest=P(temp)
    rec=dest/'rec.yuv';xx=q['x'].reshape(q['n'],h,w);assert not (xx%4).any()
    (xx//4).astype(np.uint8).tofile(dest/'Y.bin')
    (dest/'size.txt').write_text(f'{w} {h} {q["n"]}\n')
    out=codec.decoded(pr,q['s'],dest,q['h'],'read',rec)
    assert sha(rec)==q['r'] and len(q['h'])==q['n']
    assert sha(q['s'])==q['p']
    for name in ['read.log','tu.bin','sign.bin','inter.csv']:
        (dest/name).replace(d/name)
 md={a:b for a,b in q.items()if a not in ['x','h','s']}
 md.update(decoder=sha(pr),md5=len(q['h']),tu=sha(d/'tu.bin'),sign=sha(d/'sign.bin'),inter=sha(d/'inter.csv'))
 save(d/'record.json',md);print(k,'verified',q['bits'],flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:build()
 for s,ids in [('first',dev[:1]),('rest',dev[1:]),('test',test),('long',long)]:
    if s in sys.argv:
        with cf.ThreadPoolExecutor(2)as pool:list(pool.map(run,ids))

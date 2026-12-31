from model13 import *
base=r/'versions/S10/HHI'
lib='source/Lib/'
com=lib+'CommonLib/'
modes={22:'high',23:'high_intra',24:'lite',25:'full'}
parent={22:'s8_fused_hi',23:'s8_fused_hi',24:'s10_pairLite',25:'s10_pair'}
def change(k,items):
    old=(base/k).read_text();s=old
    for a,b in items:
        assert s.count(a)==1,(k,a)
        s=s.replace(a,b)
    p=w/k
    assert p.read_text()in [s,old]
    p.write_text(s)
def build():
    for line in (base/'E9-SHA256SUMS').read_text().splitlines():
        h,k=line.split('  ');assert sha(base/k)==h,k
    assert sum(sum(int(z[k])for k in list(z)[1:])for z in rows(r/'check13.csv'))==17480832
    p=w/com/'Atg9Spectrum.h'
    if p.is_file():assert sha(p)==sha(r/'spectrum13.h')
    p.write_text((r/'spectrum13.h').read_text())
    change(com+'Atg85Config.h',[('profiles=21;','profiles=25;'),('JVET_BJUT_ATG_E9 > 21','JVET_BJUT_ATG_E9 > 25'),('revision[]="S10"','revision[]="S13"')])
    change(com+'AtgPath.h',[('  uint16_t texture9[144]{};', '''  uint16_t texture9[144]{};
  // 1-based coordinates of the signalled last position, then clipped mass and occupancy.
  uint16_t spectra[4]{};'''),('        case 29: tier=', '''        case 33: case 34: tier=3;break;
        case 35: tier=(regular && previous<32) ? 3:(broad ? 7:8);break;
        case 36:
        case 29: tier=''')])
    change(com+'Atg85.h',[('#include "Atg9Predict.h"','#include "Atg9Predict.h"\n#include "Atg9Spectrum.h"'),
       ('  if (g==12 && p.mode>=19 && p.a.inter) { p.lastRow=r; return r; }','''  if (g==12 && p.mode>=19 && p.a.inter)
  {
    const unsigned last=p.lastRow;
    p.lastRow=r;
    if(p.mode>=33)return Atg9::spectrum(p,c,g,r,r,last,model);
    return r;
  }'''),
       ('    if (p.mode>=19 && (g==12 || g==13)) return q;','''    if (p.mode>=19 && (g==12 || g==13))
    {
      if(p.mode>=33)return Atg9::spectrum(p,c,g,r,q,previous,model);
      return q;
    }''')])
    change(com+'ContextModelling.h',[('#include "CommonDef.h"','#include "CommonDef.h"\n#include "Atg85Config.h"'),
       ('  unsigned sigCtxIdAbs(int scanPos, const TCoeff *coeff, const int state)','''  unsigned sigCtxIdAbs(int scanPos, const TCoeff *coeff, const int state
#if JVET_BJUT_ATG_E9
                       , uint16_t *spectral = nullptr
#endif
                       )'''),
       ('    m_tmplCpSum1 = sumAbs - numPos;','''    m_tmplCpSum1 = sumAbs - numPos;
#if JVET_BJUT_ATG_E9
    if (spectral)
    {
      spectral[2] = uint16_t(sumAbs);
      spectral[3] = uint16_t(numPos);
    }
#endif''')])
    for fn,writer in [('EncoderLib/CABACWriter.cpp',True),('DecoderLib/CABACReader.cpp',False)]:
        target=lib+fn
        txt=(base/target).read_text()
        head='  cctx.setScanPosLast(tu.lastPos[compID]);\n\n  // '+('code'if writer else 'parse')+' subblocks'
        arg='m_path' if writer else '&m_binDecoder.path'
        def pointer():
            return '    auto *sp13='+arg+';\n'
        insert0='''#if JVET_BJUT_ATG_E9
  {
'''+pointer()+'''    if (sp13 && sp13->mode>=33)
    {
      sp13->spectra[0]=uint16_t(cctx.posX(cctx.scanPosLast())+1);
      sp13->spectra[1]=uint16_t(cctx.posY(cctx.scanPosLast())+1);
      // At the last position the entire causal stencil consists of zeros.
      sp13->spectra[2]=sp13->spectra[3]=0;
    }
  }
#endif
'''
        hook0=head.replace(';\n\n',';\n'+insert0+'\n')
        hook1='  for (; nextSigPos >= minSubPos && remRegBins >= MAX_REG_BINS; nextSigPos--)'
        insert1='''#if JVET_BJUT_ATG_E9
  uint16_t *spectral13=nullptr;
  {
'''+pointer()+'''    if (sp13 && sp13->mode>=33 && (!sp13->a.inter || sp13->mode==33 || sp13->mode==36))
      spectral13=sp13->spectra;
  }
#endif
'''
        suffix1='cctx.sigCtxIdAbs(nextSigPos, coeff, state);'
        suffix2='cctx.sigCtxIdAbs(nextSigPos, coeff,\n                       state);'
        extra='''cctx.sigCtxIdAbs(nextSigPos, coeff, state
#if JVET_BJUT_ATG_E9
                       , spectral13
#endif
                       );'''
        change(target,[(head,hook0),(hook1,insert1+hook1),(suffix1,extra),(suffix2,extra)])
    freeze=dict(version='S13',primary=[22,24],controls=[23,25],profiles=modes,parent=parent,train=['fit','transfer'],selection=['history','dev32','main','classB'],
                validation=['hold','extra','unseen32','freshB','market'],known_prior_version_evidence=True)
    sources=[t/name for name in ['native13.py','model13.py','radius13.hpp','hazard13.hpp','gate13.py','price13c.cpp','fit13b.cpp']]+[r/'spectrum13.h',r/'freeze10.json']
    for h in 'ABCD':sources+=sorted((r/('halo13'+h)).glob('*.fit'))
    freeze['hashes']={str(f.relative_to(w)):sha(f)for f in sources}
    out=r/'freeze13.json';z=json.dumps(freeze,indent=2)+'\n'
    if out.is_file():assert out.read_text()==z
    else:out.write_text(z)
if __name__=='__main__':build()

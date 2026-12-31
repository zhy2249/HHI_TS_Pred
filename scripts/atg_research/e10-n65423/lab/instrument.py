from pathlib import Path
import re
lib=Path('HHI/source/Lib')
def change(t,a,b):
 assert t.count(a)==1,(a,t.count(a));return t.replace(a,b)
def block(s):return '\n#if JVET_BJUT_ATG_NX\n'+s+'\n#endif\n'
for enc in [False,True]:
 folder=lib/('EncoderLib'if enc else 'DecoderLib')
 name='CABACWriter' if enc else 'CABACReader'
 f=folder/(name+'.h');t=f.read_text().replace('  nx::Input m_nx;','  nx::Input m_nx[7];\n  unsigned m_nTask=0;')
 f.write_text(t)
 f=folder/(name+'.cpp');s=f.read_text()
 inc='#include "CommonLib/NXInput.h"'
 common='''#if JVET_BJUT_ATG_NX
#include "CommonLib/NXApi.h"
'''
 bn='m_binEncoder.encodeBin' if enc else 'm_binDecoder.decodeBin'
 nx=('static_cast<BinEncoder_Std&>(m_binEncoder).encodeNX' if enc else 'static_cast<BinDecoder_Std&>(m_binDecoder).decodeNX')
 common+='#define NX_BIN(task,...) ((m_nTask==task||m_nTask==9)?'+nx+'(__VA_ARGS__,m_nx[task]):'+bn+'(__VA_ARGS__))\n#else\n#define NX_BIN(task,...) '+bn+'(__VA_ARGS__)\n#endif\n'
 a=s.index('#include "' +name+'.h"');a=s.index('\n',a)+1
 s=s[:a]+common+s[a:]
 code='m_binEncoder.isEncoding()?cu.cs->sps->nxMode:0'if enc else 'cu.cs->sps->nxMode'
 p=s.index('void '+name+'::coding_unit(');i=s.index('{',p)+1
 s=s[:i]+block('''  const unsigned nxCode='''+code+''';
  m_nTask=nxCode/100;
  if(m_nTask){
    const unsigned ch=to_underlying(partitioner.chType);
    nx::setup(m_nx,nxCode,cu,partitioner,cuRestrictedLeft[ch],cuRestrictedAbove[ch]);
  }''')+s[i:]
 i=s.index('  // skip data',p)
 s=s[:i]+block('  if(m_nTask==6||m_nTask==9)m_nx[6].pos=unsigned(cu.skip);')+s[i:]
 # Conditional dispatch restricted to target callsites; outside this set the original regular path is untouched.
 pattern=re.escape(bn)+r'\(([^;{}]*?)\);'
 # nested if/return calls: locate by balancing instead of matching across a semicolon
 out='';pos=0;tot={}
 for mt in re.finditer(re.escape(bn)+'\\(',s):
  i=mt.start();b=mt.end();d=1
  while d:
   d+=int(s[b]=='(')-int(s[b]==')');b+=1
  sub=s[i:b];g=0
  if 'Ctx::SkipFlag('in sub:g=2
  elif re.search(r'Ctx::(?:MergeFlag|RegularMergeFlag|MergeIdx|MmvdFlag|MmvdMergeIdx|MmvdStepMvpIdx|GeoMmvdFlag|GeoMmvdStepMvpIdx|GPMIntraFlag|GeoBldFlag|BMMergeFlag)\(',sub):g=6
  elif re.search(r'cctx\.last[XY]CtxId|Ctx::last[XY]',sub):g=4
  elif ('Ctx::JointCbCrFlag' in sub or 'Ctx::QtRootCbf('in sub or ('ctxSet(ctxId)' in sub and s.rfind('::cbf_comp(',0,i)>s.rfind('\n}',0,i))):g=3
  elif 'gtX, ctxId' in sub or (not enc and s[i-22:i].strip().endswith('gtX            =')and sub.endswith('(ctxId)')):g=5
  if not g:continue
  tot[g]=tot.get(g,0)+1
  out+=s[pos:i]+sub.replace(bn+'(',f'NX_BIN({g}, ',1);pos=b
 s=out+s[pos:];print(name,tot)
 assert tot[2]==2 and tot[5]==1 and tot[3]==3 and tot[6]>12 and tot[4]>=6
 s=change(s,'    transform_unit_last(tu, cuCtx, partitioner);',block('  if(m_nTask==3||m_nTask==9)m_nx[3].tu();')+'    transform_unit_last(tu, cuCtx, partitioner);')
 # Context for CBF uses only previously declared modes, never a value to be coded.
 idx=s.index('void '+name+'::transform_unit_last(');i=s.index('{',idx)+1
 s=s[:i]+block('  if(m_nTask==3||m_nTask==9) nx::cuMode(m_nx[3],*tu.cu,tu.depth);')+s[i:]
 z=s.index('NX_BIN(3, ');p=s.rfind('\n',0,z)
 assert 'RootCbf' in s[z:z+65]
 s=s[:p]+block('  if(m_nTask==3||m_nTask==9) nx::cuMode(m_nx[3],cu,0);')+s[p:]
 k=s.index(name+'::last_sig_coeff(');ix=s.index('  for (',k)
 s=s[:ix]+block('''  if(m_nTask==4||m_nTask==9)
    nx::startLast(m_nx[4],tu,compID,cctx.width(),cctx.height(),maxLastPosX,maxLastPosY);''')+s[ix:]
 yy='  for (ctxLast = 0; ctxLast < groupIdxY;' if enc else '  for (; posLastY < maxLastPosY;'
 xg='groupIdxX' if enc else 'posLastX';yg='groupIdxY' if enc else 'posLastY'
 s=change(s,yy,block('  if(m_nTask==4||m_nTask==9){m_nx[4].prefix='+xg+';m_nx[4].pos=0;}')+yy)
 key='  if ('+xg+' > 3)'
 s=change(s,key,block('  if(m_nTask==4||m_nTask==9){m_nx[4].previous='+yg+';m_nx[4].pos=0;}')+key)
 p=s.index(name+'::residual_coding_coef(');i=s.index('{',p)+1
 s=s[:i]+block('  if(m_nTask==5||m_nTask==9){m_nx[5].level();m_nx[5].plane=unsigned(compID);}')+s[i:]
 key='  for (; nextSigPos >= minSubPos && remRegBins >= MAX_REG_BINS; nextSigPos--)'
 i=s.index(key);s=s[:i]+block('  uint8_t *nxPair=(m_nTask==5||m_nTask==9) && (m_nx[5].mask&3) ? m_nx[5].pair:nullptr;')+s[i:]
 s,n=re.subn(r'cctx\.sigCtxIdAbs\(nextSigPos, coeff,\s*state\)', 'cctx.sigCtxIdAbs(nextSigPos, coeff, state\\n#if JVET_BJUT_ATG_NX\\n                       , nxPair\\n#endif\\n                       )',s)
 assert n==2
 j=s.index('unsigned ctxId = cctx.greaterXCtxIdAbs(k, ctxOff);',i)
 j=s.rfind('\n',i,j)
 s=s[:j]+block('''        if(m_nTask==5||m_nTask==9){
          auto &a=m_nx[5];a.gt=k;
          if(k==1){
            if(nextSigPos==cctx.scanPosLast()){a.pair[0]=0;a.pair[1]=0;}
            nx::levelStart(a,nextSigPos,minSubPos,cctx.scanPosLast(),cctx.posX(nextSigPos),cctx.posY(nextSigPos),
                           state,numNonZero-1,remRegBins);
          }
        }''')+s[j:]
 f.write_text(s+'\n#undef NX_BIN\n')
p=lib/'DecoderLib/VLCReader.cpp';s=p.read_text()
i=s.index('  xReadRbspTrailingBits();',s.index('  xReadFlag(uiCode, "sps_extension_present_flag");'))
s=s[:i]+'''#if JVET_BJUT_ATG_NX && defined(NX_CAPTURE)
  CHECK(pcSPS->nxMode,"collector expects Current");
  pcSPS->nxMode=931;
#endif
'''+s[i:]
s=s.replace('partId!=32&&partId>', 'partId!=32&&!(taskId==3&&(partId==33||partId==34))&&partId>')
p.write_text(s)
p=lib/'CommonLib/TypeDef.h';s=p.read_text().replace('#if JVET_BJUT_ATG_NX && ((', '#if JVET_BJUT_ATG_NX && JVET_BJUT_ATG_NX!=333 && JVET_BJUT_ATG_NX!=334 && ((')
p.write_text(s)


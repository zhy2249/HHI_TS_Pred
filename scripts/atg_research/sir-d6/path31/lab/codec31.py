from thirtyone import *
import shlex
cards=[('Tiny31',1,0xd731,'small','1'),('Pair31',2,0xd732,'valid','1'),('Quad31',4,0xd733,'valid','3')]
def catalog(save=True):
 rows=[]
 for name,n,c,which,key in cards:
  cases=tab31(which+'_check_summary');v=[x for x in cases if x['id']==key];assert len(v)==2 and all(q['n']==q['wins'] for q in v)
  rows.append(dict(name=name,terms=n,code=hex(c),trial=which,id=key,bytes=144 if n==1 else n*288,state=(144 if n==1 else n*288)+4,seed='zero',table=0))
 if save:save31('cards',rows)
 else:assert tab31('cards')==[{k:str(v)for k,v in x.items()}for x in rows]
 return rows
def inputs(host,card):
 n=int(card['terms']);code=card['code'];name=card['name'];base=work31/name
 lib=host/'source/Lib/DecoderLib';base.mkdir(exist_ok=True)
 vlc=(lib/'VLCReader.cpp').read_text()
 vlc=vlc.replace('  pcSPS->m_e10Mode = 0;','  pcSPS->m_e10Mode = 0;\n  bool explicit31 = false;')
 a=vlc.index('          pcSPS->m_e10Mode = e10::fromCode');b=vlc.index('          continue;',a)
 vlc=vlc[:a]+f'''          CHECK(uiCode!={code}u||explicit31||e10::fromCode(uiCode),"expected SIR-D6-31 identity");
          explicit31=true;
'''+vlc[b:]
 a=vlc.index('  if (pcSPS->m_e10Mode)\n  {');b=vlc.index('\n  }',a)+4
 vlc=vlc[:a]+f'''  CHECK(!explicit31||pcSPS->m_e10Mode,"expected SIR-D6-31 signal");
  msg(INFO,"SIR-D6-31-R1 mode={name} identity=0x{int(code,16):04X} zero=on modelFile=off EP=batch\\n");'''+vlc[b:]
 put(base/'Ident31.cpp',vlc)
 b=(lib/'BinDecoder.cpp').read_text().replace('#include "BinDecoder.h"','#include "BinDecoder.h"\n#include "plain31.hpp"\nstatic thread_local plain31::Carry<'+str(n)+'> live31;')
 b=b.replace('  path.start();','  path.start(); live31.reset();')
 i=b.index('  const unsigned row = path.mode ? path.run');j=b.index('\n#else',i)
 entry='  decltype(live31)::Pending temp;\n  plain31::Local x{};\n'
 if n>1:
  entry+='''  const auto&a=path.a;
  if(plain31::coeff(ctxId))x=plain31::Local::bin(int(a.x)-1,int(a.y)-1,path.spectra[2],path.spectra[3],a.step,a.state);
  else{
   x=plain31::Local::structure(a.lw,a.lh,a.legal);
   x.scan=uint8_t(a.col);
  }
'''
 b=b[:i]+entry+'''  const unsigned row=live31.read(temp,ctxId,raw,x);
  uint32_t lpsRange=1+((m_range*std::min(row,511u-row))>>9);'''+b[j:]
 b=b.replace('  probModel.update(bin);','  live31.update(temp,bin);\n  probModel.update(bin);')
 b=b.replace('  if (path.mode) path.advance(ctxId, raw, row, bin);','  // The dedicated reader carries no old prediction mode.')
 assert 'path.run('not in b and 'path.advance('not in b
 put(base/'Bin31.cpp',b)
 if n==1:return
 r=(lib/'CABACReader.cpp').read_text()
 mark='  partitioner.initCtu(area, ChannelType::LUMA, cs);';assert r.count(mark)==1
 r=r.replace(mark,mark+'\n  m_binDecoder.path.a = {};')
 block='''  {
    auto &a = m_binDecoder.path.a;
    const auto &unit=partitioner.currArea().block(partitioner.chType);
    a.lw=e10::bits(unit.width);a.lh=e10::bits(unit.height);a.legal=0;a.col=0;
    for(unsigned j=2;j<6;j++)a.legal|=unsigned(canSpl[j])<<j;
'''
 if n==4:
  block+='''    const auto ch=partitioner.chType;
    auto sizeCode=[&](const CodingUnit*u){
      if(!u)return 0;
      const auto &neighbor=u->block(ch);
      return std::clamp(4+int(a.lw)+int(a.lh)-int(e10::bits(neighbor.width))-int(e10::bits(neighbor.height)),1,7)>>1;
    };
    a.col=uint16_t(4*sizeCode(cuRestrictedLeft[to_underlying(ch)])+sizeCode(cuRestrictedAbove[to_underlying(ch)]));
'''
 block+='  }\n'
 mark='  bool canSpl[6] = { canNo, canQt, canBh, canBv, canTh, canTv };'
 assert r.count(mark)==1;r=r.replace(mark,mark+'\n'+block)
 mark='  cctx.setScanPosLast(tu.lastPos[compID]);'
 assert r.count(mark)==1;r=r.replace(mark,mark+'\n  m_binDecoder.path.spectra[2]=m_binDecoder.path.spectra[3]=0;')
 start=r.index('  uint16_t *spectral10=nullptr;')
 j=r.index('#endif',start)
 r=r[:start]+'  uint16_t *spectral10=m_binDecoder.path.spectra;\n'+r[j:]
 i=r.index('    if (m_binDecoder.path.mode != 0)',start);j=r.index('#endif',i)
 r=r[:i]+'''    {
      auto&a=m_binDecoder.path.a;
      a.x=cctx.posX(nextSigPos)+1;
      a.y=cctx.posY(nextSigPos)+1;
'''+('''      a.state=state;
      a.step=nextSigPos-minSubPos+1;
'''if n==4 else '')+'''    }
'''+r[j:]
 assert r.count('spectral10=m_binDecoder.path.spectra')==1
 put(base/'Syntax31.cpp',r)
def build(host,card):
 host=Path(host).resolve();inputs(host,card)
 n=int(card['terms']);name=card['name'];base=work31/name;lib=host/'source/Lib/DecoderLib';cfg=host/'build/vscode-r/source'
 flags=['g++','-I'+str(lab31),'-I'+str(lib)]
 if os.getenv('D6_BUILD_PATH'):flags+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 flags+=sum([shlex.split(v.split(' = ')[1])for v in (cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 assert '-march=native'not in flags and '-msse4.1'in flags
 objs=[]
 for stem in (['Bin31','Ident31']+(['Syntax31']if n>1 else [])):
  obj=base/(stem+'.o');subprocess.run(flags+['-c',base/(stem+'.cpp'),'-o',obj],check=True);objs.append(obj)
 dr=cfg/'App/DecoderApp';cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 app=base/('Read'+name);cmd[i+1]=app;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 for f in [*objs,app]:
  with f.open('rb')as stream:os.fsync(stream.fileno())
 print(name,sha(app),flush=True)
if __name__=='__main__':
 for c in catalog():
  if len(sys.argv)==2 or c['name']in sys.argv[2:]:build(sys.argv[1],c)

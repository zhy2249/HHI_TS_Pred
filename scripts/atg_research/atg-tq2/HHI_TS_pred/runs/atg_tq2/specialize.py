from common import *
import difflib,shutil
from encode import cw,bw,vh
from native import entropy,header,reader
pack=R/'H8'/'HHI';src=pack/'source/Lib'
M='JVET_BJUT_ATG_TQ2'
def wrap(s,t):
    # Preserve Current source exactly in disabled sections.
    a=s.splitlines(keepends=True);b=t.splitlines(keepends=True);part=[]
    for op,i,j,k,l in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes():
        if op=='equal':part+=a[i:j];continue
        part+=['#if '+M+'\n']+b[k:l]
        if i<j:part+=['#else\n']+a[i:j]
        part+=['#endif\n']
    return ''.join(part)
def specialize():
    paths=['source','cfg','models','cmake','thirdparty','tests']
    if not (pack/'source').exists():
        pack.mkdir(exist_ok=True,parents=True)
        for name in paths:shutil.copytree(W/name,pack/name)
        for name in ('Makefile','CMakeLists.txt','CMakePresets.json','COPYING','README.md'):shutil.copyfile(W/name,pack/name)
        (pack/'scripts').mkdir(exist_ok=True)
        for p in (W/'scripts').glob('ts_*test.cpp'):shutil.copyfile(p,pack/'scripts'/p.name)
    def readfile(name):return (W/'source/Lib'/name).read_text()
    def writefile(p,v):
        if not p.exists() or p.read_text()!=v:p.write_text(v)
    writefile(src/'CommonLib/TypeDef.h',readfile('CommonLib/TypeDef.h').replace('#define CABAC_RETRAINED_INIT 1','''#define CABAC_RETRAINED_INIT 1

// TQ2-H8. 0 = original retrained Current. 1 = H8, bitstream ID 0xD398.
#ifndef JVET_BJUT_ATG_TQ2
#define JVET_BJUT_ATG_TQ2 1
#endif
#if JVET_BJUT_ATG_TQ2 != 0 && JVET_BJUT_ATG_TQ2 != 1
#error "JVET_BJUT_ATG_TQ2 must be 0 or 1"
#endif'''))
    sps='CommonLib/SequenceParameterSet.h'
    code=readfile(sps)
    assert code.count('struct SPS\n{')==1
    writefile(src/sps,code.replace('struct SPS\n{','struct SPS\n{\n#if JVET_BJUT_ATG_TQ2\n  bool m_tq2H8 { false };\n#endif'))
    p=src/'CommonLib/TQ2';p.mkdir(exist_ok=True)
    blob=(R/'headgrid4.bin').read_bytes()
    writefile(p/'H8Data.h','#pragma once\nnamespace tq2 {\ninline constexpr unsigned char packed[]={\n'+''.join('  '+','.join(map(str,blob[i:i+24]))+',\n' for i in range(0,len(blob),24))+'};\n}\n')
    writefile(p/'maps.h',(R/'maps.h').read_text())
    fields=(R/'schema.h').read_text()
    fields=fields[:fields.index('  int width=length(a.span);')]+'''  return z;
}
}
'''
    fields=fields.replace('if(g<3)return z;', 'if(g!=3)return z;').replace('return 4;','return -1;').replace('return 5;','return -1;').replace('return 6;','return -1;')
    fields=fields[:fields.index(' if((c>=175')]+' return -1;\n}\n'+fields[fields.index('constexpr int NF'):]
    fields=fields.replace('  z[76]=length(p.total);','  ').replace('z[82]=length(p.unit);z[83]=length(p.large);','')
    fields=fields[:fields.index('  z[84]=')]+fields[fields.index('  z[86]='):]
    fields=fields.replace('    if(g==5){unit+=y;small+=1-y;}','').replace('    if(g==6){large+=y;}','').replace('[7]','[4]').replace('for(int i=0;i<7;i++)','for(int i=0;i<4;i++)')
    fields=fields.replace('z[11]=s[4]','z[11]=s[7]')
    # The feature indices s[7] and h[7] are not lengths.
    orig=(R/'schema.h').read_text()
    fields=fields[:fields.index('inline Feature describe')]+orig[orig.index('inline Feature describe'):orig.index('  int width=length(a.span);')]+'''  return z;
}
}
'''
    fields=fields.replace('z[76]=length(p.total);','').replace('z[82]=length(p.unit);z[83]=length(p.large);','')
    fields=fields[:fields.index('  z[84]=')]+fields[fields.index('  z[86]='):]
    writefile(p/'schema.h',fields)
    obs=(R/'observer.h').read_text()
    obs=obs[:obs.index('    if(stage==10)')]+''' }
};
}
'''+obs[obs.index('namespace tq2::obs'):]
    writefile(p/'observer.h',obs.replace('#include "engine.h"','#include "schema.h"'))
    c=(R/'compact.h').read_text().replace('#include "engine.h"','''#include "schema.h"
#include "maps.h"
#include "H8Data.h"
#include <stdexcept>
#include <cstdio>
#include <array>
#include <vector>''').replace('namespace tq2 {','namespace tq2 {\nusing namespace std;')
    c=c[:c.index('  void load(')]+'''  void load(){
      size_t pos=0;
      auto byte=[&](){if(pos>=sizeof(packed))throw runtime_error("H8 short");return int(packed[pos++]);};
'''+c[c.index('      auto word='):]
    c=c.replace('if(f.peek()!=EOF)throw runtime_error("trailing data");\n    }','if(pos!=sizeof(packed))throw runtime_error("H8 extra");')
    c=c.replace('n!=(M==32?1230:894)||nt!=(M==32?128:120)','n!=894||nt!=120')
    w=w0=(R/'fastwire.h').read_text()
    w=w[w.index('namespace tq2 {'):].replace('inline thread_local Compact<32> high;','').replace('high.fresh();','')
    w=w[:w.index('inline void select')]+'''inline void activate(bool on){
  if(on && !small.step)small.load();
  profile=on?0xd398:0;
}
'''+w[w.index('inline int ask'):]
    w=w.replace('(profile==0xd398&&t>=4)','t>=4').replace('profile==0xd398?small.score(z,t):high.score(z,t)','small.score(z,t)').replace('&&(t<4||profile!=0xd398)','')
    w=w.replace('return Book::row(old,t==1?-d:d);','''if(t==1)d=-d;
 uint64_t a0=uint64_t(2*old+1)*Exp[max(0,d)];
 uint64_t a1=uint64_t(1023-2*old)*Exp[max(0,-d)];
 return int((a0<<9)/(a0+a1));''')
    writefile(p/'H8.h',c+'\n'+w)
    targets={'DecoderLib/VLCReader.cpp':header,'DecoderLib/CABACReader.cpp':reader,'DecoderLib/BinDecoder.cpp':entropy,'EncoderLib/CABACWriter.cpp':cw,'EncoderLib/BinEncoder.cpp':bw,'EncoderLib/VLCWriter.cpp':vh}
    for file,fn in targets.items():
        s=readfile(file);t=fn(s)
        t=t.replace('#include "wire.h"','#include "CommonLib/TQ2/H8.h"').replace('#include "observer.h"','#include "CommonLib/TQ2/observer.h"').replace('tq2::past.enter();','tq2::enter();')
        if fn==header:
            t=t.replace('tq2::profile=0;','pcSPS->m_tq2H8=false;').replace('tq2::select(uiCode);','CHECK(uiCode!=0xd398,"unknown TQ2 profile");pcSPS->m_tq2H8=true;fprintf(stderr,"TQ2-H8 decoder SPS D398\\n");')
        if fn==reader:
            t=t.replace('void CABACReader::initCtxModels(Slice &slice)\n{','void CABACReader::initCtxModels(Slice &slice)\n{\n  tq2::activate(slice.m_sps->m_tq2H8);')
        if fn==vh:t=t.replace('TQ2-U32 encoder SPS D381','TQ2-H8 encoder SPS D398').replace('0xd381','0xd398')
        if fn==bw:t=t.replace('tq2::profile=257;','tq2::activate(true);')
        if fn in (reader,cw):
            i=t.index('    if(tq2::profile){\n      auto &a=tq2::a;') if fn==reader else t.index('    if(isEncoding()){\n      auto &a=tq2::a;')
            j=t.index('\n    }',i)+6
            t=t[:i]+t[j:]
            t=''.join(l for l in t.splitlines(keepends=True)if not any(m in l for m in ['tq2::shelf.expose(tu,compID,8)','tq2::a.kind=k','tq2::a.groupIndex=subSetId']))
        if fn in (bw,entropy):
            t=t.replace('tq2::ask(ctxId,origT,probModel.getWinSizes(),probModel.getAdaptRateWeight())','ctxId>=1203 && (ctxId<1296||ctxId>=1299) ? origT : tq2::ask(ctxId,origT,probModel.getWinSizes(),probModel.getAdaptRateWeight())')
        final=wrap(s,t)
        if final.startswith('#if '+M):
            final='#include "CommonLib/CommonDef.h"\n'+final
        writefile(src/file,final)
    print('isolated H8 ready')
if __name__=='__main__':specialize()

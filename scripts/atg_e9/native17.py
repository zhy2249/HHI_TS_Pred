from common_report import *
from combine import inventory,load,price9
import shutil
base=r/'versions/S16/HHI'
lib='source/Lib/'
com=lib+'CommonLib/'
modes={36:'cut',37:'budget',38:'coeff'}
versions=[('s17_'+v,'stop17_'+v,k) for k,v in modes.items()]
def edit(file,pairs):
    old=(base/file).read_text()
    s=old
    for a,b,n in pairs:
        assert s.count(a)==n,(file,a[:55],s.count(a))
        s=s.replace(a,b)
    assert (w/file).read_text() in (old,s)
    (w/file).write_text(s)
def build():
    assert sha(base/'E9-SHA256SUMS')=='4957745c0558893900602effc26d57dd6fbad51ca46f498a5af93750317efd7a'
    edit(com+'Atg85Config.h',[('profiles=35;','profiles=38;',1),('JVET_BJUT_ATG_E9 > 35','JVET_BJUT_ATG_E9 > 38',1),('revision[]="S16"','revision[]="S17"',1)])
    edit(com+'AtgPath.h',[('    uint32_t address=~0u;', '''    // S17 counts only regular bins. A retired family cannot be read again in this substream.
    unsigned events17=0, last17=0;
    bool retired17=false;
    uint32_t address=~0u;''',1),
         ('        previous=fine;', '''        last17=address==~0u?0:events17;
        events17=0;
        previous=fine;''',1),
         ('        case 45: case 46:', '''        case 47: case 48: {
          retired17=retired17||events17>=2048;
          bool busy=(last17>=2048||events17>=2048);
          bool full=regular && (mode==47 || !busy || previous<32);
          tier=full?3:(broad?7:8);
          break;
        }
        case 49:
        case 45: case 46:''',1)])
    edit(com+'Atg9Score.h',[('mode==43||mode==46','mode==43||mode>=46',1)])
    edit(com+'Atg9Joint.h',[('p.mode==39 || p.mode==44','p.mode==39 || p.mode==44 || p.mode==49',1),
        ('p.mode>=42 && p.mode!=44','p.mode>=42 && p.mode!=44 && p.mode!=49',1)])
    edit(com+'Atg85.h',[
        ('p.mode>=42 && p.mode!=44','p.mode>=42 && p.mode!=44 && p.mode!=49',3),
        ('  const unsigned q=parentRequest(p,c,r,g,model,pending);','''#if JVET_BJUT_ATG_E9
  if(g==12 && p.budget9.retired17 && p.a.inter)
  {
    p.lastRow=r;
    return r;
  }
#endif
  const unsigned q=parentRequest(p,c,r,g,model,pending);''',1),
        ('  if(p.mode>=42)p.score16.push','''  if(p.mode>=47)
  {
    ++p.budget9.events17;
    if(g==12 && p.budget9.retired17 && p.a.inter)
    {
      p.history=AtgE4::advance(p.history,c,y);
      return;
    }
  }
  if(p.mode>=42)p.score16.push''',1)])
    for f in ['EncoderLib/CABACWriter.cpp','DecoderLib/CABACReader.cpp']:
        edit(lib+f,[('sp13->mode>=42 && sp13->mode!=44','sp13->mode>=42 && sp13->mode!=44 && sp13->mode!=49',1)])
    files=[t/f for f in ('stopping17.cpp','stop17.py','native17.py','inverse16.inc','facts16.hpp')]+[base/'E9-SHA256SUMS',r/'freeze16.json']
    src=dict(version='S17',profiles=modes,train='frozen S16 weights',selection=['main','classB','history','dev32'],validation=['unseen32','freshB','hold','extra','market'],scope='short windows only',decoder_reference_percent=108,threshold=2048,prior_results_known=True,hashes={str(p.relative_to(w)):sha(p)for p in files})
    dest=r/'freeze17.json';text=json.dumps(src,indent=2)+'\n'
    if dest.exists():assert dest.read_text()==text
    else:dest.write_text(text)
    s=(t/'build16.sh').read_text().replace('S16','S17').replace('lock16','lock17').replace('incomplete16','incomplete17').replace('freeze16.json','freeze17.json')
    (t/'build17.sh').write_text(s)
    print('S17',sha(dest))
if __name__=='__main__':build()

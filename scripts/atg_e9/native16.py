"""Commit no source. Independent native models from frozen S14, no change to existing mode identities."""
from filter16 import *
from common_report import app_info
from emitS import c
import shutil
base16=r/'versions/S14/HHI'
com='source/Lib/CommonLib/'
def patch16(k,changes):
    old=(base16/k).read_text()
    a=old
    for text,sub,n in changes:
        assert a.count(text)==n,(k,text,a.count(text))
        a=a.replace(text,sub)
    assert (w/k).read_text()in (old,a),k
    (w/k).write_text(a)
def prepare16():
    for srcfile,name in [(t/'engine16.hpp','Atg9Score.h'),(t/'Atg9FilterWeights.inc','Atg9FilterWeights.inc')]:
        q=c/name
        assert not q.exists()or sha(q)==sha(srcfile)
        shutil.copyfile(srcfile,q)
    patch16(com+'Atg85Config.h',[('profiles=30;','profiles=35;',1),('JVET_BJUT_ATG_E9 > 30','JVET_BJUT_ATG_E9 > 35',1),('revision[]="S14"','revision[]="S16"',1)])
    patch16(com+'AtgPath.h',[('#include "Atg9Calibration.h"','#include "Atg9Calibration.h"\n#include "Atg9Score.h"',1),
      ('  int pending14=0;', '''  int pending14=0;
  AtgScore16::State score16{};''',1),
      ('        case 39: case 40:', '''        case 45: case 46: tier=regular ? 3:(broad ? 7:8); break;
        case 44:
        case 39: case 40:''',1),
      ('        case 37: case 38:', '''        case 42: case 43:
        case 37: case 38:''',1)])
    dynamic='p.mode==37 || p.mode==41 || (p.mode>=42 && p.mode!=44)'
    patch16(com+'Atg9Joint.h',[('p.mode==39)return r;','p.mode==39 || p.mode==44)return r;',1),('p.mode==37 || p.mode==41',dynamic,1)])
    patch16(com+'Atg85.h',[('p.mode==37 || p.mode==41',dynamic,3),
        ('template<class Model> inline unsigned request(State &p,','template<class Model> inline unsigned parentRequest(State &p,',1),
        ('inline void finish(State &p,unsigned c,unsigned r,unsigned y,unsigned g,const Pending&pending)\n{','''template<class Model>
inline unsigned request(State &p,unsigned c,unsigned r,unsigned g,const Model &model,Pending &pending)
{
  const unsigned q=parentRequest(p,c,r,g,model,pending);
#if JVET_BJUT_ATG_E9
  if(p.mode>=42){
    p.score16.before=q;
    const int d=p.score16.select(p.mode,g,g+20u*unsigned(p.a.inter!=0),int(r),int(q));
    return AtgE4::odds[unsigned(48+d)*512u+q];
  }
#endif
  return q;
}
inline void finish(State &p,unsigned c,unsigned r,unsigned y,unsigned g,const Pending&pending)
{
#if JVET_BJUT_ATG_E9
  if(p.mode>=42)p.score16.push(p.mode,g,g+20u*unsigned(p.a.inter!=0),int(r),y);
#endif''',1)])
    for item in ['EncoderLib/CABACWriter.cpp','DecoderLib/CABACReader.cpp']:
        patch16('source/Lib/'+item,[('sp13->mode==37 || sp13->mode==41','sp13->mode==37 || sp13->mode==41 || (sp13->mode>=42 && sp13->mode!=44)',1)])
    files=[t/q for q in ('native16.py','engine16.hpp','Atg9FilterWeights.inc','inverse16.inc','filter16.py','range16.cpp','innovation16.hpp','smooth16.cpp','smooth16.py','facts16.cpp','facts16.hpp','bank16.hpp','project16.cpp','project16.py','ledger16.py')]+[target16/f'lin{z}.i16'for z in [26,28,30]]+[r/'bounds16.csv',r/'freeze14.json',base16/'E9-SHA256SUMS']
    spec=dict(version='S16',profiles=p16,reference='retrained Current',decoder_reference_percent=108,secondary_percent=[105,103],scope='existing short windows only',fit=train16,selection=screen,later=hold16,prior_results_known=True,hashes={str(k.relative_to(w)):sha(k)for k in files})
    dest=r/'freeze16.json';s=json.dumps(spec,indent=2)+'\n'
    assert not dest.exists()or dest.read_text()==s
    dest.write_text(s)
    script=(t/'build14.sh').read_text().replace('S14','S16').replace('lock14','lock16').replace('incomplete14','incomplete16').replace('freeze14.json','freeze16.json')
    script=script.replace('make -j','sync -f "$r"\nmake -j')
    (t/'build16.sh').write_text(script)
    print('S16',sha(dest))
if __name__=='__main__':prepare16()

from qbase import *
def main0():
 src=proj/'source'
 def load(k):return (T/'HHI/source'/k).read_text()
 extra=menu[2:];assert [q['id']for q in extra]==list(range(455,506))
 assert len({int(q['sps'],16)for q in extra}|{int(q['sps'],16)for q in nj('modes')})==505
 k='Lib/CommonLib/TypeDef.h'
 s=load(k).replace('NJ3 - select an entry in NJ3-modes.csv.','NJ3-Q1 - see Q1-modes.csv and NJ3-modes.csv.').replace('#define JVET_BJUT_NJ3_MODE 30','#define JVET_BJUT_NJ3_MODE 386').replace('NJ3_MODE>454','NJ3_MODE>505')
 put(src/k,s)
 k='Lib/CommonLib/CommonDef.h';s=load(k)
 s=replace(s,'constexpr unsigned limit=454;', 'constexpr unsigned limit=505;')
 a=s.index('};',s.index('uint16_t ids[limit+1]'))
 s=s[:a]+','+','.join(q['sps']for q in extra)+s[a:]
 a=s.index('\n};',s.index('familyRoute[limit+1]'))
 s=s[:a]+',\n'+',\n'.join(' {'+','.join(map(str,route(q)))+'}'for q in extra)+s[a:]
 a=s.index('};',s.index('unsigned providers[limit+1]'))
 masks=',\n '.join('0x%05Xu'%q['mask']for q in extra)
 s=s[:a]+',8'*len(extra)+s[a:a+2]+'''
// Q1 suppresses the unselected families at the final prediction stage.
// Bit 12 has no learned table. Legacy modes retain the original group-3 path.
inline constexpr uint32_t qFlags[limit-454]={
 '''+masks+'''
};
inline bool useFrozen(unsigned m,unsigned g)
{
  if(g==12)return false;
  if(m<455)return true;
  // Other group-3 routes are already gated by familyRoute.
  return (((qFlags[m-455]|0x%05Xu)>>g)&1u)!=0;
}
'''%(((1<<20)-1)^bitmask(F))+s[a+2:]
 put(src/k,s)
 k='Lib/CommonLib/Contexts.h';s=replace(load(k),'if(selected==1)return g!=12?additive(g,c,raw,m):raw;', 'if(selected==1)return useFrozen(mode,g)?additive(g,c,raw,m):raw;')
 put(src/k,s)
 for k in ['App/EncoderApp/encmain.cpp','Lib/DecoderLib/VLCReader.cpp','Lib/EncoderLib/VLCWriter.cpp']:
  s=load(k).replace('NJ3 R1','NJ3-Q1 R1').replace('NJ3 mode=','NJ3-Q1 mode=').replace('NJ3-BVI','NJ3-Q1-BVI').replace('matching NJ3 route','matching NJ3-Q1 route')
  put(src/k,s)
 write(tables/'modes.csv',menu);write(proj/'Q1-modes.csv',menu);write(tables/'spec.csv',spec)
 write(tables/'aliases.csv',[dict(logical=k,actual=n,mode=byname[n]['id'])for k,n in aliases.items()])
 changes=[]
 for f in sorted(src.rglob('*')):
  if f.is_file():
   base=sha(T/f.relative_to(root))
   if base!=sha(f):changes.append(dict(file=str(f.relative_to(proj)),before=base,after=sha(f)))
 assert len(changes)==6
 write(tables/'changes.csv',changes)
 print(len(menu),len(extra),changes[0]['file'])
if __name__=='__main__':main0()

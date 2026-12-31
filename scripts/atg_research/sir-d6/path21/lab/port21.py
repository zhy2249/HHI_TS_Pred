from twentyone import *
from port12 import sub
def view(n):return (lab18/n).read_text()
def change(s):
 s=s.replace('from eighteen import *','from twentyone import *').replace('wk=work18;dist=pub18;srcdir=lab18;take=tab18;export=save18;tb=tb18','wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21').replace('path17/tables/','path18/tables/')
 for a,b in [('replay18','replay21'),('Read18','Read21'),('D6-18','D6-21'),('Wave18','Split21'),('Byte18','Sum21'),('Swift18','Thin21'),('Pair17','Wave18'),('0xd695','0xd698'),('0xd694','0xd699'),('0xd696','0xd69a'),('0xd691','0xd694')]:s=s.replace(a,b)
 return s
def gen():
 s=change(view('replay18.cpp'))
 s=sub(s,('driver18.hpp','driver21.hpp'),('pack17::Pair anchor;','direct18::Wave anchor;'),('route18::Tape','route21::Tape'),('direct18::Wave wide;','route21::Split wide;\n route21::Share combo;'),('direct18::Swift one;','route21::Thin one;'),('direct18::Byte light;','route21::Sum light;'),('one.prepare(path);','combo.prepare(path);one.prepare(path);'),('one.reset();','combo.reset();one.reset();'),('if(code==0xd69a)','if(code==0xd69b)combo.begin(pos[now]);\n   if(code==0xd69a)'),('else r.feed(light);','else if(method==0xd69b)r.feed(combo);else r.feed(light);'),('  if(method==0xd694)return','  if(method==0xd69b)return tape.predict(combo,e,z,scan);\n  if(method==0xd694)return'),('  else if(method==0xd69a)one.commit(y);','  else if(method==0xd69a)one.commit(y);\n  else if(method==0xd69b)combo.commit(y);'),('0xd698,0xd699,0xd69a','0xd698,0xd699,0xd69a,0xd69b'),('||id==0xd69a)','||id==0xd69a||id==0xd69b)'))
 s=s.replace('[6]','[7]').replace('k<6','k<7').replace('item,f,argv[7]','item,f,argv[6]')
 put(lab21/'replay21.cpp',s)
 s=change(view('charge18streams.py')).replace("0xd69a:'Thin21'","0xd69a:'Thin21',0xd69b:'Share21'").replace('len(out)==6','len(out)==7').replace('len(arr)//6','len(arr)//7')
 put(lab21/'charge21.py',s)
 s=change(view('pre18.py')).replace('charge18streams','charge21').replace('tab18(','tab21(').replace('save18(','save21(')
 s=s.replace("tab21('paths')if x['i']==i and x['variant']==a['variant']","tab21('mix')if x['i']==i and x['idx']==a['idx'] and x['model']==a['mask']")
 s=s.replace("  if key==65535:assert body==data","  if key==65535:assert body==data\n  if name=='Wave18':assert signal(body,key)==(work18/'dev'/i.zfill(3)/'Wave18.bin').read_bytes()")
 put(lab21/'pre21.py',s)
if __name__=='__main__':gen()

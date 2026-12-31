from twentytwo import *
def gen():
 s=(lab22/'timer22.py').read_text()
 s=s[:s.index('names=')]+"""names=['Probe4','Probe7','Probe8','Probe9','Probe10','Probe5']
"""+s[s.index('idx='):]
 s=s.replace('key[-1]',"key[5:]").replace("work22/'profile'","work22/'layer'")
 s=s.replace("range(9)","range(7)").replace('%8 for i in (0,1,7,2,6,3,5,4)','%6 for i in (0,1,5,2,4,3)').replace('list(range(8))','list(range(6))')
 s=s.replace("save22('profile'","save22('layer'").replace("tab22('profile'","tab22('layer'")
 s=s.replace('==288','==168').replace('==7056','==4116').replace('len(lanes)==8','len(lanes)==6').replace('len(v)==72','len(v)==42')
 s=s.replace('for l in range(8)]','for l in range(6)]')
 s=s.replace("native=rel('Split21'),common=rel('Probe0')","native=rel('Probe5'),common=rel('Probe4')")
 s=s.replace("'profile_points'","'layer_points'").replace("'profile_summary'","'layer_summary'")
 put(lab22/'window22.py',s)
if __name__=='__main__':gen()

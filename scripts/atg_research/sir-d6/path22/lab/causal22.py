from twentytwo import *
def create():
 s=(lab22/'timer22.py').read_text()
 s=s[:s.index('names=')]+"""names=['Split21','Reuse22','Fuse22']
idx=['30','35','62','66','86','89','118','121']
"""+s[s.index('cases='):]
 s=s.replace("work22/'profile'","work22/'causal'")
 s=s[:s.index(" rows=work22/(i+")]+" f=d/'Split21.bin';g=d/'Split21.log'\n"+s[s.index(" assert a['stream']==sha(f)"):].replace("and rows.stat().st_size==int(ref['events'])*2","")
 s=s.replace("return rows,f,md","return f,md").replace("rows,src,md,n=inputs","src,md,n=inputs").replace("as g, rows.open('rb')as guide:","as g:").replace("stdin=guide","stdin=subprocess.DEVNULL")
 s=s[:s.index(' found=re.findall')]+""" assert 'D6-DIAGNOSTIC-ONLY'not in text
 return 0
"""+s[s.index('def measure():'):]
 s=s.replace("range(9)","range(7)")
 s=s[:s.index("    order=")]+"""    order=[(max(0,t-1)+i)%3 for i in range(3)]
    if t>3:order.reverse()
"""+s[s.index("    if num=='RA'"):]
 s=s.replace("save22('profile'","save22('causal'").replace("tab22('profile'","tab22('causal'")
 s=s.replace('==288','==168').replace('==7056','==4116').replace('len(lanes)==8','len(lanes)==3').replace('len(v)==72','len(v)==21')
 s=s.replace("==list(range(8))","==[0,0,1,1,2,2]").replace("range(8)]","range(6)]")
 s=s.replace("prev=names[j-1] if j else n","prev=names[0]").replace("common=rel('Probe0')","common=rel('Reuse22')")
 s=s.replace("'profile_points'","'causal_points'").replace("'profile_summary'","'causal_summary'").replace("('common','saved'","('native','saved'")
 put(lab22/'native22.py',s)
def verify():
 a=tab22('exact');b=tab22('life')
 assert len(a)==25 and len(set(v['i'] for v in a))==25
 for z in a:
  g=[u for u in b if u['i']==z['i']]
  assert all(r['digest']==z['digest'] for r in g) and sum(int(r['events'])for r in g)==int(z['events'])
  assert int(g[0]['events'])+int(z['flipped'])==int(z['events'])
 print(sum(int(r['events'])for r in a),sum(int(r['flipped'])for r in a),a[0])
if __name__=='__main__':verify();create()

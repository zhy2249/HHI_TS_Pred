from collections import defaultdict,Counter
from pathlib import Path
import re,csv,hashlib,zipfile,os,io,json
M=Path.cwd().parents[1];P=M.parents[1];X=M/'runs/e10_mixed'
D=M/'docs/experiments/atg_e10_mixed/ablation';R=M/'docs/experiments/results/atg_e10_mixed'
def write(file,rows):
 with (D/file).open('w',encoding='utf-8',newline='')as f:
  g=csv.DictWriter(f,list(rows[0]),lineterminator='\n');g.writeheader();g.writerows(rows)
def read(file):return list(csv.DictReader(Path(file).open(encoding='utf-8-sig')))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tmp(group,i):
 if i in (12,27,28,29,31):return 'G'
 if 74<=i<=105:return 'R'
 if 122<=i<=143 and i!=132:return 'VMX'
 if 52<=i<=56 or 62<=i<=73 or i==132:return 'M'
 if 0<=i<=24 or 32<=i<=43 or 106<=i<=121:return 'V'
 if group==3:
  if i in (44,45,46,47,61):return 'V'
  if i in (48,49,50,51,59,60):return 'VM'
  if i in (57,58):return 'M'
 raise ValueError(('temporal',group,i))
def nt(group,i):
 if i in (0,1,198):return 'B'
 if 2<=i<=15 or 40<=i<=47 or i in (68,69,176,177,184,185,231,238):return 'P'
 if (16<=i<=39 or i in (192,193,194,195,196,197,200,202,203,229,230,234) or 240<=i<=335):return 'H'
 if i in (72,73,74,75,76,77,188,191):return 'PS'
 if 48<=i<=67 or i in (70,71,78,79,92,93,94,95,189,190,232,233):return 'S'
 if 80<=i<=91 or i in (179,180,182):return 'F'
 if i==183:return 'PF'
 if 96<=i<=111 or i in (205,206):return 'A'
 if 132<=i<=175 or i in (210,215,217,219,220):return 'K'
 if i in (221,224,225,236,237):return 'PK'
 if i in (222,223,226,227):return 'FK'
 raise ValueError((group,i))
def parse(txt):
 state={};store=defaultdict(dict); idx=0; mode=0;records={}; tags={}
 for lineno,l in enumerate(txt.splitlines(),1):
  m=re.search(r'^(?:#if|#elif) JVET_BJUT_ATG_E10 == ([123])$',l)
  if m:mode=int(m[1]);path='main'
  if 'unsigned State::limited' in l:path='limited'
  if 'unsigned State::request' in l:path='request'
  m=re.search(r'^  case (\d+):',l)
  if m:group=int(m[1]);tab=0
  m=re.search(r'const (?:uint16_t|int) q(\d+)\s*=\s*([^;]+);',l)
  if m:state[mode,int(m[1])]=m[2]
  m=re.search(r'\+=\s*(?:(weights|fullScore)\[(\d+)\]\[(.+)\]|(part|weight)<(\d+)>\((\d+),\s*(.+)\));',l)
  if not m:continue
  kind,a,expr,kind2,step,b,second=m.groups()
  if not kind:kind={'part':'coeff','weight':'joint'}[kind2]
  tid=int(a or b);expr=expr or second
  cells=expr.split(' | ');assert len(cells)==6,(mode,lineno)
  vals=[]
  for j,w in enumerate(cells):
   if j:assert re.search(r'<<\s*'+str(j)+r'\)',w)
   x=re.search(r'(t|texture9)\[(\d+)\]',w);q=re.search(r'\bq(\d+)\b',w)
   if x:
    f='t'+x[2];code=tmp(mode,int(x[2]))
   elif q:
    i=int(q[1]);assert (mode,i) in state,(mode,i)
    if mode==3 and i>=176:
     xi=int(re.search(r'texture9\[(\d+)\]',state[mode,i])[1]);assert xi==i-176
     f='t'+str(xi);code=tmp(mode,xi)
    else:
     f='q'+str(i);code=nt(mode,i)
   elif ('ctx'in w or 'raw'in w)and mode==1:f='ctx'if'ctx'in w else 'raw';code='B'
   elif w.lstrip('(').startswith(('64*occ','64*s','64*(x*x')):f='ratio';code='K'
   else:raise ValueError((mode,lineno,w))
   vals.append((f,code))
  key=(mode,kind,tid);rec=(group,tab,expr,vals)
  if key in records:assert rec==records[key],(key,rec,records[key])
  else:records[key]=rec
  store[key][path]=lineno
  tags[key]=str(lineno)
  tab+=1
 return records,store
def inventory():
 z=json.loads((X/'freeze.json').read_text());s=[]
 for label,key in [('e10-models','parent'),('e10-mixed','new')]:
  p=P/label/'source.zip';assert sha(p)==z[key]
  with zipfile.ZipFile(p)as f:
   assert len([u for u in f.namelist()if not u.endswith('/')])==324
   s.append(f.read('source/Lib/CommonLib/E10Models.inl').decode())
 assert s[0].split('#elif JVET_BJUT_ATG_E10 == 2')[1].split('#elif JVET_BJUT_ATG_E10 == 3')[0]==s[1].split('#elif JVET_BJUT_ATG_E10 == 2')[1].split('#elif JVET_BJUT_ATG_E10 == 3')[0]
 prev,_=parse(s[0]);m,src=parse(s[1]);assert m.keys()==prev.keys()
 diff={(int(v['mode']),int(v['family']),int(v['table']),int(v['bit'])):v for v in read(R/'changes.csv')}
 actions=[]; hits=Counter()
 for (g,key,tid),(fam,n,expr,values) in m.items():
  old=prev[g,key,tid]; assert old[:2]==(fam,n)
  bits=[]
  for bit,(u,v)in enumerate(zip(old[2].split(' | '),expr.split(' | '))):
   if u==v:continue
   d=diff[g,fam,n,bit];assert d['removed']==u and d['added'] in v
   bits.append(bit);hits[g,values[bit][0]]+=1
  assert len(bits)<=1
  loc=src[g,key,tid]
  sname='|'.join(str(x)for x in loc.values())
  actions.append(dict(group=g,family=fam,local_table=n,array=key,array_index=tid,source_lines=sname,changed_bit=bits[0]if bits else '',**{'b'+str(j):f+'@'+c for j,(f,c)in enumerate(values)}))
 print('tables',Counter(k[0]for k in m),'replacements',hits,'references',sum(len(x)for x in src.values()))
 assert len(m)==791 and sum(hits.values())==len(diff)==219
 stats=[]
 for g in (1,2,3):
  mm=[(k,x[3])for k,x in m.items()if k[0]==g]
  by=Counter()
  for k,v in mm:
   for f,c in v:by[c]+=1
  print(g,len(mm),by)
  for name,code in [('P','P'),('H','H'),('S','S'),('F','F'),('A','A'),('K','K'),('V','V'),('R','R'),('M','M'),('G','G'),('X','X'),('T','VRMG'),('N','PHSFAK'),('T+N','VRMGPHSFAK')]:
   counts=[sum(bool(set(code)&set(c))for f,c in v)for _,v in mm]
   if not sum(counts):continue
   stats.append(dict(group=g,remove=name,removed_slots=sum(counts),affected_tables=sum(n>0 for n in counts),constant_tables=sum(n==6 for n in counts),free_cells=sum(1<<(6-n)for n in counts),all_slots=6*len(mm)))
 print('counts',[(x['remove'],x['removed_slots'],x['affected_tables'])for x in stats if x['group']==3])
 write('table_bits.csv',actions);write('module_counts.csv',stats)
if __name__=='__main__':inventory()

from six import *
old5=root/'path5'
def confirm(part):
 prev={r['i']:r for r in take('events_'+part)}
 known={r['i']:r for r in read(old5/('tables/branch_'+part+'_points.csv'))if r['width']=='8'and r['mode']=='3_0'}
 a=take('verify_'+part)
 assert len(a)==len({(r['i'],r['label'])for r in a})==2*len(prev)==2*len(known)
 if part!='check':
  h={(x['i'],x['variant']):x['hash']for x in take('sweep_'+part)if x['task']=='0'}
  path=wk/('initial_'+part+'.csv')
  if path.exists():
   omit=lambda rows:[q for q in rows if q['variant']not in ('C8_delayed','C8_alternate')]
   assert omit(read(path))==omit(take('sweep_'+part))
 for u in a:
  i=u['i'];k='J3'if u['label']=='Fold16'else'C8'
  assert prev[i]['digest']==known[i]['digest']
  assert co[i]['part']==part and u['frames']==co[i]['frames']and u['n']==prev[i]['n']
  assert u['active']==prev[i]['active'] and int(u['writes'])==int(u['active'])-(k=='J3')*int(u['continuations'])
  if k=='C8':assert u['pre']==prev[i]['digest']
  if part!='check':
   assert h[i,k+'_direct']==u['digest'] and h[i,k+'_pass']==u['pre']
 total=lambda k:sum(int(v[k])for v in a if v['label']=='Fold16')
 print(part,len(prev),*[total(k)for k in ['n','active','continuations','positions','implicit','escapes','change']])
def seal():
 assert sha(old5/'release/frozen.json')=='ecacb093fd82300d51c2fe5f0281de50d1aac2928c9f2015a07a9fe554e9b281'
 for k,v in json.loads((old5/'release/frozen.json').read_text())['files'].items():assert sha(root/k)==v
 for part in ('select','train'):confirm(part)
 assert take('Jtrain16')==read(old5/'tables/Htrain16.csv')
 assert all(len(set(r['part']for r in a))==1 for a in by(co.values(),lambda x:x['seq']).values())
 z=[old5/'release/frozen.json',t/'cohort.csv',old5/'work/H2_8.dat',wk/'Fold16.bin',wk/'J16_3_6.bin',wk/'W3_8.dat']
 z.extend(srcdir/u for u in 'direction.md events.hpp record6.cpp fold.py fold.hpp foldtrain.cpp word.hpp wordprice.cpp one.hpp trim.hpp pack6.cpp verify.cpp alternate.hpp seal6.py sweep.cpp'.split())
 z.extend(tb/(u+'.csv')for u in 'bounds Jtrain16 J16_select_summary word_summary sweep_select_summary sweep_train_summary verify_train verify_select flat_summary'.split())
 design=dict(identity='SIR-D6-06',plain='Drift16',folded='Fold16',old='C8 0xD685',mark='0xD686',compact='0xD646',main='Drift16, only new state is mean conditional tilt',alternative='Fold16 terminal write + origin address + same tilt. 19 sources six epochs J3, strength 3/4',train='BVI 19 source clips; 4 selection. 6 historical clips after freeze. 567 inherited unchanged.',protocol='all 35 BVI check arithmetic plus previously captured 44 CTC fixed short paths. Both fixed before these replays. No CTC tuning.',timing='six previous points Current 567 C8 Fold16 Drift16, one warm-up and five interleaved cycles',files={os.path.relpath(f,root):sha(f) for f in z})
 fp=dist/'frozen.json'
 if fp.exists():assert json.loads(fp.read_text())==design
 else:put(fp,json.dumps(design,indent=2)+'\n')
 print('sealed',sha(fp))
if __name__=='__main__':
 if 'check'in sys.argv:confirm('check')
 else:seal()

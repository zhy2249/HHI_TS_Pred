from core import *
ss=Path('docs/experiments')
res=ss/'results/atg_e10_mixed/ma1'
listed=[ss/s for s in ('README.md','results/README.md','TS_Predictor_Experiment_Log.md','TS_Predictor_Results_Ledger.md','atg_e10_mixed/README.md','results/atg_e10_mixed/README.md','atg_e10_mixed/ma1_results.md','atg_e10_mixed/ma1_methods.md')]
listed+=sorted(n.relative_to(m)for n in (m/res).glob('*'))
assert subprocess.check_output(['git','branch','--show-current'],cwd=m,text=True).strip()=='codex/atg-e10-mixed'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=m,text=True).strip()=='078e87e0b9717af7a3c509c7b1edd5d51b959fce'
for item in listed:
 f=m/item
 assert f.is_file()and not f.is_symlink() and f.stat().st_size<1024**2 and item.suffix in {'.csv','.md','.json'}
 t=f.read_text()
 if item in listed[:6]:
  delta=subprocess.check_output(['git','diff','--unified=0','--no-color','HEAD','--',str(item)],cwd=m,text=True)
  t='\n'.join(s[1:]for s in delta.splitlines()if s.startswith('+')and not s.startswith('+++'))
  assert t and 'ma1'in t,item
 else:assert sha(root/'delivery/MA1'/item)==sha(f),item
 assert not re.search(r'(/home/|\.codex/|@{2}|待计时|\x00|BEGIN (RSA |EC )?PRIVATE KEY|ghp_\w{30})',t),item
 if item.suffix=='.md':
  for href in re.findall(r'\]\(([^)]*)\)',t):
   assert (f.parent/href.split('#')[0]).exists(),(item,href)
 if item.suffix=='.csv':
  rr=list(csv.reader(t.splitlines()));assert len(rr)>1 and all(len(q)==len(rr[0])for q in rr)
  assert not any(x.startswith(('=','@'))for q in rr for x in q)
staged=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=m,text=True).splitlines()
if '--staged'in sys.argv:assert sorted(map(str,listed))==sorted(staged)
else:assert not staged
put(lab/'doclist.txt','\n'.join(map(str,listed))+'\n')
print(len(listed),'docs',len(staged),'staged and reviewed')

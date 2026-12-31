from core import *
branch='codex/atg-e10-mixed'
s=Path('docs/experiments')
res=s/'results/atg_e10_mixed/st2'
expected=[s/f for f in ('README.md','results/README.md','TS_Predictor_Experiment_Log.md','TS_Predictor_Results_Ledger.md','atg_e10_mixed/README.md','results/atg_e10_mixed/README.md','atg_e10_mixed/st2_methods.md','atg_e10_mixed/st2_results.md')]
expected+=sorted(p.relative_to(m)for p in (m/res).glob('*'))
assert subprocess.check_output(['git','branch','--show-current'],cwd=m,text=True).strip()==branch
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=m,text=True).strip()=='a3a683f254dfd83eb46d6da84547717e210c9825'
for item in expected:
 f=m/item
 assert f.is_file()and not f.is_symlink()and f.stat().st_size<1024**2 and item.suffix in {'.csv','.md','.json'}
 x=f.read_text()
 if item in expected[:6]:
  z=subprocess.check_output(['git','diff','--unified=0','--no-color','HEAD','--',item.as_posix()],cwd=m,text=True)
  x='\n'.join(a[1:]for a in z.splitlines()if a.startswith('+')and not a.startswith('+++'))
  assert x and 'st2' in x,item
 else:assert sha(root/'deliver/ST2'/item)==sha(f),item
 assert not re.search(r'(/home/|\.codex/|@{2}|\x00|BEGIN (RSA |EC )?PRIVATE KEY|ghp_\w{30}|…)',x),item
 if item.suffix=='.md':
  for href in re.findall(r'\]\(([^)]*)\)',x):
   assert (f.parent/href.split('#')[0]).exists(),(item,href)
 elif item.suffix=='.csv':
  rr=list(csv.reader(x.splitlines()))
  assert len(rr)>1 and all(len(z)==len(rr[0])for z in rr),item
  assert not any(s.startswith(('=','@'))for z in rr for s in z)
raw=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=m,text=True).splitlines()
if '--staged'in sys.argv:assert sorted(raw)==sorted(map(str,expected))
else:assert not raw,raw
print(len(expected),'doc files OK',len(raw),'staged')
put(lab/'listed.txt','\n'.join(map(str,expected))+'\n')

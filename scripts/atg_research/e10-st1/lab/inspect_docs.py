from core import *
ss=Path('docs/experiments')
base=ss/'results/atg_e10_mixed/st1'
files=[ss/n for n in ['README.md','TS_Predictor_Experiment_Log.md','TS_Predictor_Results_Ledger.md','results/README.md','atg_e10_mixed/README.md','results/atg_e10_mixed/README.md','atg_e10_mixed/st1_methods.md','atg_e10_mixed/st1_results.md']]
files+=sorted(f.relative_to(m) for f in (m/base).glob('*'))
for item in files:
 fp=m/item
 assert fp.is_file() and not fp.is_symlink()
 b=fp.read_text()
 if item in files[:6]:
  delta=subprocess.check_output(['git','diff','--no-color','--unified=0','HEAD','--',str(item)],cwd=m,text=True)
  b='\n'.join(s[1:] for s in delta.splitlines()if s.startswith('+')and not s.startswith('+++'))
  assert b and 'st1' in b,item
  for a in re.findall(r'\]\(([^)]*)\)',b):
   assert (fp.parent/a).exists(),(item,a)
 assert not re.search(r'(/home/|\.codex/|@{2}|\x00|BEGIN (RSA |EC )?PRIVATE KEY|ghp_\w{30})',b),(item,'unexpected')
 if item.name in ('st1_methods.md','st1_results.md')or item==base/'README.md':
  for a in re.findall(r'\]\(([^)]*)\)',b):
   assert (fp.parent/a).exists(),(item,a)
 if item.suffix=='.csv':
  r=list(csv.reader(b.splitlines()))
  assert len(r)>1 and all(len(q)==len(r[0])for q in r),item
  assert not any(x.startswith(('=','@'))for q in r for x in q)
  assert fp.stat().st_size<360000
  copy=root/'ST1_release'/item
  assert sha(fp)==sha(copy)
print('checked',len(files),'documentation files and links')
put(lab/'submit-files.txt','\n'.join(map(str,files))+'\n')
if '--staged'in sys.argv:
 raw=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=m,text=True).splitlines()
 assert sorted(raw)==sorted(map(str,files)),raw
 print('staged paths match')

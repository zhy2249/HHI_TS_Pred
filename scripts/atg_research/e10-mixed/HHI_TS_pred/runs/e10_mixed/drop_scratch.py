from shared import *
import stat
assert R.parent.name=='runs'and R.name=='e10_mixed'and R==R.resolve()
assert load('freeze.json')['new']==sha(W.parent/'source.zip')==sha(R/'fixed.zip')
assert len(rows('results/clock_rounds.csv'))==512
assert not subprocess.check_output(['git','-C',W,'ls-files','--','runs/e10_mixed'])
assert sha(B/'e10-models/source.zip')==load('freeze.json')['parent']
targets=[]
for name in ['mix0','mix1','mix2','mix3','preview','draft','incomplete']:
 t=R/name
 if not t.exists():continue
 assert t.parent==R and t.resolve()==t
 if name!='incomplete':
    assert (t/'source/Lib/CommonLib/E10Models.inl').is_file()
    assert (t/'source/Lib/CommonLib/TypeDef.h').read_text().count('#define JVET_BJUT_ATG_E10 ')==1
 targets.append(t)
matches=[]
for f in ['old1_Unified','old3_Unified']:
 for p in (R/'tapes'/f).glob('*/trace.dat'):
    assert p.resolve()==p and p.stat().st_size==load(p.parent/'ok.json')['trace']
    matches.append(p)
def total(t):
 return sum(p.stat().st_size for p in t.rglob('*')if p.is_file()and not p.is_symlink())
print([z.name for z in targets],len(matches),round((sum(total(t)for t in targets)+sum(p.stat().st_size for p in matches))/2**30,3))
if '--drop'in sys.argv:
 for p in matches:p.unlink()
 for p in targets:shutil.rmtree(p)

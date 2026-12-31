from common import *
def main():
 # Only these intermediate copies were created by the current two experiments.
 assert root.name in ('e10-nnext','e10-n4nl')
 assert rd(tables/'audit.json')['points']==(4608 if root.name=='e10-nnext'else 1120)
 assert len(rows(tables/'prefix.csv')) in (576,140)
 paths=[]
 for j in keys:
  f=root/'models'/('data'+str(j));n=int((root/'models'/('n'+str(j))).read_text().split()[1])
  assert f.stat().st_size==926*n and f.stat().st_nlink==1
  assert (root/'models'/f'ab{j}.wts').exists()
  for q in rows(tables/f'fold{j}.csv'):
   assert (E/'data'/q['case']/(str(j)+'.z')).is_file()
  paths.append(f)
 for k in cat:
  f=cache(k)/'fields.dat'
  assert f.stat().st_nlink==1 and rd(cache(k)/'ok.json')['records']*928==f.stat().st_size
  assert Path(cases[k]['file']).is_file()
  paths.append(f)
 for f in paths:
  assert f.resolve().parent.is_relative_to(root) and not f.is_symlink()
 write(tables/'scratch.csv',[dict(path=str(f.relative_to(root)),B=f.stat().st_size)for f in paths])
 print('released scratch',sum(f.stat().st_size for f in paths),len(paths))
 for f in paths:f.unlink()
if __name__=='__main__':main()

from config import *
if __name__=='__main__':
 for g in indices:
  for t in rows(tables/'trace_fit.csv'):
   if int(t['group'])==g:
    assert sha(root/'traces'/str(g)/(t['case']+'.cmt'))==t['hash']
  r=run([root/'bin/fit_ma',g],lab,'refit'+str(g),10)
  log('trained',g,r)
  for id0 in range(50,50+len(ret[g])):assert (root/'models'/f'{g}_{id0}.inl').is_file()
  put(meta/f'G{g}.frozen.json',{q.name:sha(q)for q in sorted((root/'models').glob(str(g)+'_*.inl'))})

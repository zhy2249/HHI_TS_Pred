from stage import *
def go(corpus,g):
 f=tables/f'addresses_{corpus}{g}.csv'
 while not f.is_file():time.sleep(4)
 ar=rows(f)
 ts={r['case']:r for r in ar}
 weight={k:max(.4,min(3.,(400000/int(v['active']))**.5))for k,v in ts.items()}
 mass={c:sum(weight[k]*int(v['active'])for k,v in ts.items()if v['cfg']==c)for c in ['LB','RA']}
 total=sum(int(v['active']) for v in ts.values());assert len(ts)==(137 if corpus=='bvi' else 32)
 lines=[]
 for q in ar:
  k=q['case'];key=q['first'];w=weight[k]*total/(2*mass[q['cfg']])
  lines.append(f"{key} {q['events']} {q['kept']} {w:.14g} ../packed/{g}/{k}/{key}.dat\n")
 src=meta/f'r1_{corpus}{g}.lst';put(src,''.join(lines))
 dest=root/'models'/f'{corpus}{g}.inl'
 if not dest.exists():
  metric=run([root/'bin/struct_train',g,src,dest],lab,f'{corpus}{g}',10)
  log('fitted',corpus,g,metric,sha(dest))
 put(dest.with_suffix('.json'),dict(manifest=sha(src),weight=sha(dest),binary=sha(root/'bin/struct_train')))
if __name__=='__main__':
 for g in (3,2,1):
  for label in ('legacy','bvi'):go(label,g)

from improve import *
for path in list((root/'models').glob('data*'))+list((root/'cache').glob('*/fields.dat')):cold(path)
for j in [3,4,5,11,12,13]:
 assert int((models/('n'+str(j))).read_text().split()[1])*926==(models/('data'+str(j))).stat().st_size
 special(j,2,'U',False)
 if j in [5,13]:
  from price import get,replay,report,series
  t=6 if j==5 else 5
  trials=[series(f'U{z}N{t}',t,1000+z*10+t,{j0:get(j0,'U',z)for j0 in banks[t]})for z in range(3)]
  report('U'+str(t),replay(trials,'U'+str(t),False,2))
  os.sync()

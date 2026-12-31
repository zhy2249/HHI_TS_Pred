from price_rd import *
self_test()
subprocess.run([R/'hrp',E,Q,'history,dev32,unseen32','splitH','.', '0','3','4','8','12','11'],env=dict(os.environ,OMP_NUM_THREADS='3'),check=True)
matrix(['history','dev32','unseen32'],'hParts',[(name,'splitH',m,0xd400+m)for name,m in [('H8-sp',3),('H8-CBF',4),('H8-last',8),('H8-res',12),('H8-noCBF',11)]])

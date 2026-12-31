from eight import *
s=(lab8/'allocate8.py').read_text()
z=s[:s.index('def fit():')]
z=z.replace('range(44)if h[j,j]>0 and(j%2==0','range(len(g))if h[j,j]>0 and(j>=44 or j%2==0').replace('np.eye(44)','np.eye(len(g))')
put(lab8/'max8.py',z)

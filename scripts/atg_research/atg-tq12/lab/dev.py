from bench import *
def eval0(i):
 rows=[]
 for p in ['B2','B','P4','P8','D']:
  tests=it.product([4,5,6],[8,10,12],[1],[0,16,64,256],[0])
  rows+=run(i,'first',p,tests)
 return summarize(rows)
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:rows=list(ex.map(eval0,range(4)))
 write('dev',sum(rows,[]))
 for k in ['B2','B','P4','P8','D']:
  for w in [8,10,12]:
   m=np.mean([[x['savePct']for x in q if x['pool']==k and x['W']==w]for q in rows],0)
   print(k,w,np.round(m.reshape(3,4).T,4))

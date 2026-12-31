from graph import *
banknames=['anchor','graph0_3','graph1_3','graph2_3','graph3_3','cold00_5','old00_5']
def group(i):
 t=np.stack([bank(i,0,name)for name in banknames],axis=1)
 return t
def warm(i):
 y=group(i)
 print('staged',i,len(y),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(6)as ex:list(ex.map(warm,ids('learn')+ids('select')))

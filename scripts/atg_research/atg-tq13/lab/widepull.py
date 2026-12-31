from dataset import *
def fetch(i):
 name=row(i)['case'];q=read(data/'inputs_q.csv')[i]
 u=P(os.environ['J'])/'wide'/name;t=js(u/'receipt.json')
 assert t['input']==q['stream']and t['cost']==sha(u/'costs.csv') and t['lam']==sha(u/'lam.txt')
 x=np.loadtxt(u/'costs.csv',delimiter=',',skiprows=1)
 a=x.astype('i8')
 original=a[:,11]<0;own=a[:,0]-1
 first=a[original];assert np.array_equal(own[original],np.arange(len(first)))
 assert len(first)==int(q['tu'])
 assert np.array_equal(first[:,2:4],np.load(data/f'epq{i}.npy')[:,4:6])
 bad=((a[:,10]%2 ^ a[:,10]//2)!=a[:,17]%2)
 print(i,len(a),np.sum(bad),np.unique(a[bad,19],return_counts=True))
 bf=np.round(x[:,14]*32768).astype('i8')
 assert np.max(abs(x[:,14]*32768-bf))<1e-5
 np.savez_compressed(data/f'wide{i}.npz',A=a[:,[0,1,4,5,6,7,10,11,12,13,16,17,18,19,20,21,22]].T.astype('i4'),lam=x[:,15],r=bf)
 return dict(i=i,case=name,total=bits(i),tu=len(first),prices=len(a),old=t['input'],price=t['cost'],lam=t['lam'],mismatch=bad.sum())
if __name__=='__main__':write('wide_inputs',[fetch(i) for i in range(4)],data)

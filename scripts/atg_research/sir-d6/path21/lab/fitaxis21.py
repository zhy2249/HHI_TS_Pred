from split21 import *
def axes():
 z=partition(meter('train'),'u',[1])
 assert z.shape==(20,30)
 p=work21/'signs.data'
 with p.open('wb')as f:f.write(z.astype('i1').tobytes());f.flush();os.fsync(f.fileno())
 save21('signs',[dict(group=i,count=int(K[i]),mask=sum(int(a>0)<<j for j,a in enumerate(z[i])),plus=int((z[i]>0).sum()))for i in range(20)])
 print(sha(p))
if __name__=='__main__':axes()

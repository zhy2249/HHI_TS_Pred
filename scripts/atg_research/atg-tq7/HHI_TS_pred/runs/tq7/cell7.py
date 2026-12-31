from slope7 import *
def data(k):
 a=np.load(cd(k)/'slopes.npy')
 r,s,l,h,c,d,e,g,i,u,b,sh,t,n,w,H,qp,last,Q,I,mt,nt,idx,fr=a.T
 S=b*2.**(-sh)
 N=w*H;X=(r%w)*(32//w)+(r//w)*(32//H)
 # Cell membership derived before re-synthesis. No access to neighbouring pixels.
 f={'S':h//2,'U':l==1,'L':i==0,'D':s==0,'A':s<3,'I':I,'G':g==1,'H':g>3,'M':mt>0,'T':nt>0,'C':n>=4,'N':N>=128,'R':n*6>N,'B':n*20>N,'O':n==1,'V':l>2,'Q':Q>=32,'P':Q<24,'Z':last>=16,'F':X>=16,'J':X>=32,'K':s*4>N,'W':last*4>=N,'X':last>=5,'Y':last*16>N,'E':r%w==0,'a':r//w==0,'j':s<6,'b':i<3,'c':i*2<n,'d':last>=2,'e':last*2>=N,'f':last==0,'g':fr==0}
 # Restoring in normalized DQ step units. Current slope and finite precision.
 W=100*N/1024/(.57*2**((Q+.25)/3)*rawinfo(k)['bits'])
 K=np.minimum(l,8)-1
 P=np.rint(S*l+1.e-8);P2=np.rint(S*(l+1)+1.e-8)
 tab=np.array([int(x)for x in re.findall(r'\d+', (A/'CommonLib/DepQuant.cpp').read_text().split('coeffShiftArray[64] = {')[1].split('}')[0])])
 P=np.floor(S*l+.5);P2=np.floor(S*(l+1)+.5)
 off=tab[np.minimum(63,l)];c0=np.where(l<64,((1024-off)*P+off*P2)//1024,P)
 assert np.all(c0==c),(k,np.mean(c0!=c))
 index=l<=8
 return [a[index]for a in [K,W,S,d,e,c,P,P2,off]],{label:v[index].astype('i4') for label,v in f.items()}
def key(x,tags):
 (l,*_),c=x;j=l.copy()
 for i,z in enumerate(tags):j+=c[z]<<(i+3)
 return j
def fit(x,tags,mix=.35,pseudo=.01):
 K,W,S,d,e,c,P,P2,off=x[0];j=key(x,tags);n=8<<len(tags)
 U=1024*(W*S*((1-mix)*d+mix*e))
 g=np.bincount(j,U,minlength=n)
 a=np.bincount(j,W*S**2,minlength=n)
 return np.clip(np.rint(g/(a+pseudo)),-250,250).astype('i4')
def evaluate(x,tags,v,cont=False):
 K,W,S,d,e,c,P,P2,off=x[0];j=key(x,tags)
 u=v[j] if not cont else 0
 r=np.floor((P*1024+(off+u)*(P2-P))/1024)-c
 return np.array([np.sum(W*(2*o-r)*r)for o in (d,e)])
def combine(data):
 return [np.hstack(z)for z in zip(*(x[0]for x in data))],{j:np.hstack([x[1][j]for x in data])for j in data[0][1]}
if __name__=='__main__':
 train=combine([data(k)for k in learn]);sel=[data(k)for k in dev7]
 rows=[]
 for tag in ['','S','SI','I','IL','ID','IDW','SL','SID','ISLD','SIDW','ISAG','SIAG','ISGW','ISDWQ','ISLWQ','ISLDW','ISLWQF','ISLWQJ','ISLAWJ','ISLAWQJ','ISWJ','ISDJ','IWJ','IJ','IW','IE','IY','IZ','IYJ','IC','IRS','IR','IRJ','IRJS','ISBRJ','IRJLD','ISDRQJ','ISXW','ISBD','IQLDW','IQLWJ','IWJQ','IQWJF']:
    for b in [.0,.4]:
        v=fit(train,tag,b)
        em=np.array([evaluate(i,tag,v)for i in sel])
        a=evaluate(train,tag,v)/len(learn)
        rows.append(dict(tag=tag,mix=b,n=len(v),train=a[0],post=a[1],est=em[:,0].mean(),final=em[:,1].mean(),**{k:m for k,m in zip(dev7,em[:,0])}))
 write('groups.csv',rows)
 for r in sorted(rows,key=lambda r:-r['est'])[:9]+rows[:4]:
    print(r['tag'],r['mix'],*[round(i,4)for i in list(r.values())[3:]],flush=True)

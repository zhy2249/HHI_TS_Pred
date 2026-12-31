from price import *
def scale(j,source,num=1,den=1):
 v=[get(j,p[0],int(p[1]))for p in source.split('+')]
 return dict(bank=j,tables=sum((k['tables']for k in v),[]),num=num,den=den*len(v),line=source)
def model(t,source,num=1,den=1):
 return {j:scale(j,source,num,den)for j in banks[t]}
def options(t):
 return [series('V'+str(i)+'N'+str(t),t,1400+i*10+t,model(t,s,n,d)) for i,(s,n,d)in enumerate([('T0+U0',1,1),('T0+U0',7,8),('T0+U0',9,8),('T0',7,8),('T0',9,8),('U0',7,8),('U0',9,8)])]
if __name__=='__main__':
 for t in map(int,sys.argv[1:]):
  name='V'+str(t)
  report(name,replay(options(t),name,False,2))
  os.sync()


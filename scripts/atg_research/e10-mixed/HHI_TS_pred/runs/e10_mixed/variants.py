from tables import *
def run(m,kind,outstem,pen,reg=16,it=2):
 assert kind in ('base','geo','dist','smooth')
 path='m'+str(m)
 if kind=='dist':
    x=P(path+'.base').read_text().splitlines();y=x[:1]+['9']+x[2:6]+x[13:18]+x[20:]
    put(f'd{m}.base','\n'.join(y)+'\n')
    put(f'd{m}.lst',P(path+'.lst').read_text())
    path='d'+str(m)
 dest=f'{outstem}{m}{kind}'
 with open(dest+'.log','w')as f:subprocess.run(['./fit',path,dest,str(reg),str(pen),str(it)],env=dict(env(),OMP_NUM_THREADS='3'),stdout=f,stderr=f,check=True)
 if kind=='dist':
    new=[]
    for row in P(dest+'.fit').read_text().splitlines():
        values=list(map(int,row.split()))
        if values[1]>=4:values[1]+=7
        new.append(' '.join(map(str,values)))
    put(dest+'.fit','\n'.join(new)+'\n')
 print(dest,P(dest+'.log').read_text(),flush=True)
if __name__=='__main__':
 for i in (1,3):
    run(i,'dist','pilot',6)
    run(i,'smooth','pilot',24,24)

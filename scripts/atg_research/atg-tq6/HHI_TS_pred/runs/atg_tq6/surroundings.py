from base6 import *
def cells2(k):
 x=f6(k);h=x['head'];idx=x['idx'];nm=x['q']!=0;z=nm*1
 w=x['w']*100/bits(k);D=x['d'].astype(float);E=x['e'].astype(float);H=w*D*D;G=w*E*D
 width=h[idx,3];height=h[idx,4];pos=np.arange(len(idx))-x['start'][idx];a=pos%width;b=pos//width
 raw=np.zeros_like(idx);mx=len(idx)-1
 disp=lambda dx,dy:((a+dx>=0)&(b+dy>=0)&(a+dx<width)&(b+dy<height))*z[np.clip(np.arange(mx+1)+dx+width*dy,0,mx)]
 right,down,left,up=disp(1,0),disp(0,1),disp(-1,0),disp(0,-1)
 ru,ld,rd,lu=disp(1,-1),disp(-1,1),disp(1,1),disp(-1,-1)
 s=left+up+right+down;diag=ru+ld+rd+lu
 fw=right+down+disp(2,0)+disp(0,2)+rd
 bw=left+up+disp(-2,0)+disp(0,-2)+lu
 j=x['j'];last=x['L'];count=h[idx,7];nn=nm.astype(int)
 scan=x['start'][idx]+x['columns'][:,6]
 assert np.all(j[scan]==np.arange(len(idx))-x['start'][idx])
 def tally(groups,m,weights=z):
    a=m*np.full_like(groups,1)
    return np.bincount(groups,weights)[groups].astype(int)
 gr=tally(x['start'][idx]+j//16,1)
 row=tally(x['start'][idx]+b,1);col=tally(x['start'][idx]+a,1)
 nxt=np.where(j+1<width*height,z[scan[np.minimum(mx,x['start'][idx]+j+1)]],0)
 prev=np.where(j>0,z[scan[np.maximum(0,x['start'][idx]+j-1)]],0)
 head=np.minimum(x['start'][idx]+j+1,x['start'][idx+1]-1)
 tail=(j>last)*1;lo=(a+b)<3
 base4=(x['start'][idx]+(a//4)*16+(b//4)*width*4)
 vc=tally(base4,1)
 intra=(h[idx,8]==1)
 f={
   'active':(vc!=0)*1,'count4':np.minimum(vc,5),'isNext':nxt+2*prev,'nbr':s,'near8':s+diag,
   'diag':diag,'prior':fw,'after':bw,'bilateral':np.minimum(fw,2)*3+np.minimum(bw,2),
   'axis':np.minimum(5,row+col),'cross':(row>0)*1+(col>0)*1,'enclose':((right+down)>0)*1+2*((left+up)>0),
   'scan16':np.minimum(gr,6),'local':np.minimum(left+up,2)*3+np.minimum(right+down,2),
   'pastlast':tail,'dist4':np.minimum(4,s+diag)+5*tail,'chain':np.minimum(4,s+diag)+5*lo,
   'knownM':np.minimum(x['M']+1,8),'cabac':(x['sraw']>=128)*1,
   'qx':np.minimum(4,np.abs(x['q'])),'mono':(s+diag)>0,'prefix':(j<=last)*1+(2*(vc!=0)),'dens':np.minimum(4,16*count//(width*height)),
   'edge':(a==0)*1+(b==0)*2,'crossdiag':(a+b<3)*1+(a+b<6),
   'uniform':z*0,'mixed':np.minimum(5,fw+bw),
   'joint':(x['sraw']>=128)*1+2*np.minimum(s+diag,4),'masked':(x['sraw']>=128)*1+2*(vc>0),
   'activeplus':np.minimum(3,s+diag)+(vc!=0)*4,
   'eff':np.minimum(3,s+diag)+4*(a+b>=4)+8*(np.abs(x['q'])>=2)
 }
 return f,H,G,z
if __name__=='__main__':
 analyze(cells2,dev,'sib')

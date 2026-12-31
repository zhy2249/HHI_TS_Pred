from play import *
def build():
 tab=idx(get('params'),'bank','order')
 rates=[tuple(map(int,x))for x in re.findall(r'\{(\d+),(\d+)\}',(lab/'E10Probability.h').read_text().split('oddsRatio[97] = {')[1].split('};')[0])]
 assert len(rates)==97
 b=[];k='LB_BQMall_s64_f32_q22'
 for tag,g,bank,target,task in [('Free',5,5,6,2),('Wide',4,50,5,1)]:
  n=g
  with (raw(k)/f'g{g}.dat').open('rb')as f:
   for j in itertools.count():
    v=f.read(8+width[g]);assert v
    if v[6]!=task or not v[7]&1:continue
    raw0=int.from_bytes(v[2:4],'little');ctx=int.from_bytes(v[:2],'little')%2048
    if raw0<70 or raw0>430:continue
    z=[]
    for r,o in enumerate(model(f'N{g}_final_{tag}')[3]):
     x=v[8+o[0]];val=o[7+x];a=tab[str(bank),str(r)]
     z.append(dict(name=key(g,'S'),case=k,row=j,c=ctx,t=task+1,raw=raw0,bank=bank,order=r,slot=o[0],field=a['address'],address=x,m=o[1+task],step=o[5],q=val,zero=o[6],contrib=(val-o[6])*o[5]*o[1+task]))
    val=sum(x['contrib']for x in z);pos=min(384,max(0,val+194))>>2
    if pos==48 or not z[target]['contrib']:continue
    a,d=rates[pos];xx=(2*raw0+1)*a;yy=(1023-2*raw0)*d
    y=512*xx//(xx+yy);assert y!=raw0
    print(g,j,ctx,raw0,'sum',val,pos,a,d,y,'field',z[target]['field'],z[target]['address'],z[target]['q'],z[target]['contrib'])
    b.extend([dict(**x,delta=val,odds=pos,num=a,den=d,prediction=y)for x in z]);break
 write(tables/'examples.csv',b)
if __name__=='__main__':build()

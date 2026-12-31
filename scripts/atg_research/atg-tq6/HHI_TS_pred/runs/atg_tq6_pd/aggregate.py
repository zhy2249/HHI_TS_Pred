from data import *
def dat(k,stem):
 return np.genfromtxt(here/'capture'/k/(stem+'.csv'),delimiter=',',names=True,dtype=None,encoding='utf-8')
def label(k):
 z=load(here/'capture'/k/'record.json')
 return dict(title=z['title'],start=z['ss'],frames=z['n'],qp=z['qp'],bits=z['bits'])
def agg(d,k):
 c=100./label(k)['bits']
 fields='X proj peakX uni ERR E peakE uniE plane ang full paid fine coarse dead'.split()
 row={q:float(d[q].sum())*c for q in fields}
 row['free']=np.maximum(d['paid'],0).sum()*c;row['after1']=(np.maximum(d['paid'],0).sum()-len(d))*c
 row['pos']=sum(d['paid']>1e-7);row['neg']=sum(d['paid']<-1e-7)
 row['share']=row['proj']/row['X']*100 if row['X']>0 else 0
 row['n']=len(d);row['atleast']=.005*label(k)['bits']/len(d)if len(d)else '-'
 return row
if __name__=='__main__':
 rs=[];units=[]
 for k in keys:
    u=dat(k,'cover');d=dat(k,'dirs');p=u[u['side']=='P']
    units.append(dict(**label(k),n=len(u),inter=len(p),pixels=sum(p['w']*p['h']),bi=p['bi'].sum(),valid=p['vis'].sum(),diff=p['diff'].sum(),same=sum(p['eqref']*p['diff']),dct=sum(p['base']*p['diff']),dcOnly=sum(p['diff']*(p['L']==0)),pairpix=sum(p['w']*p['h']*p['diff'])))
    for j in ['pair','mirror','tangent','back']:
        z=d[d['kind']==j]
        for group,t in [('all',z),('dct',z[z['base']==1]),('same',z[z['eqref']==1]),('distinct',z[z['eqref']==0]),('later',z[z['poc']>3]),('early',z[z['poc']<=3]),('onpair',z[z['diff']==1]),('large',z[(z['w']>=8)&(z['h']>=8)])]:
            a=agg(t,k)
            if (k in long and group in ('all','dct')or (k not in long and group=='all' and j=='pair')):print(k.split('_s')[0],j,group,len(t),' '.join('%.4f'%a[x]for x in 'share proj peakX uni E peakE ang full paid free after1 dead'.split()))
            rs.append(dict(**label(k),kind=j,scope=group,**a))
 write('cost.csv',rs);write('scope.csv',units)

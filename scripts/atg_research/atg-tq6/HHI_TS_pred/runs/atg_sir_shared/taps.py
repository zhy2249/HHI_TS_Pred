from prepare import *
def gather(k):
 records={};stat=collections.Counter();tot=collections.Counter();pop={};small=collections.Counter()
 for num,(q,b,pos,cc) in enumerate(blocks(k)):
    if q[12]or q[16]:continue
    p,x,y,w,h=q[:5];L=q[6]
    a=b[:,3].reshape(h,w);f=convert(a);u=8*f+(f>0)
    records[p,x,y]=(num,w,h,L,u)
 for name,size in [('sig',15),('rows',20)]:
    events=np.fromfile(wdir(k,3)/(name+'.bin'),'<i4').reshape(-1,size)
    if size==20:events=events[events[:,13]==1]
    for r in events:
        key=tuple(r[:3])
        if key not in records:continue
        n,w,h,L,u=records[key];j=int(r[6]);z=int(r[7]);y,x=divmod(z,w);m,o=map(int,r[-2:])
        if j==L:continue
        ident=(n,j)
        if ident in pop:
            assert pop[ident]==(z,8*m+o);continue
        pop[ident]=(z,8*m+o)
 index=collections.defaultdict(list)
 for (n,j),(z,m0) in sorted(pop.items()):index[n].append((j,z,m0))
 for n,w,h,L,u in records.values():
    cache={};union=set();ends=collections.defaultdict(set);locs=collections.defaultdict(set)
    old=-1;row={}
    for j,z,m0 in reversed(index[n]):
        y,x=divmod(z,w)
        offsets=[(x+1,y),(x,y+1),(x+2,y),(x+1,y+1),(x,y+2)]
        taps=[(a,b)for a,b in offsets if a<w and b<h]
        s=sum(int(u[b,a])for a,b in taps);assert s==m0,(n,j,z,s,m0)
        stat['queries']+=1;stat['logical']+=len(taps);stat['plain_add']+=max(0,len(taps)-1)
        if j%16<3:
            stat['near']+=len(taps);assert len(taps)==5
            ends[j//16].update(taps)
        union.update(taps);locs[j//16].update(taps)
        p1=sum(int(u[b,a])for a,b in offsets[:2]if a<w and b<h)
        N=sum(int(u[b,a])for a,b in offsets[2:4]if a<w and b<h)
        hit=(x+1,y) in cache and all(a<w and b<h for a,b in offsets[2:4])
        if j//16!=old:row={};old=j//16
        shorthit=(row.get(y%4,(-1,0))[0]==x+1 and x+2<w and y+1<h)
        assert shorthit==(hit and x%4!=3)
        packed=p1+(row[y%4][1] if shorthit else N)+(int(u[y+2,x]) if y+2<h else 0)
        assert packed==s and 0<=p1<=146 and (s>>3)==(m0>>3) and (s&7)==(m0&7)
        row[y%4]=(x,p1)
        if hit:
            assert N==cache[x+1,y];stat['hits']+=1;stat['rowhit']+=int(x%4!=3)
        assert p1+(cache[x+1,y]if hit else N)+(int(u[y+2,x])if y+2<h else 0)==s
        cache[x,y]=p1
    stat['union']+=len(union);stat['near_unique']+=sum(map(len,ends.values()));stat['group_unique']+=sum(map(len,locs.values()))
    ct=sum(len(x)for x in ends.values());tot['peakTU']=max(tot['peakTU'],len(union))
    if locs:tot['peakCG']=max(tot['peakCG'],max(map(len,locs.values())))
 r=next(x for x in csvread('roster.csv')if x['title']==lbl(k)['title']and int(x['qp'])==lbl(k)['qp'])
 assert stat['near']==int(r['prior'])and stat['near_unique']==int(r['unique'])
 return dict(**lbl(k),**stat,**tot)
if __name__=='__main__':
 with cf.ProcessPoolExecutor(3)as p:r=list(p.map(gather,dev+test))
 write('reuse.csv',r);print({k:sum(v[k]for v in r)for k in r[0]if k not in ['title','frames','qp','channel','start','peakTU','peakCG']})

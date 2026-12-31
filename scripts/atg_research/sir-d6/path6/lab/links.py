from six import *
def table(part):
 arr=[];out=[]
 anchors=read(root/'path5/tables/observed.csv')
 for row in anchors:
  if row['part']!=part:continue
  i=row['i'];m=co[i];assert m['part']==part and m['source']==row['src']
  main=root/'path5/work/nodes'/i.zfill(3)
  log=main/('read.log'if not row['updated_log']else'recapture.log')
  assert sha(log)==(row['updated_log']or row['log']) and sha(main/'node.data')==row['node']
  stamp={};n=0
  for line in log.read_text().splitlines():
   if not line.startswith('POC'):continue
   p,tid,ty,qp,r0,r1=re.search(r'POC\s+(\d+).*?TId:\s*(\d+).*?\(\s*([^,]+),.*?QP\s*(\d+).*?\[L0([^\]]*)\]\s*\[L1([^\]]*)\]',line).groups()
   p=int(p);tid=int(tid);qp=int(qp)
   cand=[]
   if 'I-SLICE' not in line:
    for r in re.sub(r'-?\d+c?\([^)]*\)',' ',r0+' '+r1).split():
     a=int(r.rstrip('c'))
     assert a in stamp and a!=p,(i,line,stamp,a)
     if stamp[a][1]<=tid and a not in cand:cand.append(a)
   score=lambda r:(abs(r-p),-stamp[r][1],r)
   cand.sort(key=score)
   if cand:
    front=cand.pop(0);other=next((r for r in cand if (r-p)*(front-p)<0),None)
    if other is None and cand:other=cand[0]
   else:front=other=None
   def info(k):return stamp[k]if k!=None else(-1,-1,-1)
   first,second=info(front)[0],info(other)[0]
   same=next((stamp[k][0] for k in sorted(([front]if front is not None else[])+cand,key=score) if stamp[k][1]==tid),-1)
   stamp[p]=(n,tid,qp)
   out.append(dict(i=i,cfg=m['cfg'],order=n,poc=p,level=tid,type=ty,qp=qp,first=first,second=second,same=same))
   n+=1
  assert n==int(m['frames'])
  arr.append(' '.join(str(y[k])for y in out[-n:] for k in ['poc','level','qp','first','second','same'])+'\n')
 export('links_'+part,out);put(wk/('links_'+part+'.txt'),''.join(a['i']+' '+s for a,s in zip([x for x in anchors if x['part']==part],arr,strict=True)))
 print(part,len(out),sum(r['first']>=0 for r in out),sum(r['second']>=0 for r in out))
if __name__=='__main__':
 for k in sys.argv[1:]:table(k)

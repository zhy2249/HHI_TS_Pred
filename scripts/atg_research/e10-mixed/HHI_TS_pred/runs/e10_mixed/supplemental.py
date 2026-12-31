from verifyset import *
from collections import defaultdict
def trainlog():
  recs=[];lab=[l.split()[2]for l in (R/'m1.lst').read_text().splitlines()]
  assert lab==[l.split()[2]for l in (R/'m3.lst').read_text().splitlines()]
  assert len(lab)==39
  rows_fit=Counter()
  for k,z in cases.items():
    role=z['role']if k in lab or z['role']=='test'else'incomplete_excluded'
    f=dict(role=role,case=k,seq=z['title'],config=z['cfg'],start=z['start'],frames=z['n'],qp=z['q'],ip=z['ip'],kind=z['kind'],sha256=z['digest'])
    if k in lab:
        for m in [1,3]:
            a=R/'tapes'/f'old{m}_Rank'/k
            q=load(a/'ok.json')
            assert q['input']==z['digest'] and q['trace']==(a/'trace.dat').stat().st_size
            f[f'trace{m}_bytes']=q['trace']
        if role=='fit':rows_fit[(z['cfg'])]+=z['n']
    else:f['trace1_bytes']=f['trace3_bytes']=''
    recs.append(f)
  assert rows_fit=={'LB':360,'RA':363}
  save('results/partition.csv',recs)
  print(Counter(x['role']for x in recs),rows_fit)
def behaviour():
 pairs=[]
 for k,z in cases.items():
    if z['role']!='test':continue
    loc=R/'verify/ref'/k
    frames=rows(loc/'frames.csv')
    for m in ['old1','prod1','old3','prod3']:
        tap=load(R/'tapes'/(m+'_Original')/k/'ok.json')
        header=tap['newbits']-tap['bits']+sum(tap['frames'])
        for label,sub in [('intra',lambda r:r['slice']=='I'),('inter',lambda r:r['slice']!='I'),('near',lambda r:r['slice']!='I'and int(r['tid'])>=4),('lowLayer',lambda r:r['slice']!='I'and int(r['tid'])<=3)]:
            if z['cfg']=='LB'and label in ('near','lowLayer'):continue
            group=[(r,tap['frames'][i])for i,r in enumerate(frames)if sub(r)]
            if not group:continue
            base=sum(int(r['bits'])for r,_ in group)
            savebits=sum(y for _,y in group)
            if m.endswith('1')and label=='intra':assert savebits==0
            pairs.append(dict(case=k,config=z['cfg'],method=m,qp=z['q'],segment=label,frames=len(group),current_frame_bits=base,vcl_saved=savebits,delta_pct=-100*savebits/base,total_header_bits=header))
 save('results/segments.csv',pairs)
 sums=[]
 for cfg in ('LB','RA'):
    for m in ['old1','prod1','old3','prod3']:
        for label in ('intra','inter','near','lowLayer'):
            q=[z for z in pairs if (z['config'],z['method'],z['segment'])==(cfg,m,label)]
            if not q:continue
            a=sum(r['current_frame_bits']for r in q);b=sum(r['vcl_saved']for r in q)
            sums.append(dict(config=cfg,method=m,segment=label,frames=sum(r['frames']for r in q),base=a,saved=b,delta_pct=-100*b/a))
 save('results/segments_total.csv',sums)
def external():
 q=rows('external/points.csv')
 for name in ('anchor_rate_kbps','anchor_psnr_y_db','anchor_psnr_u_db','anchor_psnr_v_db'):
    g=defaultdict(set)
    for v in q:g[v['key']].add(v[name])
    assert all(len(x)==1 for x in g.values())
 assert len(q)==180 and all(v['same']=='True'for v in q)
 stats=[]
 for cfg in ('lb','ra'):
    for i in range(1,4):
        data=[v for v in rows('external/qp.csv') if v['config']==cfg and int(v['group'])==i]
        for cl in ['all',*sorted(set(v['cl']for v in data))]:
            for qp in qps:
                s=[v for v in data if int(v['qp'])==qp and(cl=='all'or v['cl']==cl)]
                assert all(v['status']=='calculated'for v in s)
                stats.append(dict(group=i,config=cfg,cl=cl,qp=qp,n=len(s),**{k:st.mean(float(z[k])for z in s)for k in ledger.BD}))
 save('external/qp_avg.csv',stats)
if __name__=='__main__':
 for a in sys.argv[1:]:globals()[a]()

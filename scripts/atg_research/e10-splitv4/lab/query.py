from scope import *
live=(tables/'timing.csv').exists()
out=pub if live else report
desc={int(t['mode']):t for t in read('models')}
summ=ix(read('summary'),'cfg','candidate','reference')
tm=ix(read('timing'),'cfg','mode')if live else {}
def title(t):return prof(t) if isinstance(t,int)else t
def row(c,i,j=0):return summ[c,title(i),title(j)]
def bd(c,i,j=0,f='bd_611_pct'):return float(row(c,i,j)[f])
def wins(c,i,j=0):return int(row(c,i,j)['wins'])
def clk(c,i,f='ratio'):return float(tm[c,str(i)][f])if live else None
def pct(x,d=4):return '—'if x in ('',None)else ('{:+.'+str(d)+'f}%').format(float(x)).replace('-','−')
def tr(x):return '—'if x in ('',None)else f'{float(x):.2f}%'
def both(i,j=0):return [pct(bd(c,i,j))for c in cfgs]
def times(i,f='ratio'):return [tr(clk(c,i,f))for c in cfgs]
def amount(v):return f'{int(v):,}'
def md(h,x):
 assert all(len(t)==len(h)for t in x)
 return '\n'.join('| '+' | '.join(map(str,t))+' |' for t in [h,['---']+['---:']*(len(h)-1),*x])
def getnums():
 costs=read('costs');r=ix(costs,'case','mode','kind');resources=[];stages=[];zones=[];q0=read('sources_work')
 group=cc.defaultdict(list)
 for u in q0:
  if u['kind']=='0':group[u['cfg'],int(u['mode'])].append(u)
 for c in cfgs:
  ks=[k for k,v in cat.items()if v['config']==c]
  def add(i,j,f):return sum(float(r[k,str(i),str(j)][f])for k in ks)
  allbins=int(add(0,0,'reg_total'));sf=int(add(0,0,'regular'))
  for i in modes:
   m=desc[i];v=dict(cfg=c,mode=i,method=prof(i))
   for j in range(4):
    u=int(add(i,j,'regular'));a=add(0,j,'range_cost');b=add(i,j,'range_cost')
    diff=a-b;con=int(add(i,j,'tests'));read0=int(add(i,j,'score_reads'))
    active=int(add(i,j,'active'));changed=int(add(i,j,'change'))
    if j and base(i)<2:assert not active and not changed
    mx=max(int(r[k,str(i),str(j)]['max_checks'])for k in ks)
    if kind(i)!=5 or j: assert con==6*read0
    if j==0:
     hist=0 if not(mask(i)&2)else allbins
     pack=dict(**v,sf=sf,all_reg=allbins,sf_share_pct=100*sf/allbins,checks_per_sf=con/sf,reads_per_sf=read0/sf,peak_checks=mx,checks_per_reg=con/allbins,reads_per_reg=read0/allbins,history_updates=hist,edge_events=sf if mask(i)&1 else 0,sf_saved_bits=diff)
     resources.append(pack)
    stages.append(dict(**v,axis=j,target=axes[j],regular=u,active=active,changed=changed,reference_cost=a,cost=b,saving=diff,delta_pct=-100*diff/a,checks=con,peak_checks=mx,score_reads=read0))
   for flag,allow in [('temporal',True),('local',False)]:
    seg=[t for t in group[c,i]if bool(int(t['active_mask'])&8)==allow]
    bins=sum(int(t['bins'])for t in seg)
    tot=sum(float(t['cur_bits'])for t in seg)
    saving=tot-sum(float(t['trial_bits'])for t in seg)
    zones.append(dict(**v,part=flag,bins=bins,sf=sf,coverage_pct=bins*100/sf,ref=tot,saved=saving,saved_per_bin=saving/bins,local_pct=-100*saving/tot))
   assert abs(zones[-1]['saved']+zones[-2]['saved']-resources[-1]['sf_saved_bits'])<1.e-4
 for fn,z in [('resources',resources),('stages',stages),('zones',zones)]:write(tables/(fn+'.csv'),z)
def profile():
 flat=[];all0=[];pairs=[];survey=[]
 for i in modes:
  m=desc[i];d=m.copy()
  for c in cfgs:
   b=base(i);k=kind(i);p=mask(i)
   control=600+b*10 if b and k!=6 else 0
   q=row(c,i);id0=modegroup(k,b,0)
   r=dict(**m,cfg=c,bd=q['bd_611_pct'],Y=q['bd_y_pct'],U=q['bd_u_pct'],V=q['bd_v_pct'],Johnny=q['Johnny'],BQMall=q['BQMall'],wins=q['wins'],worst_rate=q['worst'],header_free=q['header_free'],on_background=bd(c,i,id0) if p and id0 in modes else '',on_previous=bd(c,i,control)if control else'',vs_G3=bd(c,i,'R0_G3_N1')if b>=2 else'',time=clk(c,i),peak=clk(c,i,'peak'))
   flat.append(r);d.update({c+'_'+f:r[f]for f in ('bd','Y','U','V','on_background','on_previous','vs_G3','time','peak','wins')})
   if k==2:
    h=i-100;a=i+100;big=i+200;cond=a in modes;w=big in modes
    pairs.append(dict(cfg=c,background=sets[b],extra=name(p),mode8=h,mode4=i,bd8=bd(c,h),bd4=bd(c,i),bd4fix=bd(c,a) if cond else'',bd4w=bd(c,big)if w else'',equal=bd(c,i,h),wins=wins(c,i,h),vs8_BQMall=bd(c,i,h,'BQMall'),vs8_Johnny=bd(c,i,h,'Johnny'),loss_at_22=bd(c,a,h)if cond else'',extra_tables=bd(c,i,a)if cond else'',raw_equal=bd(c,big,h)if w else'',from38to44=bd(c,big,i)if w else'',time8=clk(c,h),time4=clk(c,i),time4fix=clk(c,a)if live and cond else'',time4w=clk(c,big)if live and w else'',time_ratio=100*clk(c,i)/clk(c,h)if live else''))
  all0.append(d)
 for v in cfgs:
  for b in [*sets,'all']:
   a=[q for q in pairs if q['cfg']==v and(b=='all'or q['background']==b)]
   for s in ('equal','loss_at_22','extra_tables','raw_equal','from38to44'):
    ar=[t[s]for t in a if t[s]!='']
    if not ar:continue
    survey.append(dict(cfg=v,background=b,contrast=s,count=len(ar),wins=sum(x<0 for x in ar),draws=sum(x==0 for x in ar),median=stats.median(ar),mean=stats.mean(ar),low=min(ar),high=max(ar)))
 for fn,a in [('display',flat),('overview',all0),('widths',pairs),('width_summary',survey)]:write(tables/(fn+'.csv'),a)
def resources():
 r=[];src=read('samples')+read('test_trace')
 for c in ['LB','RA','all']:
  for role0 in ['fit','dev','train','test']:
   a=[q for q in src if (q['role']==role0 or role0=='train'and q['role']!='test') and (q['cfg']==c or c=='all')]
   r.append(dict(cfg=c,role=role0,contents=len(set(q['case'][:2]if role0!='test'else q['seq']for q in a)),streams=len(a),**{h:sum(int(q[h])for q in a)for h in ['frames','total','split','kept','ref_available','history','residual']}))
 write(tables/'data.csv',r)
if __name__=='__main__':getnums();profile();resources()


from registry import *
live=(tables/'timing.csv').is_file()
out=pub if live else report
modes=list(range(1,51))
models0=ix(read('models'),'mode')
ss={z:ix(read(z+'summary'),'cfg','candidate','reference')for z in ('','hold_','extra_')}
cpus=ix(read('timing'),'cfg','mode')if live else {}
def label(x):return x if isinstance(x,str)else name(x)
def row(c,i,j=0,z=''):return ss[z][c,label(actual(i) if isinstance(i,int)else i),label(actual(j)if isinstance(j,int)else j)]
def bd(c,i,j=0,z='',f='bd_611_pct'):return float(row(c,i,j,z)[f])
def clk(c,i,f='ratio'):return float(cpus[c,str(i)][f])if live else None
def amount(v):return f'{int(v):,}'
def pct(x,d=4):return '—'if x in ('',None)else ('{:+.'+str(d)+'f}%').format(float(x)).replace('-','−')
def tr(x):return '—'if x in ('',None)else f'{float(x):.2f}%'
def both(i,j=0,z=''):return [pct(bd(c,i,j,z))for c in cfgs]
def times(i,f='ratio'):return [tr(clk(c,i,f))for c in cfgs]
def md(h,x):
 assert all(len(t)==len(h)for t in x)
 return '\n'.join('| '+' | '.join(map(str,t))+' |' for t in [h,['---']+['---:']*(len(h)-1),*x])
pairs=[(2,1,'历史拟合流程'),(3,2,'固定结构换 BVI'),(3,1,'原结构 BVI 对 M1'),(4,3,'新求解器与新采样'),(5,4,'固定旧地址引入教师'),(6,5,'原字段内重选地址'),(9,6,'开放字段'),(8,7,'教师引导组表'),(9,8,'教师参与权值'),(10,9,'权值纯教师'),(11,9,'同地址改对称四位'),(12,9,'同地址改八位'),(13,9,'拆开后三种语法'),(14,9,'重选六次地址位'),(15,14,'压缩不同判断数'),(16,9,'去参考标签字段'),(17,9,'去邻块频带字段'),(18,9,'去历史字段'),(19,9,'去额外概率字段'),(21,20,'权值改真值'),(22,20,'同地址改八位'),(23,20,'同地址对称四位'),(24,20,'拆开后三种语法'),(25,20,'去参考残差类别'),(26,20,'只留非时域字段'),(32,21,'固定地址只换权重'),(34,21,'混合计费权重'),(36,21,'总码量倒数加权'),(37,20,'平方根加权及软目标'),(38,21,'平方根加权及真值'),(38,37,'平方根加权后改真值'),(49,1,'只换首个头'),(50,1,'只换共享头'),(38,1,'主候选对旧权值'),(38,3,'主候选对同源重训'),(45,1,'备选对旧权值'),(38,45,'主候选对备选'),(38,'V4_427','主候选对 V4 的 427')]
def summarise():
 binary=ix(read('binaries'),'method')
 a=[];b=[];checks=[];history=[]
 for c in cfgs:
  for i in modes:
   h=models0[str(i),];t=row(c,i);m=name(i)
   b0=lambda j:bd(c,i,j) if j!=i else 0.
   a.append(dict(cfg=c,mode=i,method=m,**{k:t[k]for k in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct','BQMall','Johnny','wins','worst','header_free')},vs_M1=b0(1),vs_R1=b0(3),vs_V4=b0('V4_427'),wins_M1=row(c,i,1)['wins']if i!=1 else'',model=h['model_B'],score_bytes=binary[m,]['scorer_text'],time=clk(c,i),original=clk(c,i,'vs_m1'),peak=clk(c,i,'peak')))
  for i,j,k in pairs:
   q=row(c,i,j)
   b.append(dict(cfg=c,change=k,mode=i,ref=j,method=name(i),baseline=label(j),**{x:q[x]for x in ['bd_611_pct','BQMall','Johnny','wins','bd_y_pct','bd_u_pct','bd_v_pct']},time_ratio=100*clk(c,i)/clk(c,j)if live and isinstance(j,int)else''))
  for i in [1,3,21,38,45]:
   for z in ('','hold_','extra_'):
    q=row(c,i,0,z)
    checks.append(dict(cfg=c,mode=i,method=name(i),set={'':'main','hold_':'hold','extra_':'old_fit'}[z],**{k:q[k]for k in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')},vs_M1=bd(c,i,1,z)if i!=1 else 0.,vs_R1=bd(c,i,3,z)if i!=3 else 0.,wins_M1=row(c,i,1,z)['wins']if i!=1 else'',wins_R1=row(c,i,3,z)['wins']if i!=3 else''))
  for i in [1,3,21,38,45]:
   combined=[q for q in checks if q['cfg']==c and q['mode']==i and q['set']!='old_fit']
   assert len(combined)==2
   history.append(dict(cfg=c,mode=i,method=name(i),titles='BQMall Johnny '+('BasketballDrill FourPeople'if c=='LB'else'RaceHorsesC BlowingBubbles'),**{k:stats.mean(float(t[k])for t in combined)for k in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct','vs_M1','vs_R1')},wins_M1=sum(int(q['wins_M1'])for q in combined)if i!=1 else'',wins_R1=sum(int(q['wins_R1'])for q in combined)if i!=3 else''))
 for f,v in [('display',a),('contrasts',b),('validation',checks),('combined',history)]:write(tables/(f+'.csv'),v)
 curves=read('curves')+read('hold_curves')
 omit=[]
 for c in cfgs:
  for i in [21,38,45]:
   for j in [1,3]:
    v=[q for q in curves if q['cfg']==c and q['candidate']==name(i)and q['reference']==name(j)]
    assert len(set(t['title']for t in v))==len(v)==4
    for x in v:
     rem=[q for q in v if q['title']!=x['title']]
     omit.append(dict(cfg=c,candidate=name(i),reference=name(j),omitted=x['title'],**{k:stats.mean(float(q[k])for q in rem)for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']},wins=sum(int(q['wins'])for q in rem)))
 write(tables/'omit.csv',omit)
def resources():
 totals=[]
 for g in [0,1]:
  for c in cfgs+['all']:
   for part in ['fit','dev','train']:
    a=[q for q in read('shards')if int(q['bank'])==g and (c=='all'or q['cfg']==c)and(part=='train'or part==q['role'])]
    totals.append(dict(bank=g,cfg=c,part=part,files=len(a),titles=len(set(q['case'][:2]for q in a)),frames=sum(int(bvi[q['case']]['frames'])for q in a),events=sum(int(q['total'])for q in a),kept=sum(int(q['n'])for q in a)))
 write(tables/'data.csv',totals)
 s=read('reweight');res0=[]
 for c in cfgs:
  for qp in (22,27,32,37):
   r=[q for q in s if q['cfg']==c]
   z=[q for q in r if int(bvi[q['case']]['qp'])==qp]
   a={}
   for key in ['weight','cost','clip','blend']:
    def mean(v):return sum(float(x['n'])*float(x[key])for x in v)
    a[key]=100*mean(z)/mean(r)
   res0.append(dict(cfg=c,qp=qp,streams=len(z)//2,**a))
 write(tables/'weight_share.csv',res0)
if __name__=='__main__':summarise();resources()

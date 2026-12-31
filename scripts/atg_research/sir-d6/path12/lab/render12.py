from twelve import *
def fmt(q,n=5):return f"{float(q):.{n}f}".replace('-','−')
def find(q,**kw):
 r,=[v for v in tab12(q)if all(v[k]==str(x)for k,x in kw.items())]
 return r
def grid(columns,rows):
 h=columns.split()
 def line(x):
  assert len(x)==len(h)
  return '| '+' | '.join(map(str,x))+' |'
 return '\n'.join([line(h),line([':---']+['---:']*(len(h)-1)),*map(line,rows)])
def curve(l,s,ref='Current',k='bd_611_pct'):return fmt(find('bd_summary',label=l,scope=s,ref=ref)[k])
def col(q,**kw):return [fmt(find(q,cfg=c,**kw)['bits'])for c in ('LB','RA')]
def report12():
 text='\n\n'.join((lab12/(k+'12.md')).read_text().strip()for k in ('intro','theory','end')).replace('；','。').replace('只有两个统计都充分时才可能得到非零行偏移','方向上没有过去的有效配对时不计算该方向的偏移')
 def put1(key,x):
  nonlocal text
  tag='@'+key+'@';assert text.count(tag)==1; text=text.replace(tag,x)
 mem={r['label']:int(r['fixed'])for r in tab12('memory')}
 def cpu(k):
  q=[v for v in tab12('time_summary')if v['cfg']=='all'and v['label']==k]
  return fmt(q[0]['timepct'],2)+'%'if q else '未同测'
 put1('MAIN',grid('方案 LB七片 LB四片C LB三片E RA四片C 解码时间 固定B',[[k]+[curve(k,c)for c in ['LB7','LBC','LBE','RAC']]+[cpu(k),f'{mem[k]:,}' if k in mem else '未同计']for k in ['567','A4','Pulse4','Pulse8','Axis4','Axis8']]))
 put1('CACHE',grid('方向 网格B 状态B LB节省 RA节省',[[d,2*(1<<int(b)),find('lag_comp',cfg='LB',k=k,b=b)['size']]+[fmt(find('lag_comp',cfg=c,k=k,b=b)['gain'])for c in ('LB','RA')]for k,d in enumerate([4,6,12])for b in (8,9,14)]))
 put1('BVI',grid('方案 配置 对Current 对567 对Pulse4 对Pulse8 胜匹配基准点数',[[r['label'],r['cfg']]+[fmt(r[t])for t in ('total','vs567','vsPulse4','vsPulse8')]+[str(find('fee_total',sample='bvi',label=r['label'],cfg=r['cfg'])['win'])+'/'+r['n']]for r in tab12('bvi_charges')if r['label'].startswith('Axis')]))
 put1('PAID',grid('候选 参考 配置 区外 区内 首帧 后续 名义 文件',[[r['label'],r['ref'],r['cfg']]+[fmt(r[k])for k in ('outside','inside','first','later','gain','file')]for r in tab12('fee_total')if r['sample']=='ctc']))
 put1('LOAD',grid('候选 配置 直传符号 转入比例 每事件探测 每符号命中',[[r['label'],r['cfg'],r['raw'],fmt(r['activation'],2)+'%',fmt(r['reads'],3),fmt(r['hits'],3)]for r in tab12('load')if r['sample']=='ctc']))
 r=sorted([x for x in tab12('bd')if x['label']=='Axis8'and x['ref']=='Current'],key=lambda x:(x['cfg'],x['seq']))
 put1('BYSEQ',grid('配置 序列 Pulse8对Current Axis4对Current Axis8对Current Axis8对Pulse8',[[v['cfg'],v['seq']]+[fmt(find('bd',cfg=v['cfg'],seq=v['seq'],label=k,ref=j)['bd_611_pct'])for k,j in [('Pulse8','Current'),('Axis4','Current'),('Axis8','Current'),('Axis8','Pulse8')]]for v in r]))
 put1('DETAIL',grid('候选 范围 Y U V 6∶1∶1',[[k,c]+[curve(k,c,'Current',t)for t in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')]for k in ('Axis4','Axis8')for c in ('LB7','LBC','LBE','RAC')]))
 speed=[x for x in tab12('time_points')if x['label']=='Axis8']
 put1('SPEED',grid('配置 序列 QP 567 Pulse8 Axis4 Axis8',[[v['cfg'],v['seq'],v['qp']]+[fmt(find('time_points',cid=v['cid'],label=k)['timepct'],2)+'%'for k in ['567','Pulse8','Axis4','Axis8']]for v in speed]))
 put1('VALUE',grid('配置 方案 单位额外时间 单位固定存储',[[v['cfg'],v['label'],fmt(v['value_time'],2),fmt(v['value_fixed'],2)]for v in tab12('value567')]))
 assert not re.search(r'@[A-Z]+@',text)
 put(pub12/'SIR-D6-12.md',text.strip()+'\n')
 print(len(text))
if __name__=='__main__':report12()


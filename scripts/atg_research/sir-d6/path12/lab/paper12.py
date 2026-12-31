from port12 import *
def make():
 z=(lab10/'paper10.py').read_text()
 start=z[:z.index(' intro=')];mid=z[z.index(' def put1('):z.index(" put1('BENDS'")]
 end=z[z.index(' r=sorted('):];end=end[:end.index(" put1('TASKS'")]+end[end.index(' speed=['):];end=end[:end.index(' sites=[')]+end[end.index(' assert not re.search'):]
 template=(start+''' text='\\n\\n'.join((lab12/(k+'12.md')).read_text().strip()for k in ('intro','theory','end')).replace('；','。').replace('只有两个统计都充分时才可能得到非零行偏移','方向上没有过去的有效配对时不计算该方向的偏移')
'''+mid+end).replace('from ten import','from twelve import').replace('report10','report12').replace('tab10(','tab12(').replace('pub10/','pub12/').replace('SIR-D6-10','SIR-D6-12')
 template=template.replace('Scale4','Axis4').replace('Scale8','Axis8').replace('Flow4','Pulse4').replace('Flow8','Pulse8')
 additions=""" put1('CACHE',grid('方向 网格B 状态B LB节省 RA节省',[[d,2*(1<<int(b)),find('lag_comp',cfg='LB',k=k,b=b)['size']]+[fmt(find('lag_comp',cfg=c,k=k,b=b)['gain'])for c in ('LB','RA')]for k,d in enumerate([4,6,12])for b in (8,9,14)]))
 put1('BVI',grid('方案 配置 对Current 对567 对Pulse4 对Pulse8 胜匹配基准点数',[[r['label'],r['cfg']]+[fmt(r[t])for t in ('total','vs567','vsPulse4','vsPulse8')]+[str(find('fee_total',sample='bvi',label=r['label'],cfg=r['cfg'])['win'])+'/'+r['n']]for r in tab12('bvi_charges')if r['label'].startswith('Axis')]))
 put1('PAID',grid('候选 参考 配置 区外 区内 首帧 后续 名义 文件',[[r['label'],r['ref'],r['cfg']]+[fmt(r[k])for k in ('outside','inside','first','later','gain','file')]for r in tab12('fee_total')if r['sample']=='ctc']))
 put1('LOAD',grid('候选 配置 直传符号 转入比例 每事件探测 每符号命中',[[r['label'],r['cfg'],r['raw'],fmt(r['activation'],2)+'%',fmt(r['reads'],3),fmt(r['hits'],3)]for r in tab12('load')if r['sample']=='ctc']))
"""
 template=template.replace(' r=sorted(',additions+' r=sorted(')
 put(lab12/'render12.py',template)
if __name__=='__main__':make()


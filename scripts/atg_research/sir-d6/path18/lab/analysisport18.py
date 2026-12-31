from gateport18 import *
def adv(s):
 return names(shift(s)).replace('tab17(','tab18(').replace('save17(','save18(').replace('pub17/','pub18/').replace('work17/','work18/').replace('tab16(','tab17(').replace('path16/tables/','path17/tables/').replace('matrix17.json','matrix18.json')
def gen():
 s=adv(src('report17.py')).replace("('n','active','paths','published','frames')","('n','active','paths','frames')")
 s=pop(s,' obj={',' sizes=',""" obj={v['label']:v for v in tab18('verified_select')}
""")
 s=pop(s,"  m=int(card[k]","  assert b['fixed']", """  q=card[k];n=int(q['nbytes'])
  state=6099;control=int(q['gate']);mean_array=int(q['center'])
  drop=2724*(1-mean_array)
  assert int(q['fixed'])==14306+n+control+108+272+637+796
  assert q['hash']==sha(work18/(k+'.bin'))
  trace.append(dict(label=k,clocks=2,rows=47,width=16,cycle=4 if k=='Wave18'else 8,controller=control,prev_controller=1692,online=state,prev_online=state,bank=0,prev_bank=0,center=2724*mean_array,prev_center=2724,saved=drop,object=int(obj[k]['object'])))
  b.update(label=k,weights=n+control+108,other_history=int(b['other_history'])-drop,fixed=int(q['fixed']),object_extra=int(obj[k]['object']))
""")
 s=s.replace("work16/'Read16Pair17'","work17/'Read17Pair17'")
 # Relative to the Pair17 implementation, not a new survey of old builds.
 s=s.replace("  assert b['fixed']==sum", "  assert b['fixed']==sum")
 put(lab18/'report18.py',s)
 s=adv(src('verify17.py')).replace('seal17','seal18').replace('rd17','rd18').replace('report17','report18').replace(',cost17','')
 s=pop(s,'def guards():','def bvi():',"""def guards():
 assert sha(dist/'frozen.json')=='fe4df16ef7492a141fd977744511b7809e3bc1426fac9f0f0b95677d4d805eb3'
 seal18.seal()
 assert not ({u['source']for u in take('panel')}&{u['source']for u in co.values()})
 assert len(take('bd'))==275 and len(take('qp'))==1100
 assert len(take('paths'))==275 and set(v['i']for v in take('paths'))=={i for i,v in co.items()if v['part']=='select'}
 assert len(take('precheck'))==24
 print('fit and development separation, hashes and lookup forms OK')
""")
 s=s.replace("==31","==34").replace('take=tab17;dist=pub17;tb=tb17','take=tab18;dist=pub18;tb=tb18')
 put(lab18/'verify18.py',s)
 v=adv(src('book17.py')).replace('style17','style18')
 v=pop(v," page('分层稳定性'"," page('顺序敏感性'",''' page('参数组成','直接读取的整数布局','inputlen 包含输入索引。directions 含方向和八个控制权重。固定合计计入继承的基表、在线参数和辅助数据。','方案 候选编号 更新模式 保留均值 向量字节 输入 读出 读出索引 更新 其余方向 条件 节点 反馈方向 在线参数 固定合计','name #variant #speed #center #nbytes #inputlen #directions #lookup #updates #rest #codebook #lift #motion #gate #fixed',take('cards'))
 page('误差分解','实际码量与名义费用','相对 Pair17，正数代表多节省。BVI 逐片源、CTC 逐片分别等权。','集合 方案 配置 片源 点数 名义 首帧 其余 旁路 常规 载荷 文件 胜点','sample label cfg #clips #n %gain %first %later %ep %reg %payload %file #win',take('fee_total'))
 page('历史对照','D4 等历史模型的名义对照','正为节省，仅为概率费用。D4 同窗记录，不能等同短窗 BD-rate。','配置 片源 567 D4 A4 Sum512 Pair17 Wave18 Byte18 Swift18','cfg #clips %567 %D4 %A4 %Sum512 %Pair17 %Wave18 %Byte18 %Swift18',take('capacity'))
 for name,tag in [('输入向量','first'),('整行共享','updates'),('逐维表示','second'),('合并代价','third'),('方向与校准','absorption'),('原模型校准','exactread'),('未来误差','gradtest'),('逐次优化','iterated'),('整数化','paths')]:
  data=take(tag+'_avg')
  if tag=='first':data=[v for v in data if v['key'].startswith('I')or v['key']=='ref']
  page(name,'BVI 开发片源上的'+name,'25 个点，按片源等权。单位为 Current 完整比特的百分点，正数为比 Pair17 多付出的码量。','方案 配置 片源 点数 名义 载荷 首帧 其余 旁路 常规 最低损失 最高损失','key cfg #clips #n %loss %byte %first %later %ep %regular %low %high',data,1)
''')
 put(lab18/'book18.py',v)
 put(lab18/'style18.py',src('style17.py').replace('from seventeen import r17','from eighteen import r18').replace('SIR-D6-17','SIR-D6-18'))
if __name__=='__main__':gen()

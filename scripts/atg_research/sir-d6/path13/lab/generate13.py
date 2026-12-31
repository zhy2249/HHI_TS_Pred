from port13 import *
def gen():
 s=names(new(src('verify12.py')))
 s=s[s.index('def bvi():'):s.index('def bvi():',s.index('def bvi():')+1)]
 s=s.replace('path11/tables/','path12/tables/').replace('matrix12','matrix13').replace('rd12','rd13').replace("len(take('negative'))==17","len(take('negative'))==19").replace('guards();mathchecks();bvi();ctc();measure12.run(False)','guards();bvi();ctc();fees13.run(False)').replace('audit12','audit13')
 put(lab13/'verify13.py','''from thirteen import *
import seal13,rd13,fees13,audit13
take=tab13;dist=pub13;tb=tb13
def guards():
 assert sha(pub13/'frozen.json')=='68dd6c0d919abf06143623a558632c251f259cd35ef833ee059eedc3db44c13c'
 seal13.freeze()
 assert not ({u['source'] for u in take('panel')}&{u['source'] for u in co.values()})
 assert len(take('bound'))==225
 for part in ['train','select']:
  seen={v['i']:v for v in tab12('verified_'+part)if v['label']=='Axis8'}
  for v in take('probe_'+part):
   assert v['digest']==seen[v['i']]['inner']and int(v['n'])==int(co[v['i']]['regular'])
 for tag in ['ctc','check']:
  v=take('sites_'+tag);assert len(v)==(132 if tag=='ctc'else 105)
  for r in v:
   assert 0<=int(r['changed'])<=int(r['regular'])<=int(r['n'])
 for j in [3,13]:
  z=(work13/f'atom{j}.dat').read_bytes()
  i=0 if j==3 else 518
  assert len(z)==3410+i and not any(z[i+1362:i+1370])
 print('input split, projected rows and code lengths OK')
''' + s)
 z=names(new(src('book12.py'))).replace('style12','style13')
 s=z[:z.index(" page('配置差异'")]
 s=s[:s.index(" page('高容量对照'")]+s[s.index(" page('敏感性'"):]
 s+="""
 page('名义容量','相同短窗名义概率码长节省','均以 Current 为分母。D4 仅有这一口径。','配置 片数 点数 567 A4 D4 Axis8 PrismS PrismH','cfg #clips #n %567 %A4 %D4 %Axis8 %PrismS %PrismH',take('capacity'))
 page('实际增量','相对 Axis8 的新增贡献','正值代表节省的百分点。首帧和前16次分别属于不同拆分。','集合 配置 方案 点数 名义 首帧 后续 前16次 其余 载荷 文件 节省点 平局','sample cfg label #n %gain %first %later %first16 %rest %payload %file #win #ties',take('fee_total'))
 page('逐点增量','首帧贡献与冷启动贡献','以 Current 码量为分母，BVI 计 SEI，CTC 不计。正数表示相对 Axis8 节省。','集合 片名 配置 QP 方案 名义 首帧 后续 前16次 其余 载荷 文件 节省比特','sample seq cfg #qp label %gain %first %later %first16 %rest %payload %file #delta',take('fee_points'))
 page('任务分解','按常规语法角色的增量','按真实事件计费，正数为对 Axis8 多省的百分点。','集合 配置 方案 角色 增量','sample cfg label #role %nominal',take('channel'))
 page('更新覆盖','常规事件的共享访问','touched 计入非零原型。PrismH 的状态也覆盖零原型。','集合 配置 方案 全事件 常规 非零原型 变化行 常规占比 非零比 改行率','sample cfg label #n #regular #touched #changed %share %coverage %move',take('load'))
 page('开发对照','结构和共享容量对照','四片开发集的实际整数概率行名义费用，正为有利。模式 0 无状态，1 首值，2 单时钟。','编号 模式 原型 配置 点数 固定B 动态B 平均增量 最差片 正向点','id mode #centers cfg #n #fixed #extra %score %low #pos',take('bound_summary'))
 page('度量聚类','按上下文的局部二阶收益估计','0 表示只有语法共享项。1362 表示无聚类。拟合与开发片源分离。','编号 家族 组数 配置 点数 一阶 曲率 二阶增量','key flavor #groups cfg #n %num %cost %gain',take('lloyd'))
 page('时钟对照','任务共享的多时钟模型','开发集，名义概率费用。storage 为实验对象的历史字段，包含预留位。','编号 模型 正则 配置 点数 历史B 线性化行 光滑值 最差片','id name ~reg cfg #n #storage %exact %smooth %low',take('test_score'))
 page('顺序敏感性','逐轮配对与逐次剔除','分母为 Axis8 的同核时间。每行逐次剔除一轮。','片名 配置 QP 版本 比例 均次中位 最低单轮 最高单轮 剔除最低 剔除最高','seq cfg #qp label %ratio %median_ratio %min_ratio %max_ratio %min_loo %max_loo',take('sensitivity'))
"""
 s+=z[z.index(' cc.save()'):]
 put(lab13/'book13.py',s)
 put(lab13/'style13.py',src('style12.py').replace('from twelve import r12','from thirteen import r13').replace('SIR-D6-12','SIR-D6-13'))
if __name__=='__main__':gen()

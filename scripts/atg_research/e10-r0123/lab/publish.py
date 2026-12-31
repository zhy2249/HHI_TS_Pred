from dashboard import *
data=d/'results/atg_e10_mixed/er1'
docs0=d/'atg_e10_mixed'
categories=[
('实验身份与范围','catalog overview programs changes size'),
('训练来源与采样','bvi_sources roles archived fixed_training struct_banks capture open_training'),
('开放结构选择','features field_use banks selection screen open_validation'),
('效率与直接对照','points summary curves qp qp_mean bridge'),
('实现成本与目标语法','resources complexity targets'),
('计时与波动','timing clock_points rounds jitter'),
('整数重放和解码核验','audit native reject recon small_image small_checks')]
def links(items):
 return ' · '.join('['+n+']('+n+'.csv)'for n in items.split())
def add(dest,at,obj):
 f=d/dest;src=f.read_text()
 if obj in src:return
 assert src.count(at)==1, (dest,src.count(at))
 i=src.index(at);put(f,src[:i]+obj+'\n\n'+src[i:])
def storefile(f,buf):
 assert '/home/'not in buf and '/mnt/'not in buf
 if f.exists():assert f.read_text()==buf,f
 else:put(f,buf)
def publish():
 assert out==pub
 keys=[k for h,u in categories for k in u.split()]
 assert len(set(keys))==len(keys)
 data.mkdir(exist_ok=True,parents=True)
 for fn in ('method','results'):
  storefile(docs0/('er1_'+fn+'.md'),(report/(fn+'.md')).read_text())
 for key in keys:
  f=(meta if key=='catalog'else tables)/(key+'.csv')
  recs=rows(f)
  assert recs and all(None not in q and None not in q.values()for q in recs),key
  storefile(data/f.name,f.read_text())
 cols=['bd_'+t+'_pct'for t in ('y','u','v','611')]
 def block(items):
  return md(['模型','配置','Y','U','V','6∶1∶1','解码时间比'],[[model,c,*[fmt(val(c,model,'Current',f)) for f in cols],pr(clock(c,model))]for model in items for c in cfgs])
 chosen=[fixed(3),retrain(3,0),old(3,7),retrain(3,7),op('R2'),op('NT'),op('R3')]
 table=block(chosen)
 scope='2026-12-26　BQMall、Johnny，各配置两片等权。重训练 Current，LB_HIGH 从 64 起 32 帧，RA_HIGH 分别从 256 和 64 起 33 帧，QP 22、27、32、37。新增 93 个版本各 16 个候选点，完整整数重放与普通解码逐帧核验。附前轮 6 个版本的 96 点，共 1,584 点，834 组分配置直接对照。无补点。裁剪复编码不计入 BD-rate，无正式全帧。'
 info=['# ER1　固定表与开放预测的短窗对照数据',scope,'[方法与脚本需求交接](../../../atg_e10_mixed/er1_method.md) · [实测分析](../../../atg_e10_mixed/er1_results.md) · [前轮五项重构](../nx/README.md) · [前轮划分](../n1/README.md)','## 主要模型直接对 Current',table,'## 其他组的完整父版直接对 Current',block([fixed(g,0,z)for g in gs for z in full_names0 if fixed(g,0,z)not in chosen]),'## 各任务独立对 Current',block([op(z,t)for t in tasks for z in ('R2','NT','R3')]),'## 数据索引']
 info.extend(h+'　'+links(u)for h,u in categories)
 info+=[
 '## 读取方式',
 '先查 overview 的 method，再用 points、timing 的同一 method 查询实测点和解码结果。case 连接输入清单与执行记录。R0 为原始组，H 为相同结构历史从零拟合，R1 为相同结构 BVI-DVC 从零拟合。G1、G2、G3 依次对应 VRM-L、W1、J3-Add。PRE 为历史重放结果，未重新计时。R2、NT、R3 分别为开放、移除新增时域依赖、缩小预算的模型。',
 '任务 0 保留原范围，1～6 对应划分、跳过、残差标志、末位置、幅值与合并。7 为同一条时间线上开六项，覆盖 9 个语法族。无 R2、NT、R3 的完整 20 族。Slim_six 使用 R3_six 码流和精简发布程序，fallback 和 off 分别为研究程序回退和宏 0 编译版本。',
 'points 中 bits、rate 为被测总位数、kb/s，ref_bits、ref_rate 为对应 Current 总位数、kb/s，排除校验 SEI。重建一致，双方 Y、U、V 共用同一 dB 值。summary 的 candidate 对 reference 直接计算，负值为有利。curves 按片记录，qp 的 delta_pct 是单点实际码率变化，BD 列为只替换该 QP 后的四点结果。header_free 仅去掉实验身份成本。',
 'timing 和 clock_points 分别为分配置和逐点解码时间比，100% 等于独立原始 Current。各点取非预热进程 CPU 秒数中位数，同一配置八点求和后相除。主要版本四轮，辅助两轮。H 的单项和合开仅复核解码，未做交替计时。rounds 为分轮结果，jitter 为 Current 归一化波动。无计时的行保持空白。complexity 和 targets 的逻辑判断数来自整数路径，不能替代整机时间。',
 'recon 为 10 位完整重建文件散列抽查，native 为 RaceHorsesC 128×128 裁剪的原生核验。完整逐次解码记录及重算程序仅保存在本地交付包，原视频、模型权值、码流和执行程序均未上传。']
 storefile(data/'README.md','\n\n'.join(info)+'\n')
 for f in (data/'README.md',docs0/'er1_method.md',docs0/'er1_results.md'):
  for target in re.findall(r'\]\(([^)]+)\)',f.read_text()):
   assert (f.parent/target.split('#')[0]).exists(),(f,target)
 add('README.md','- 2026-12-26 · [NX-R1 五任务','- 2026-12-26 · [ER1 原表复训、开放输入与精简模型](atg_e10_mixed/er1_results.md) · [方法](atg_e10_mixed/er1_method.md) · [数据](results/atg_e10_mixed/er1/README.md)')
 add('atg_e10_mixed/README.md','2026-12-26 · [NX-R1 合并','2026-12-26 · [ER1 原三组复训与六项联合建模](er1_results.md) · [方法及交接](er1_method.md) · [数据](../results/atg_e10_mixed/er1/README.md)')
 add('results/README.md','- [NX-R1 五任务','- [ER1 固定表与开放模型 99 个版本](atg_e10_mixed/er1/README.md) · [逐点](atg_e10_mixed/er1/points.csv)')
 add('results/atg_e10_mixed/README.md','2026-12-26 · [NX-R1 五项','2026-12-26 · [ER1 固定结构复训、开放预测与精简](er1/README.md)')
 add('TS_Predictor_Experiment_Log.md','## 2026-12-26 · NX-R1','## 2026-12-26 · ER1 三组复训和六项联合对照\n\n[方法](atg_e10_mixed/er1_method.md) · [分析](atg_e10_mixed/er1_results.md) · [数据](results/atg_e10_mixed/er1/README.md)。先复现三组权值，分别用历史样本、独立 BVI-DVC 重训，再开放输入和容量、去掉新增时域依赖、重训精简候选。训练按子目标逐进程运行。R2 同范围优于组 3，R3 在划分与合并损失较多。交替解码共 3,904 次，固定路径与裁剪复编码分开。未进行正式全帧。')
 add('TS_Predictor_Results_Ledger.md','## 2026-12-26 · NX-R1','## 2026-12-26 · ER1 固定表与开放预算\n\n'+scope+'\n\n[数据索引](results/atg_e10_mixed/er1/README.md) · [完整对照](results/atg_e10_mixed/er1/summary.csv) · [逐片](results/atg_e10_mixed/er1/curves.csv) · [逐点](results/atg_e10_mixed/er1/points.csv) · [按 QP 替换](results/atg_e10_mixed/er1/qp.csv) · [计时](results/atg_e10_mixed/er1/timing.csv)\n\n以下均对 Current，完整组 3 与六项范围分别列示。\n\n'+table)
 allowed=[data/(key+'.csv')for key in keys]+[data/'README.md',docs0/'er1_method.md',docs0/'er1_results.md']+[d/k for k in ('README.md','atg_e10_mixed/README.md','results/README.md','results/atg_e10_mixed/README.md','TS_Predictor_Experiment_Log.md','TS_Predictor_Results_Ledger.md')]
 names0=sorted(f.relative_to(d.parent.parent).as_posix() for f in allowed)
 put(meta/'docs.json',names0)
 log('md/csv',len(names0))
if __name__=='__main__':publish()

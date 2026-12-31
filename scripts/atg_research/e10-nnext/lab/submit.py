from unify import *
import subprocess
rr=d/'results/atg_e10_mixed/nl1'
doc=d/'atg_e10_mixed'
anchor='f03b75087d5d6a9fd46bcc9bd49085fc55678a6f'
def prevtext(path):return subprocess.check_output(['git','-C',str(m),'show',anchor+':'+str(path.relative_to(m))]).decode()
def register():
 rbase=combined('all_six');ret=[]
 for path in (rr,doc):path.mkdir(exist_ok=True,parents=True)
 def save(path,s):
  path.write_text(s.rstrip()+'\n');ret.append(path)
 for k in ['catalog','register','all_six','historical_check','overview','acceptance','branch','margins','direct','points','curves','size','work','timing','clock_points','heads','integer_audit','native','iterations','off','g3_model','validation','results','input_cases','by_content','training']:
  f=export/(k+'.csv');g=rr/f.name;shutil.copyfile(f,g);ret.append(g)
 main=(folder/'Report.md').read_text().replace('N6 的独立节码幅度最大。N2 在 LB 次之，新 N4 在 RA 的幅度最大。','本轮新增总版中，LB 以 N6 的独立节码幅度最大，N2 次之。RA 以新 N4 的节码幅度最大。')
 (folder/'Report.md').write_text(main)
 briefing='''## 本轮交接单

1. 本地系列 E10_NL1 与 E10_NL4，原始复现实验已经完成。工程包与源码仅本地交付，提交限文档和数据。
2. 版本号、模式和身份以 catalog.csv 为准。NL1 的四个总版使用 663、263、563、363，NL4 为 463。宏分别为 JVET_BJUT_ATG_NL1 和 JVET_BJUT_ATG_NL4，0 回退。当前统一索引为 register.csv。
3. 主基线为原重训练 Current。对照为 ER1 的 R0 组 3，同族单开。只接受相同输入与配置指纹。
4. LB_HIGH 和 RA_HIGH，BQMall、Johnny，四个 QP，步长 1。起点及帧数按 input_cases.csv。每方法 16 点，主线 288 版，补充 70 版。本单不要求提交服务器或正式全帧。
5. 采用普通 DecoderApp、EncoderApp、DecoderAnalyserApp。计时关闭统计，保留逐帧 MD5。只按固定决策重放口径比码率。需要正式原生编码时另行冻结范围。
6. 逐组回传四点数据、分量与 6∶1∶1、直接对子集与同族、实际时间及状态。未计时项不得填入 100%。
7. 目前只需查已有材料，不申请额外运行。欲另批测试以用户确认的范围为准。
'''
 (folder/'Handoff.md').write_text(briefing)
 save(doc/'nl1_results.md',main.replace('\n\n2026-12-27','\n\n[编号与模式](../results/atg_e10_mixed/nl1/catalog.csv) · [685 版索引](../results/atg_e10_mixed/nl1/register.csv) · [数据及复核](../results/atg_e10_mixed/nl1/README.md)\n\n2026-12-27',1)+'\n'+briefing)
 intro='''# N 系列查表消融结果明细

[实验与结论](../../../atg_e10_mixed/nl1_results.md) · [统一编号](../../../atg_e10_mixed/n_experiment_numbers.md) · [旧五轮清单](../recent_ablations/README.md)

| 用途 | 数据及单位 |
|---|---|
| 身份 | [358 版选组模式](catalog.csv)、[685 版总索引](register.csv)、[主窗配置指纹](input_cases.csv)、[BVI-DVC 样本](training.csv) |
| 验收 | [六族选用总版](all_six.csv)、[前轮原版](historical_check.csv)、[新增五个总版](acceptance.csv)、[逐片检查](by_content.csv) |
| 分支与组合 | [单开及去一](branch.csv)、[条件增量](margins.csv)、[358 版汇总](overview.csv)、[预筛对照](iterations.csv) |
| 曲线 | [逐 QP 计费位、码率和 Y/U/V](points.csv)、[逐片主对照曲线](curves.csv)、[主配置分量](results.csv)、[有向比较](direct.csv) |
| 资源 | [计时汇总](timing.csv)、[计时逐点](clock_points.csv)、[每头拟合](heads.csv)、[查表次数](work.csv)、[各版模型](size.csv)、[组三同族原表](g3_model.csv) |
| 核验 | [整流复原和逆解](integer_audit.csv)、[原生短窗](native.csv)、[主线宏 0](off.csv)、[复算](validation.csv) |

NL1 使用模式码 100×任务号加局部编号，NL4 的任务号为 4。模式区间限各工程登记的合法值。局部 0 为公共基点，1～63 为六来源非空子集，各位值见 branch.csv 的来源单开顺序。63 是全开。71 起为冻结语法开关。所有语法段均打开时复用 63。N5 的第 3 级和第 4～7 级共用最后的预测头。

points 表以 id 与 case 为键。Current 的 16 条原始参考在两批间共用，五个同族 G3 参照另有 80 点，新增候选有 5,728 点。原始固定决策重放沿用相同重建 PSNR，rate 与 ref_rate 单位为 kbit/s。curves 和 direct 的 id 为候选，ref 与 base 分别定位直接参考。no_header 用于诊断扣除新增 SPS 信令的变化。BD-rate 和时间均按百分数存储。timing 用 batch_id 区分两批各自计时的 Current，空白表示未测。

读取 branch 表时，alone 表示单开对 Current，add 为完全版对去一，remove 为去一对完全版。margins 表在来源集合为空时以公共基点作参考，在语法集合为空时以 Current 作参考。汇总口径不得相加。每轮保留完全版与子实验的独立身份，固定模型为独立部署的逻辑表字节数。时间是实际通用程序 CPU 比，C/E 两片按片等权的码率结果与时间采用不同统计方式。

六族总表的 N1 由前五轮资料核对，N4 原始 V2 的 LB 回退留在 historical_check。NL4 的新 N4 与旧 FOC 不是同一输入字典。2026-12-27 本地核验，无正式全帧或服务器结果。
'''
 save(rr/'README.md',intro)
 save(doc/'n_experiment_numbers.md',prevtext(doc/'n_experiment_numbers.md').split('## 后续 N2、N3、N5、N6')[0].replace('# N 系列完全实验和子实验编号','# N 系列完全实验和子实验编号\n\n**现行清单**　[六族 685 版](../results/atg_e10_mixed/nl1/register.csv) · [当前选用总版与组三](../results/atg_e10_mixed/nl1/all_six.csv) · [新增消融](nl1_results.md)\n\n## 截至 N1-V6 的前五轮记录',1).replace('**当前主推的两项都是子实验。**','**前五轮优先保留的两项都是子实验。**').replace('## 全部完全实验','## 前五轮完全实验')+'''## NL1 与 NL4 新增编号

| 任务 | 完全实验 | 单开 | 部分联合 | 删项 | 基点 |
|---|---|---|---|---|---|
| N6 | N6-全01 | 单01～09 | 合01～50 | 减01～09 | 对01 |
| N2 | N2-全01 | 单01～09 | 合01～50 | 减01～09 | 对01 |
| N5 | N5-全01 | 单01～10 | 合01～56 | 减01～10 | 对01 |
| N3 | N3-全01 | 单01～09 | 合01～50 | 减01～09 | 对01 |
| N4 补充 | N4-全03 | 单11～19 | 合41～90 | 减11～19 | 对03 |

前四项使用 NL1，N4 补充使用 NL4。每行各项须加对应的任务前缀。前四项单01～06、减01～06 为来源分支，其后为冻结语法分支。N4 补充从单11、减11 开始，旧版身份未改。请按 [逐项配对表](../results/atg_e10_mixed/nl1/branch.csv) 选择参考，避免按相同序号推断配对关系。现有全部 685 条记录含控制和高容量对照，不代表 685 种独立提案。
''')
 mainpaths=[(d/'README.md','[六族查表总版与后续消融](atg_e10_mixed/nl1_results.md) · [685 条记录](results/atg_e10_mixed/nl1/register.csv)','- [N 系列完全实验'),(doc/'README.md','[六族总版验收、分支与复杂度](nl1_results.md) · [358 条新增实验](../results/atg_e10_mixed/nl1/README.md)','[N 系列实验编号'),(d/'results/README.md','[N 系列 358 项查表消融与六族结果](atg_e10_mixed/nl1/README.md)','- [近五轮'),(rr.parent/'README.md','[NL1、NL4 消融及六族验收](nl1/README.md)','2026-12-27 · [近五轮')]
 for q,item,where in mainpaths:
  orig=prevtext(q);assert where in orig
  save(q,orig.replace(where,('- 'if where.startswith('- ')else'')+'2026-12-27 · '+item+'\n\n'+where,1))
 q=d/'TS_Predictor_Results_Ledger.md'
 text=prevtext(q)
 ar=['## 2026-12-27 · NL1 与 NL4 族级查表消融','','NL1 四族 288 版，NL4 末位置补充 70 版。LB_HIGH 各 32 帧、RA_HIGH 各 33 帧，BQMall 和 Johnny 四点等权。固定决策整数重放，5,728 个候选点齐全。各版原生抽查两配置三帧前缀。另有原生裁剪验证及部分版本整窗计时。无全帧，未补点。','','| 版本 | 配置 | 参考 | Y | U | V | 6∶1∶1 |','|---|---|---|---:|---:|---:|---:|']
 for r in combined('results'):
  if '全'in r['id']:ar.append('| '+' | '.join([r['id'],r['cfg'],'Current',*[f"{float(r[m]):.4f}%" for m in metrics]])+' |')
 ar+=['','[本次结果目录](results/atg_e10_mixed/nl1/README.md) · [分量及逐片结果](results/atg_e10_mixed/nl1/results.csv) · [逐 QP 数据](results/atg_e10_mixed/nl1/points.csv) · [原组三同族比较](results/atg_e10_mixed/nl1/acceptance.csv)','','']
 at='## 2026-12-27 · 近五轮';assert at in text;save(q,text.replace(at,'\n'.join(ar)+at,1))
 put(root/'work/allow','\n'.join(str(q.relative_to(m))for q in sorted(ret))+'\n')
 print(len(ret),'files',sum(q.stat().st_size for q in rr.glob('*')))
if __name__=='__main__':register()


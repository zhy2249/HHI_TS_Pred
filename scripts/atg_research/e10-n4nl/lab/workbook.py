from aggregate import *
import cells as cx
from cells import sheet,pct,impact
def num(x):return int(x)
def key(x):return x,5
def cpu(v):return pct(v,15)
def fmt(v):return f'{float(v):+.4f}%' if v!='' else '—'
def book():
 cx.styles.append(cx.sty(0,9,165,'right'));cx.style=cx.style.replace('numFmts count="1"','numFmts count="2"').replace('</numFmts>','<numFmt numFmtId="165" formatCode="0.00%"/></numFmts>').replace('cellXfs count="15"','cellXfs count="16"').replace('</cellXfs>',cx.styles[-1]+'</cellXfs>')
 o=load('overview');branches=load('branch');tbl=load('acceptance')
 sheet('总版验收','四项查表总版与原组三同族比较','LB_HIGH 与 RA_HIGH 分开，BQMall 和 Johnny 等权。前两列 BD 均对重训练 Current。直接 BD 为新总版对同语法范围的 J3-Add-M1，负值节码。胜点按单个 QP 的实际计费位比较。',['版本','配置','目标','新总版 BD','组三 BD','直接 BD','通过','赢组三 /8','新解码','组三解码','查表总数','固定 B','BQMall 对组三','Johnny 对组三'],[[key(q['id']),q['cfg'],q['syntax'],impact(q['new_bd']),impact(q['old_bd']),impact(q['direct']),'通过' if q['check']=='pass'else'未过',num(q['wins']),cpu(q['native_time']),cpu(q['group3_time']),num(q['tables']),num(q['model_B']),*[pct(summ[full(int(q['task'][1])),parent(int(q['task'][1])),q['cfg']][s])for s in ('BQMall','Johnny')]]for q in tbl],[17,11,31,15,14,14,11,13,14,14,12,13,17,17],2,36)
 sheet('阅读说明','范围与归因','只对后续 N6、N2、N5、N3 做族级消融。未将不同族叠加，未对单项另行选优。以下数字对应同一研发窗口，不作正式全帧结论。',['问题','选表','判读要点'],[[key(a),b,c]for a,b,c in [
 ('怎么读编号','总版验收、版本与宏','全为总版，单为单开，合为部分联合，减为去一，对为公共基点。清单号与工程的模式码分列。每项语法的全开与来源全开复用一条记录。'),
 ('哪类语法节省最多','语法单开与去一','语法面只在选定语法上启用冻结的总模型，其余位置使用 Current。打开一项与关闭一项采用直接四点曲线，计费含头部。'),
 ('哪些信息值得保留','来源单开与去一','固定总版地址结构和表数。用 BVI-DVC 对允许字段投影并回拟表值。公共上下文、原概率和预测头保留。不能推断每个子项独立训练时的上限。'),
 ('方向与交互','条件增量、直接比较','单开相对 Current。最后加入是总版对删除版，负值表示有增益。删项是删除版对全开，正值表示删掉有损失。配置内两条片名等权。'),
 ('复杂度','解码时间、运算与存储','时间单位为原始 Current 的 CPU 比，普通解码，主总版与组三各四轮，13 个语法单项两轮。未计时项为横线。研究实现包含公共采集路径，不能解释为独立精简版成本。'),
 ('基线和范围','配置结果、主窗逐点','四点 QP 22、27、32、37。LB 64 起 32 帧，RA 起点 256 / 64、33 帧、IP 64 / 32。Johnny RA 是附加条件。先逐片 Y/U/V 积分再作 6∶1∶1。'),
 ('独立性','总版筛选','BVI-DVC 29 片源、137 条流。测试片名不在拟合数据中。已据主窗表现决定是否扩充总模型，属于开发结果。保留未通过的模型。'),
 ('验证证据','原生验证','主表固定决策重放。288 版均实际解码 LB / RA 各三帧前缀，计时版本还完整解码主窗。只有四个总版在 128×128 裁剪片上原生复编码。'),
 ('恢复方法','版本与宏','在 TypeDef.h 设置 JVET_BJUT_ATG_NL1。0 为 Current，默认 663。编译时使用模式码。各组身份仅对本轮生效。安装和复算见随附文档。')
 ]],[27,30,103],1,48)
 for scope in ['语法','来源']:
  sheet(scope+'单开与去一',scope+'对照    /    独立贡献与条件增量',('仅改变哪些语法调用总版。' if scope=='语法'else'同一总版结构下对剩余地址重新估值。不同任务的来源字母含义以本表为准。')+'“最后加入”负值表示在其余分支存在时仍可节码。单开计时仅覆盖语法面。',['任务','单开编号','分支含义','LB 单开','RA 单开','LB 最后加入','RA 最后加入','删除版编号','LB 删项','RA 删项','LB 有利组合','RA 有利组合','LB 解码','RA 解码','完全版'],[[r['task'],key(r['solo']),r['meaning'],*[impact(r[c+'_'+s])for s in ('alone','add')for c in cfgs],r['without'],pct(r['LB_remove']),pct(r['RA_remove']),*[r[c+'_wins']+'/'+r[c+'_pairs']for c in cfgs],*[cpu(r[c+'_time'])for c in cfgs],r['full']]for r in branches if r['scope']==scope],[10,16,32,14,14,16,16,16,14,14,15,15,14,14,16],2,34)
 sheet('全部288版','按任务、层级与输入范围筛选','主指标按配置分别报告。直接比较对象和同族组三分开。标签图、像素、运动列为本实现实际启用的采集路径，复合观测可能共用采样。',['编号','任务','层面','类型','启用','LB 对 Current','RA 对 Current','LB 对组三','RA 对组三','直接参考','LB 对参考','RA 对参考','LB 解码','RA 解码','总表数','最大表数','模型 B','参考像素','参考图标签','运动场','模式码','SPS','分支说明'],[[key(r['id']),r['family'],r['scope'],r['kind'],r['on'],*[impact(r[c+'_'+s])for s in ('bd','g3')for c in cfgs],r['ref'],impact(r['LB_ref']),impact(r['RA_ref']),cpu(r['LB_time']),cpu(r['RA_time']),*[num(r[s])for s in ['tables','max_tables','bytes','pixels','labels','motion','mode']],r['sps'],r['meaning']]for r in o],[17,10,10,14,21,17,17,15,15,16,14,14,13,13,11,12,11,12,13,12,10,13,56],1,39)
 sheet('版本与宏','源代码选择与恢复','工程默认模式 663。来源 0～63 使用六个分支位，语法面 71～76 或 71～84。括号外的数字使用十进制，SPS 显示实际十六进制身份。',['编号','模式码','SPS','层级','层面','分支','作用范围','对应总版','直接参照','原键'],[[key(r['id']),num(r['mode']),r['SPS'],r['role'],r['part'],r['model'],r['scope'],r['full'],r['ref'],r['run']]for r in load('catalog')],[17,12,14,14,12,31,57,17,17,14],1,39)
 sheet('配置结果','576 条配置结果','两片分量及 6∶1∶1 直接对 Current。胜点是各配置 8 个输入点中计费比特数较低的点数。',['编号','配置','加权 BD','Y','U','V','BQMall','Johnny','胜点','对组三','对全开','解码','最坏解码'],[[key(r['id']),r['cfg'],impact(r['bd_611_pct']),*[pct(r[k])for k in metrics[:3]+['BQMall','Johnny']],num(r['wins']),impact(r['vs_G3']),pct(r['vs_full']),cpu(r['time']),cpu(r['peak'])]for r in load('results')],[17,10,14,14,14,14,15,15,10,14,14,14,15],1)
 sheet('直接比较','原始四点的直接比较','同族组三使用 G3-N 编号。无头 BD 仅作诊断，去除的是新增 SPS 信令。主结果已计入所有本轮必要信令。',['候选','参考','配置','加权 BD','Y','U','V','BQMall','Johnny','胜点','无头 BD'],[[key(r['id']),r['base'],r['cfg'],impact(r['bd_611_pct']),*[pct(r[k])for k in metrics[:3]+['BQMall','Johnny']],num(r['wins']),pct(r['no_header'])]for r in load('direct')],[17,17,10,15,14,14,14,15,15,10,16],2,24)
 sheet('条件增量','在各可用组合上加入一个分支','相同输入集合直接积分。信息来源从无附加来源开始时，参考为公共基点。语法范围从空集合开始时，参考为 Current。',['任务','层面','新增分支','配置','加入后','加入前','直接 BD'],[[r['task'],r['scope'],r['branch'],r['cfg'],key(r['after']),r['before'],impact(r['direct'])]for r in load('margins')],[13,14,37,13,20,20,18],2,24)
 sheet('主窗逐点','4,608 个候选点与 80 个参照点','固定决策，原始点两端的 PSNR 相同。bits 为计费范围，文件字节含其他 NAL。参考与实验码流身份均可在 CSV 对照。',['编号','配置','片名','QP','起点','帧数','计费 bit','Current bit','相对码率','kbit/s','Current kbit/s','Y dB','U dB','V dB','信令 bit','文件 B','SPS'],[[key(r['id']),r['cfg'],r['title'],num(r['qp']),num(r['start']),num(r['frames']),num(r['bits']),num(r['ref_bits']),impact(r['delta_pct']),*[round(float(r[k]),5)for k in ['rate','ref_rate','y','u','v']],num(r['header']),num(r['file_bytes']),r['code']]for r in load('points')],[17,11,18,9,9,9,14,15,14,16,16,12,12,12,13,12,13],1,24)
 sheet('解码时间','同核交替的完整主窗 CPU 比','每点先取多轮 CPU 时间中位数，每配置将 8 个点的中位数求和后作比。轮低高为该配置按轮次可见范围。每个进程的峰值单列。',['版本','配置','轮次','解码比','最差点','原始时间 s','参考时间 s','轮低','轮高','BQMall','Johnny','峰值 KiB','最坏点名'],[[key(r['id']),r['cfg'],num(r['rounds']),cpu(r['ratio']),cpu(r['peak']),round(float(r['time']),5),round(float(r['ref']),5),*[cpu(r[v]) for v in ('low','high','BQMall','Johnny')],num(r['peak_kib']),r['worst']]for r in load('timing')],[16,12,10,14,14,16,16,13,13,14,14,15,32],1)
 sheet('运算与存储','总版逐目标位开销','每张表 6 个独立比较、64 项有符号八位权值。每个目标常规位只调用对应预测头。固定 B 只计该模型，未计代码、动态状态和图。',['任务','配置','全常规位','目标位','覆盖率','平均查表 /目标位','平均查表 /常规位','最多表/位','平均判断 /目标位','平均判断 /常规位','最多判断','固定 B'],[[key(r['task']),r['cfg'],num(r['regular']),num(r['events']),pct(r['coverage']),*[round(float(r[k]),3)for k in ['avg_target','avg_regular','peak','tests_target','tests_regular','tests_peak']],num(next(q['model_B']for q in tbl if q['task']==r['task']))]for r in load('work')],[12,11,16,16,12,18,18,16,17,17,15,15],1,34)
 sheet('原生验证','四个总版的原生复编码','128×128 RaceHorsesC 裁剪，QP37。LB 5 帧，RA 41 帧。核对编码器及独立解码器重建与 Current 一致。仅作功能验证。',['任务','模式码','配置','帧数','QP','身份','计费 bit','参考 bit','分析器','CRA','重建对照','原生编码 CPU 秒'],[[key('N'+q['task']),num(q['profile']),q['cfg'],num(q['frames']),num(q['qp']),q['identity'],num(q['bits']),num(q['ref_bits']),q['analyser'],q['cra'],'通过'if q['reference']==q['recon']else'异常',round(float(q['cpu']),3)]for q in load('native')],[14,13,12,10,10,14,15,15,14,14,16,19],1)
 sheet('总版筛选','研发窗探索记录','包括未通过的临时版本。保留最终 N6 V0、N2 T0、N5 P0、N3 T0。没有依据片名、QP 或配置分派模型。筛选结果不能充当独立验证。',['批次','模型','参考','配置','加权 BD','Y','U','V','BQMall','Johnny','胜点'],[[r['batch'],key(r['method']),r['ref'],r['cfg'],impact(r[metrics[-1]]),*[pct(r[v])for v in metrics[:3]+['BQMall','Johnny']],num(r['wins'])]for r in load('iterations')],[13,16,21,12,15,15,15,15,15,15,10],1)
 cx.save()
if __name__=='__main__':book()


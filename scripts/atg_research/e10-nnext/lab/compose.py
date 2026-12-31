from unify import *
import workbook as wb
from cells import sheet
from workbook import key,impact,pct,cpu
def prepare():
 wb.load=combined
 wb.summ=uniq(combined('direct'),'method','ref','cfg')
 wb.cx.F=folder/'N1-N6.xlsx'
 orig=wb.sheet
 def sheet2(name,title,note,headers,rows,widths,lock=1,height=26):
  if name=='总版验收':
   title='新增五个总版  /  原组三 J3-Add-M1 同族比较'
   for x in rows:x.append('NL4' if x[0][0].startswith('N4-')else'NL1')
   headers.append('工程');widths.append(12)
  if name=='阅读说明':
   note='NL1 先做 N6、N2、N5、N3，NL4 补 N4 非时域总版。共 358 个新版本。沿用 N1-V6 和旧 N4，685 个编号均有来源。按配置和任务单独引用。'
   rows[6][2]='主表固定原始决策整数回放。358 版各解 LB / RA 三帧前缀。计时版本另完整解码主窗，总版又在 128×128 裁剪片上做原生复编码。'
   rows[-1][2]='NL1 用 JVET_BJUT_ATG_NL1，默认 663。NL4 用 JVET_BJUT_ATG_NL4，默认 463。两套源码分开使用，0 回退。N1 及旧 N4 查总索引。'
   rows.append([key('总版门槛'),'按配置分别比较','同一任务的完全版对 Current 的 BD 不高于组三对应版本，还需直接对组三不为正。未要求每条片名和每个 QP 都赢。'])
  if name in ('语法单开与去一','来源单开与去一'):
   note=note.replace('单开计时仅覆盖语法面。','时间只在语法单开测量。输入单开保留原概率与目标头，不代表独立重训上限。')
  if name=='全部288版':
   name='新增358版';title='新增版本　/　288 条 NL1 与 70 条 NL4'
  if name=='版本与宏':
   note='注意两份工程。NL1 的 JVET_BJUT_ATG_NL1 默认 663。NL4 的 JVET_BJUT_ATG_NL4 默认 463。按本表选模式码，SPS 是实际身份。宏 0 关闭。'
   headers=['工程']+headers;widths=[12]+widths
   rows=[['NL4'if x[0][0].startswith('N4-')else 'NL1',*x]for x in rows];lock=2
  if name=='配置结果':title='716 条版本与配置记录'
  if name=='主窗逐点':title='5,728 个候选点与 96 个参照点'
  if name=='原生验证':title='五个总版的八套主线与两套补充原生验证'
  if name=='总版筛选':note='版本 T0 等内部名称出现在两份工程中，按末尾的 N 任务区分。冻结项为 N6 V0、N2 T0、N5 P0、N3 T0、N4 T0。预筛与本轮主测共用窗口。'
  if name=='解码时间':
   headers=['批次']+headers;widths=[12]+widths
   rows=[[r['batch_id'],*x]for r,x in zip(combined('timing'),rows)]
   lock=2
  orig(name,title,note,headers,rows,widths,lock,height)
 wb.sheet=sheet2
 sheet('六族查表','六个任务的查表完全版与组三对应范围','两片等权 BD-rate 及解码 CPU 比，参考为原始重训练 Current。直接 BD 是完全版对 J3-Add-M1 同一族，不是两个数相减。N1 沿用历史，N4 使用新增全03。不得将六项相加。',['任务','完全版','来源','模式','配置','对 Current','组三同族','直接 BD','验收','胜点 /8','解码 CPU','模型 B','选项','身份'],[[q['task'],key(q['id']),q['series'],q['model'],q['cfg'],impact(q['bd']),impact(q['g3']),impact(q['vs_g3']),q['status'],int(q['wins']),cpu(q['time']),int(q['model_B']),q['mode'],q['SPS']]for q in combined('all_six')],[10,17,13,18,10,16,15,16,12,11,14,14,21,14],2,33)
 sheet('按片复核','五个新总版的逐片直接表现','每行仅用一条序列的四个 QP。比较两列可区分对原始基线有效和超过组三同族的情形。正数代表该序列出现回退。',['版本','配置','序列','对 Current','对组三','判断'],[[key(q['id']),q['cfg'],q['seq'],impact(q['vs_current']),impact(q['vs_g3']),'对组三回退' if float(q['vs_g3'])>0 else '对组三改善']for q in combined('by_content')],[20,14,24,22,22,26],1,29)
 sheet('685版总索引','前五轮 327 版与本轮 358 版合并索引','完整清单编号为唯一键。旧稿的 N4-全01、全02 继续保留，新增 N4-全03 使用另一组信息来源。身份、宏与选组顺序必须绑定对应源码。横线为未计时。',['清单编号','系列','层级','类型','运行名','启用','LB BD','RA BD','解码 LB','解码 RA','完全版','直接参考','原版本键','宏','取值','SPS','固定 B','限制'],[[key(q['id']),q['series'],q['role'],q['part'],q['model'],q['enabled'],impact(q['LB']),impact(q['RA']),cpu(q['LB_CPU']),cpu(q['RA_CPU']),q['full'],q['review'],q['key'],q['macro'],q['switch'],q['SPS'],int(q['model_B']) if q['model_B'] else '—',q['notes']]for q in combined('register')],[18,14,16,21,25,44,14,14,14,14,17,22,19,32,23,16,13,46],1,40)
 sheet('原版复核','旧 N4 与新增 N4 的边界','旧版 N4-全01 为 FOCTP，LB 低于本轮门槛。补充版全03 改用非时域六来源，两个版本分开保留。表格中正的直接 BD 表示对组三回退。',['任务','清单编号','来源','模式','配置','对 Current','组三同族','直接 BD','判定','胜点 /8','资料'],[[q['task'],key(q['id']),q['series'],q['model'],q['cfg'],impact(q['bd']),impact(q['g3']),impact(q['vs_g3']),q['status'],int(q['wins']),q['note']]for q in combined('historical_check')if q['task']in('N4','N1')]+[[q['task'],key(q['id']),q['series'],q['model'],q['cfg'],impact(q['bd']),impact(q['g3']),impact(q['vs_g3']),q['status'],int(q['wins']),q['note']]for q in combined('all_six')if q['task']=='N4'],[11,17,15,19,12,15,16,16,14,12,20],2,30)
 wb.book()
if __name__=='__main__':prepare()


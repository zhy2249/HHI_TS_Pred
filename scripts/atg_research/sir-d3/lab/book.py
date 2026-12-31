from analysis import *
import cells as cc
from xml.etree import ElementTree as ET
from zipfile import ZipFile
def build():
 cc.sheets.clear();sizes=[]
 def page(title,desc,note,keys,names,rows,lock=2):
  h=keys.split();z=names.split();assert len(h)==len(z),(title,len(h),len(z))
  def cv(r,k):
   p=k[0];v=r[k[1:]]if p in '#%~+'else r[k]
   if v=='':return '—'
   if p=='#':assert float(v).is_integer();return int(float(v))
   if p=='~':return round(float(v),6)
   if p=='%':return cc.pct(float(v))
   if p=='+':return cc.pct(float(v),12 if float(v)>.019999 else 7 if float(v)>0 else 6 if float(v)<0 else 13)
   return v
  arr=[[cv(r,key)for key in z]for r in rows];sizes.append(len(arr));ln=lambda x:sum(2 if ord(t)>127 else 1 for t in x)
  widths=[max(13,min(42,max(ln(str(x[i]))if isinstance(x[i],str)else 12 for x in arr)+3),ln(k)+2)for i,k in enumerate(h)]
  cc.sheet(title,desc,note,h,arr,widths,lock,24)
 choices={old:'567 重建','cX14':'上轮 X14','cY11':'上轮 Y11','F2_6-safe':'D3-F 移位','P1_6-auto':'D3-P 保留','F1_6-auto':'D3-B 折中','tI_F8-skip':'D3-M 索引','F2_6-T3':'冻结 F2','F2_6':'无校准 F2','tI_F8-auto':'原版加校准','U5_6-T3':'解析辅助'}
 main=sorted([dict(v,title=choices[v['model']])for v in get('scorecard') if v['part']=='pair'and v['model'] in choices],key=lambda x:(list(choices).index(x['model']),x['cfg']))
 page('01 总览','N07 与 N02 的联合名义费用','每配置主窗与追加窗共 16 点。节省为正。pre 为先冻结，follow 为后续探索。总节省保留另外 234 项原值。没有实测 BD-rate 或运行时间。','简称 版本 配置 批次 567两项 新两项 保留率 差值百分点 胜点数 原总节省 新总节省 局部B 局部降幅 判定↓ 含校准读↓','title model cfg stage %old %saving %ret ~change #win %total_ref %total #size %drop %test_drop %after_drop',main,3)
 page('02 两项拆分','独立贡献和替换后增量','每个事件只属于一个技术方向。两项及分支均用原整点码量归一。数值为常规事件费用推算。','模型 配置 方向 原贡献 新贡献 保留率 差值百分点 主窗差 追加差 字节数 读取项数 加法项数 比较每次 总读每次','model cfg part %old %saving %ret ~change ~main ~extra #size #branches #linear ~tests ~with_control',[r for r in get('scorecard')if r['part']!='pair'and r['model']in hl],3)
 page('03 子语法','六个原始语法组','g6 为 4 个预测子类。最差与最好是单点差值，按百分点表示。','版本 配置 编号 语法 组号 原节省 新节省 差值百分点 最差点 最佳点 表现更好点','model cfg id task #group %parent %saved ~increment ~min_change ~max_change #better',[r for r in get('breakdown')if r['model']in hl],3)
 page('04 成本外推','代回完整 567 的逻辑开销','仅 N07、N02 改动。其余 234 项原样保留。算术区间、上游特征、动态缓存和 CPU 时间不在模型字节内。','版本 配置 事件占比 全部联合项 原总B 新总B 总降幅 原响应B 新响应B 原读 新读 读取↓ 原判定 新判定 判定↓','model cfg %share #all_terms #ref_bytes #all_bytes %all_drop ~ref_response ~all_response ~old_reads ~new_reads %drop_reads ~old_tests ~new_tests %drop_tests',[v for v in get('whole')if v['model']in hl])
 page('05 运算','每次命中 N07 或 N02 的成本','含校准读为主项读取加一次活跃系数对。单独列出斜率、异或、计数和可变移位。逻辑读取并非处理器测量。','版本 配置 方向 活跃数 判定 主查询 校准读 总读 线性票 累加项 异或 计数 基本移位 校准乘法 可变移位 二级地址','model cfg part #n ~tests ~reads ~calc ~with_control ~linear ~add ~xor ~pop ~shift ~multiply ~variable_shift ~serial',[r for r in get('cost') if r['model']in hl],3)
 page('06 表示容量','逐模型物理字节布局','总B 包含六个语法组的条件、选择、偏置等。状态投影算符单独列出。紧凑格式只用于数值验证。','版本 范围 联合项 单票 常规项 奇偶项 计数项 判定数 总B 值载荷B 降幅 峰值判定 峰值读 峰值累加 绝对和界','model part #branches #linear #plain #parity #pop #questions #size ~payload %drop #tests_max #reads_max #add_max #limit_max',[r for r in get('sizes')if r['part']=='pair'])
 page('07 原因分解','固定开销与校准的正交对照','压缩差、附加差和总差均为百分点。交互为压缩后校准增量减原版校准增量，部分方法会重新估系数。','原型 方法 方向 配置 原两项贡献 仅压缩差 校准增量 总差 原版校准 交互','base rule part cfg %base_gain ~approx ~added ~net ~teacher_added ~interaction',get('factorial'))
 page('08 合并索引','Skip 与 CABAC 行的低维联合信号','skip 只修正明确的 Skip 分支，lift 同时给另一分支弱增益，flat 和 both 为不区分 Skip 的对照。覆盖只针对 MergeIdx。','底座 规则 范围 配置 点数 改善点数 额外节省% 启用率 改行率','base kind sample cfg #points #better %change %coverage %moved',[r for r in get('lift_stats')if r['sample']in ['both','LB7','RAC','main','extra']and r['base']in [old,'F2_6','P1_6']])
 page('09 估计与泛化','不同数据源的最优尺度','仅拟合分组用于参数。dev 用于开发，check 只在冻结后用作诊断。0 包括未声明 Skip，1 表示明确 Skip。','底座 数据阶段 配置 Skip 事件权重 梯度 曲率 步长 量化分子','base stage cfg #skip ~events ~G ~H ~rate #oct',[r for r in get('moments')if r['base']in [old,'F2_6','P1_6']])
 page('10 线性秩','全输入条件下的表示能力','r1 至 r5 是统一地址权下保留的非常量频谱能量，允许逐项各选最佳子空间。与节码保留率不同。','模型 范围 项数 满秩数 字符数 一阶 前二阶 前三阶 r1 r2 r3 r4 r5','model part #tables #all6 #terms %degree1 %degree2 %degree3 %r1 %r2 %r3 %r4 %r5',get('rank'))
 page('11 真实支撑','去除未出现地址后的秩','可见地址为每项均值。未知为拟合集中未出现的投影格，冲突是已定义格中出现错误。','模型 方向 项数 拟合可见 拟合满秩 全部可见 全部满秩 全部格数 验证请求 发生冲突 未知格','model part #slots ~fit_mean #fit_full ~all_mean #all_full #all_slots #queries #conflicts #no_value',get('support'))
 page('12 按序列','四点均值与时间位置','both 为完整范围。LB7、RAC 只评价 N02，不冒充 N07。按试验点的原 Current 码量归一。','版本 配置 方向 范围 序列 起点 原节省 新节省 差值百分点 保留率','model cfg part sample seq #start %parent %saved ~increment %ret',[r for r in get('by_title')if r['model']in choices and(r['part']=='pair'or r['sample']!='both')])
 page('13 按QP','四个工作点的分层','各行只对该 QP 的片段求平均，未生成或替换 BD-rate 曲线。','版本 配置 方向 范围 QP 点数 原节省 新节省 差值百分点 保留率','model cfg part sample #qp #points %parent %saved ~increment %ret',[r for r in get('by_qp')if r['model']in choices])
 page('14 逐点','逐点名义节省与 KL','N07 和合计另有 4 个不成套的点，只列出不计均值。KL 与总节省使用同一分母。','版本 配置 方向 序列 起点 QP 窗口 参考比特 事件数 原节省 新节省 差值百分点 KL 同行率 完整节省','model cfg part seq #start #qp window #ref_bits #events %parent %saved ~increment %kl %same %overall',[r for r in get('points')if r['model']in choices],3)
 page('15 全方案','模型与机制对照索引','D3 采用相同新布局的方案有参数量，多维路由及 D2 参照的留空项请参见报告。','版本 批次 配置 原贡献 新贡献 差值百分点 保留率 消耗B 局部降幅 判定↓ 读取↓','model stage cfg %old %saving ~change %ret #size %drop %test_drop %after_drop',[r for r in get('scorecard')if r['part']=='pair'])
 page('16 单点复核','同一个合并索引事件','BQMall，LB，起点 64，QP22，组 4 首个事件。给出名义费用的数值实例。','版本 原始行 真值 Skip 原分数 限幅 变化 新分数 原档 新档 原行 新行 原费用 新费用','model #raw #truth #skip #score #clipped #delta #after #bin0 #bin1 #row0 #row1 ~old ~new',get('example'))
 cc.save()
 with ZipFile(cc.F)as z:
  assert z.testzip()==None
  for f in z.namelist():
   if f.endswith('.xml'):ET.fromstring(z.read(f))
  for i,n in enumerate(sizes,1):
   sh=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'));rows=sh.findall('.//{*}row')[3:]
   assert len(rows)==n and not sh.findall('.//{*}f')
   if i==1:
    for r,y in zip(rows,main):
     assert abs(float(r.findall('{*}c')[5].find('{*}v').text)*100-float(y['saving']))<1e-9
if __name__=='__main__':build()

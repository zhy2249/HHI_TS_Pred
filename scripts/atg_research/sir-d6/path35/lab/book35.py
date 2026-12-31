from out35 import *
import style35 as cc
from xml.etree import ElementTree as ET
from zipfile import ZipFile
def build():
 cc.F=pub35/'SIR-D6-35.xlsx';cc.sheets.clear();sizes=[]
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



 main=[v for v in read35('bd_summary')if v['ref']=='Current']
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('短窗总览','路径校准和终点写回  ·  固定决策短窗','相对重训练 Current。技术起点为 Radius34，负值表示节省。','实现 范围 片数 Y U V 6∶1∶1 改善片数','label scope #clips '+bd+' #wins',main)
 page('直接增量','技术对照的直接积分','负值为相对指定参考的进一步节码。结果来自同一批短窗。','实现 参考 范围 片数 Y U V 6∶1∶1 改善片数','label ref scope #clips '+bd+' #wins',[v for v in read35('bd_summary')if v['ref']!='Current'])
 page('两批计时','同一组程序  ·  平衡顺序与逆序复测','A 为初测，B 为反向复测。AB 是逐点合并 12 次再取各程序的中位数。胜轮按同轮 Radius34 比较。','批次 配置 实现 对Current 对Radius 对567 对Pool 配对比 胜轮 总轮 最差点','batch cfg label %time %vsRadius %vs567 %vsPool %paired #wins #trials %worst',read35('dual'))
 page('单位收益','单位额外时间和单位存储的收益','以同配置 567 为 100%，分开评价。范围是逐次剔除一轮的敏感性。','批次 配置 版本 节省 CPU 固定B 时间效率 最低 最高 存储效率 持平CPU','batch cfg label %gain %time #rom %unitTime %low %high %unitROM %goal',read35('efficiency'))
 page('六点','Class C  ·  三个时间工作点','以每个程序的中位数求比，另列同轮时间比的中位数。','批次 版本 配置 片名 QP 核号 CPU秒 对Current 对Radius 对567 配对比 胜轮','batch label cfg seq #qp #core ~seconds %time %vsRadius %vs567 %paired #wins',read35('dual_points'))
 page('资源','模型和动态状态字节','固定模型包含之前的基础表、方向和全部索引。对象含对齐。','模型 基础 赔率 路由 读写表 增益 斜率 写回 观测 投影 总计 文件 对象 子流 含原扩展','label #base #odds #dispatch #records #adapt #slope #feedback #book #tail #logical #file #object #live #all',read35('resources'),1)
 page('操作','源轨迹上的逻辑操作  ·  全部常规位为分母','限改变的系数相关部分。表读是每常规位次数，更新与计算是百分数。','范围 配置 版本 相关位 入口 GT表读 向量字读 减少表读 少算判断 H提交 H计算 D提交 双投影','part cfg label %coefficient %path ~gtReads ~vectors ~savedReads ~savedChecks %stateUpdates %transitionComputes %calibrations %projectionCalls',read35('operations'))
 page('逐事件','名义费用分解  ·  正值为节省','同一参考计费码量归一。帧内外与语法分组分别统计。','配置 范围 事件 Pool对Radius End对Pool Line对End Line对Radius 改行一 改行二 改行三','cfg part #events %pool %end %line %total #diff0 #diff1 #diff2',read35('component'))
 page('BVI复核','BVI-DVC  ·  历史复核 35 条','正值表示节省 Current 整流文件的百分点，按片源等权。胜负对 Radius34。','方案 配置 流数 片源 对Current 对567 对Radius 对Pool 胜点 平点 片源胜数 留片最低 留片最高','label cfg #points #clips %vsCurrent %vs567 %vsRadius34 %vsPool35 #wins #ties #clipsWon %dropLow %dropHigh',read35('net_check'))
 page('校准','不同合并范围的开发集重放','分组定义见报告。每个模型均与其原逐位反馈比较，正值为改善。','基础 分组 增益移位 配置 载荷 名义 访问比 误差峰值 显著性 首阈值 后缀','label #plan #shift cfg %payload %fee %calls #peak %sig %gt1 %tail', read35('gradient'))
 page('配对训练','18 个结构  ·  两个检查点','节省按原文件归一，基础方案为 Radius34。H 省写比例按全部常规位计。','方案 配置 库数 固定观测 写回规则 对Radius 对同轮 其他 显著性 首幅值 后缀 省写 胜点','label cfg #N #tied #end %bits %vsCtrl %other %sig %gt1 %tail %held #wins',read35('roll'))
 page('投影','后段读出  ·  BVI 开发集','正值为改善。增量相对同一入口条件下的 End35。','方案 配置 参数数 绝对峰值 载荷增量 名义增量 对Radius 胜点','label cfg #n #peak %increment %nominal %vsRadius #wins',read35('more_total'))
 page('七级算例','实际访问的完整路径  ·  BVI 流 30','末级完成时提交一次误差，逐级概率仍跟随原有上下文。','事件 级 原行 得分 校准 新行 真值 误差和 步长 初始D 写后D','#event #k #raw #score #tilt #q #y #sum #step0 #initial #post',read35('example'))
 page('逐片','逐序列直接比较  ·  四个 QP','Y、U、V 由参考曲线与候选曲线直接计算。','实验 参考 配置 片名 Y U V 6∶1∶1','label ref cfg seq '+bd,read35('bd'))
 page('逐点差','同一 QP 实际码率变化','负数为节省。当前页直接按对应对照码量求比。','实验 参考 配置 片名 QP 差值比特 计费码率 算术载荷 整流','label ref cfg seq #qp #bits %rate %payload %whole',read35('matched'))
 page('单点替换','一次只替换一个 QP 的 RD 元组','每项独立积分，不能相加。','实验 参考 配置 片名 QP Y U V 6∶1∶1','label ref cfg seq #qp '+bd,read35('qp'))
 page('全部源点','短窗的原始曲线  ·  已验重建','A4、Joint27 复用同条件历史结果。PSNR 来自相同重建。','版本 配置 片名 起点 帧数 QP 载荷 计费位 kbps Y U V 校验帧','label cfg seq #start #frames #qp #payload #bits ~rate ~y ~u ~v #checked',read35('ctc')+read35('historical'))
 page("逐轮计时","两批各 252 次  ·  含预热","每一批的第 0 轮只用于预热。","批次 配置 片名 QP 核号 轮次 顺位 程序 CPU秒 墙钟秒 程序秒 帧","batch cfg seq #qp #core #cycle #order label ~cpu ~wall ~secs #checked",[dict(batch=b,**x)for b,k in [("A","timing"),("B","reversed")]for x in read35(k)])
 cc.save()
 with ZipFile(cc.F)as h:
  assert h.testzip()is None
  for f in h.namelist():
   if f.endswith('.xml'):ET.fromstring(h.read(f))
  for j,n in enumerate(sizes,1):
   x=ET.fromstring(h.read(f'xl/worksheets/sheet{j}.xml'));rr=x.findall('.//{*}row')[3:];assert len(rr)==n
   if j==1:
    for r,src in zip(rr,main):assert abs(float(r.findall('{*}c')[6].find('{*}v').text)*100-float(src['bd_611_pct']))<1.e-8
if __name__=='__main__':build()
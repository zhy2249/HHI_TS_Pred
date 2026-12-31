from twentyeight import *
def gen():
 a=(lab27/'book27.py').read_text().replace('twentyseven','twentyeight').replace('style27','style28').replace('tab27','tab28')
 a=a.replace(" names=['Joint27'"," names=['Line28','Lite28','Wide28','Fork28','Joint27'")
 i=a.index(" page('总览'");j=a.index(" page('资源对照'")
 a=a[:i]+a[i:j].replace('Wide26','Joint27').replace('vs26','vs27')+a[j:]
 i=a.index(" page('资源对照'");j=a.index(" page('完整性'")
 a=a[:i]+""" page('时间交叉核对','对 567 的直接时间比','减少量按 Joint27 的额外开销归一。留一轮检查对 567 的比值。','版本 分组 时间 对照27 参考567 减少原增量 超567百分点 对567时间 胜轮 留一低 留一高 单位时间收益 单位存储收益','label cfg %time %old %ref %removed ~delta %direct #wins %low %high %unit %unitB',tab28('effect'))
 page('模型','单次仿射更新','参数字节含 1362 个索引。总固定量还含 14114 B 基础依赖。','版本 信令 记录数 通道 预计算 记录B 参数B 固定总B 状态B 参数哈希','name code #K #width early #row #params #fixed #state digest',tab28('cards'))
 page('软件布局','原生解码程序','使用工程默认解码选项，基础状态单列。','版本 总表B 递推B 含基础状态B 赔率B 指令段B 只读段B 旁路 程序哈希','label #bank #live #total #odds #code #ro old_ep app',tab28('stock'))
 page('逐片稳定性','每次删除一条序列','均为 6∶1∶1，正数表示比参考更差。','候选 参考 配置 片数 改善片数 平均 最佳 最差 留一片低 留一片高','label ref cfg #n #wins %mean %best %worst %low %high',[r for r in tab28('stability')if r['ref']in ('Current','567','Joint27')])
 page('分帧','按图像位置及类型','相对 Joint27 同 QP 码量差，以 Current 计费码量为分母，节省为正，单位百分点。','版本 配置 首帧 第二帧 前两帧 其后 帧内 非帧内 报头 总计','label cfg ~first ~second ~start2 ~later ~intra ~other ~headers ~file',tab28('frame_summary'))
 page('原始分解','训练与开发','已有模型按名义费用分解，最后两项为事件占比。','分区 配置 流 片源 常规节省 旁路节省 仅基础项 合计 旁路占比 旁路间隔','part cfg #n #clips ~regular ~ep ~basic ~total %bins %skips',tab28('baseline'))
 page('状态拟合','按常规位采样的状态','单步代价与连续递推的状态偏差均相对原始教师状态能量。','编号 控制 拟合误差比 开发误差比 非零数 最大系数','index model ~train ~dev #changed #max',tab28('autoregression'))
 page('单次读出','预测与递推分开考察','归一化平方量与实际重放分列。','编号 状态族 通道 输入维数 真值权重 拟合比 开发比 状态拟合 状态开发','id p #active #aux ~alpha ~train ~dev ~trainState ~devState',tab28('projection'))
 for key,label in [('pilot','原型重放'),('round','整数化'),('share','合并与重训')]:
  page(label,'BVI 开发数据','正为节省，按片源等权。coarse=1 为直接整数行，0 为细分诊断。','编号 状态族或配置 粗定位 配置 流 片源 载荷 名义 首帧 其后 对567 对Joint24','id '+('ar' if key=='pilot' else 'coarse')+' coarse cfg #n #clips ~gain ~nominal ~first ~later ~vs567 ~vs24',tab28(key+'_roll'))
 page('合并编号','重新训练的组合','只选第 5 轮进入正式候选。0 为初值。','编号 配置 轮次 驱动 记录数 通道 预计算 参数B','id name #epoch ar #K #width tied #bytes',tab28('share_plan'))
 page('开发计时','独立的早期原型','BVI 上的初期诊断只用于判断是否继续。不能代替短窗 CTC 计时。','开发编号 配置 片名 QP Current秒 567 Joint27 Raw28 对Joint27','i cfg seq #qp ~t0 %567 %Joint27 %Raw28 %vs27',tab28('raw_points'))
 page('BVI留出','冻结后历史复核','正数表示节省，按 Current 整流比特归一。','版本 配置 流 片源 总节省 对567 对Joint24 对Joint27','label cfg #n #clips ~total ~vs567 ~vs24 ~vs27',tab28('bvi_summary'))
 page('实例','Line28 · BVI 流 030','事件下标 1000。当前决策只使用更新前的状态。','通道 上下文 记录 原始行 读出 旧值 衰减 驱动 公共项 零偏置 一偏置 更新值 最终行','lane #c #slot #u #read #old #decay #drive #early #bias0 #bias1 #after #q',tab28('example'))
 page('定点核验','边界和随机状态校验','wrong=1 表示错误参数校验值已被拒绝。','候选 用例数 最大分数 最大更新中间值 参数B 状态B 错误拒绝','model #cases #maxscore #maxpre #table #state wrong',tab28('proof'))
"""+a[j:]
 a=a.replace("('ar' if key=='pilot' else 'coarse')","('ar' if key=='pilot' else 'id')").replace("  page(label,'BVI 开发数据'", """  data=tab28(key+'_roll')
  if key!='pilot':
   index={v['id']:v['name'] for v in tab28(key+'_plan')}
   for r in data:r['ar']=index[r['id']]
  page(label,'BVI 开发数据'""").replace("tab28(key+'_roll'))","data)").replace("('ar' if key=='pilot' else 'id')","'ar'")
 put(lab28/'book28.py',a)
 put(lab28/'style28.py',(lab27/'style27.py').read_text().replace('twentyseven import r27','twentyeight import r28').replace('SIR-D6-27','SIR-D6-28'))
if __name__=='__main__':gen()

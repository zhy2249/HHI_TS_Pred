from port15 import *
def main():
 s=names(new(src('book13.py'))).replace('style13','style15')
 z=s[:s.index(" page('名义容量'")]
 z+="""
 page('存储分配','两版紧凑记录','完整固定存储已经包含 567、原校准、位置、路径和在线更新。单位为字节。','版本 组数 索引 输入 联合记录 其余 核心 567 完整','label #slots #keys #inputs #record #remaining #net #base #fixed',take('layout'))
 page('名义容量','同一批短窗的名义概率码长节省','分母为 Current。D4 沿用历史名义量。','配置 片数 点数 567 A4 D4 PrismS PrismH Arc384 Arc512','cfg #clips #n %567 %A4 %D4 %PrismS %PrismH %Arc384 %Arc512',take('capacity'))
 page('实际增量','相对 PrismS 的新增贡献','正数为节省。采用 Current 的比特量归一，BVI 计 SEI，CTC 不计。','集合 配置 方案 点数 名义 载荷 文件 胜点 平局 最差 最佳','sample cfg label #n %gain %payload %file #win #ties %worst %best',take('fee_total'))
 page('逐点增量','相对 PrismS 的新增贡献','正数为节省。含附加信令。','集合 片名 配置 QP 方案 名义 载荷 文件 节省比特','sample seq cfg #qp label %gain %payload %file #delta',take('fee_points'))
 page('构成','Arc512 相对 Arc384 名义增量的来源','仅按固定历史上的概率码长分解。首帧与旁路属于两个不同分解。','集合 配置 点数 总量 首帧 后续 常规 旁路','sample cfg #n %cost %first %later %reg %ep',take('composition'))
 page('调用','实际访问和更新','平均字节只计输入向量、联合记录的读出、校准和所选写回。未计其他表。','集合 配置 模型 事件 活跃 路径 完成率 投影输入访问每bin 向量B每bin','sample cfg label #n #active #paths %terminal ~inputs_per_bin ~weight_bytes',take('load'))
 page('集中程度','按二阶代价排序','k50 至 k999 是达到相应代价累计比例所需的条数。该比例不代表编码收益。','类型 总行 观察行 k50 k90 k99 k999','bank #n #active #k50 #k90 #k99 #k999',take('cover'))
 page('读写分组','不同规模及度量下的开发损失','负为改善，正为损失。单位为 Current 文件量的百分点。','基础 分组 配置 源数 名义损失 首帧 常规 旁路 相对PrismS','parent mode cfg #clips %loss %first %reg %ep %vsS',take('first_avg'))
 page('精度','输入、更新与读出精度','按冻结前开发源汇总，负为改善。','基础 方案 配置 片源 名义损失 首帧 常规 旁路','parent mode cfg #clips %loss %first %reg %ep',take('precision_avg'))
 page('联合投影','在实际更新链内重拟合先验','负为改善。parent 表示去掉末端修正、保留在线校准的压缩基础相对 PrismS 的损失。','基础 方向 分组 同索引 位宽 维度 配置 点数 未补偿损失 恢复量 对PrismS 对PrismH','model key #k #tied #bits #width cfg #n %parent %save %loss %vsH',take('s2_avg'))
 page('同索引逐片','共享索引版的片源稳定性','负为改善。Arc384 对应 B384，Arc512 对应 A512。','基础 方向 片名 配置 点数 未补偿损失 恢复量 对PrismS 对PrismH','model key seq cfg #n %parent %save %loss %vsH',[r for r in take('s2_clips')if r['key']=='cover'and r['tied']=='1'])
"""
 z+=s[s.index(" page('顺序敏感性'"):]
 put(lab15/'book15.py',z)
 put(lab15/'style15.py',src('style13.py').replace('from thirteen import r13','from fifteen import r15').replace('SIR-D6-13','SIR-D6-15'))
if __name__=='__main__':main()

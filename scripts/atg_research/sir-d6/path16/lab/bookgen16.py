from port16 import *
def main():
 s=names(shift(src('book15.py'))).replace('style15','style16')
 z=s[:s.index(" page('程序布局'")].replace('五轮','六轮').replace('对Arc512 墙钟','对Arc512 对Arc384 墙钟').replace('对Arc512 汇总','对Arc512 对Arc384 汇总').replace('%vsArc512 ~wall','%vsArc512 %vsArc384 ~wall').replace('%vsArc512 %wallpct','%vsArc512 %vsArc384 %wallpct')
 z=z.replace('对Arc512 对Arc384 对A4','对Arc512 对Arc384 对A4').replace('同核 CPU','同核 CPU')
 z+="""
 page('程序布局','编译后可执行程序','两个 Sum 变体为分开编译，Read15 为双版本。程序指令体积单列。','标识 总字节 指令段 只读段 SHA256','label #bytes #text #rodata sha',take('sections'))
 page('条件和存储','基础概率表的完整紧凑布局','数据大小按同一种数字格式计算。保留一项判断时直接使用一个常量和增量。','模型 总B 响应B 条件B 连线B 路由B 偏置B 概率B 头部B 补齐B 物理表 条件位 条件定义','label #total ~responses ~predicates ~links ~routes ~bias ~odds ~header ~pad #tables #terms #distinct',take('storage'))
 page('逐族结构','基础概率表中的语法族','live 包含只用一个条件的公式，tables 只计两位及以上的表。','名称 族 活跃项 表数 条件位 条件定义 路由 B','label #g #live #tables #tests #predicates #gates #data',take('per_bank'))
 page('实际访问','按实际激活地址统计的逻辑访问','同一比较在不同表出现时重复计数，未折算成指令数。','集合 配置 方案 常规事件 表访问 条件位 每常规表数 每常规条件 每事件表数 访问降幅 条件降幅','sample cfg label #n #reads #tests ~per ~branches ~per_all %drop_reads %drop_tests',take('access'))
 page('实际增量','对同容量 Arc 的新增节省','正为节省。Current 比特归一。BVI 计 SEI，CTC 不计。','集合 配置 方案 参考 点数 名义 首帧 后续 常规 旁路 载荷 文件 胜点','sample cfg label ref #n %gain %first %later %reg %ep %payload %file #win',take('fee_total'))
 page('逐点增量','对同容量 Arc 的实测差异','正为节省。分母为 Current 文件计费比特数。','集合 片名 配置 QP 方案 名义 载荷 文件 节省比特','sample seq cfg #qp label %gain %payload %file #delta',take('fee_points'))
 page('能力参考','相同短窗名义费用节省','正为节省，仅为概率费用。D4 无新增实际码流结果。','配置 片数 点数 567 A4 D4 Arc384 Arc512 Sum384 Sum512','cfg #clips #n %567 %A4 %D4 %Arc384 %Arc512 %Sum384 %Sum512',take('capacity'))
 page('原概率作用','567 在两个位置的用途','target 为 −1 表示全部，其余为 N 编号减一。op 1 同时关闭，2 仅保留区间起点，3 仅保留条件作用。正损失为变差。','模型 目标 操作 配置 点数 完整损失 本族损失 族外损失 原单项贡献 事件占比 改行占比','model target op cfg #n %loss %own %cross %current %rate %touch',take('scopes'))
 page('梯度','单独拟合与联合误差拟合','开发集正数表示名义节省。base 只看基础表单独使用。','版本 配置 点数 最终增量 基础增量 最差片 最佳片 胜片数','key cfg #n %gain %base %worst %best #wins',take('gradient_score'))
 page('压力试验','基础表条件与表项的成本压力','正数表示开发名义节省。','版本 配置 点数 最终增量 基础增量 最差片 最佳片 胜片数','key cfg #n %gain %base %worst %best #wins',take('force_score'))
 page('联合选择','按族合并的候选','正数表示开发集名义节省。','版本 配置 点数 最终增量 基础增量 最差片 最佳片 胜片数','key cfg #n %gain %base %worst %best #wins',take('combined_score'))
 page('合并投影','扩展到两阶段支持域的对照','71 表示合并未舍入分数、保留余数和完整范围。正数表示开发集名义节省。','版本 配置 点数 最终增量 最差片 最佳片 胜片数','key cfg #n %gain %worst %best #wins',take('extended_score'))
 page('冻结前重放','分开比较次数和整数载荷','开发阶段为固定原轨迹的整数区间归一化和终止对齐。正数表示节省。','主模型 表_映射 配置 点数 名义节省 载荷节省 最差片 最佳片 胜片数','engine model cfg #n %gain %integer %low %high #wins',take('trial_score'))
"""
 z+=s[s.index(" page('顺序敏感性'"):].replace('分母为 Arc512','分母为对应容量的 Arc')
 put(lab16/'book16.py',z)
 put(lab16/'style16.py',src('style15.py').replace('from fifteen import r15','from sixteen import r16').replace('SIR-D6-15','SIR-D6-16'))
if __name__=='__main__':main()

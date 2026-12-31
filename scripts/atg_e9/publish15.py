from data15 import *
from record14 import labels
from common_report import *
def publish():
    src=(t/'report15.md').read_text().replace('；','。').replace('消去相位因子','消去共同的递推系数')
    a='|范围|拟合重排|最优重排|拟合前缀树|最优前缀树|实数放松上限|\n|---|---:|---:|---:|---:|---:|\n'
    for x in rows(part/'rice.csv'):
        if x['layer']!='2':continue
        a+='|'+x['scope']+'|'+'|'.join(pct(x[k+'_pct'])for k in ['perm','opt_perm','fit_saved','opt_saved','fractional'])+'|\n'
    src=src.replace('@RICE@',a)
    a='|顺序和条件|C/E 三帧|B 三帧|五条 C/E 32 帧|\n|---|---:|---:|---:|\n'
    z=rows(part/'phase_totals.csv')
    for order,width,name in [(0,30,'原顺序，单个参照'),(0,45,'加入邻域符号'),(0,51,'再加矩形'),(0,95,'再加递推'),(1,95,'幅值降序，完整条件'),(2,95,'邻域优先，完整条件')]:
        vals={x['scope']:x for x in z if int(x['order'])==order and int(x['width'])==width}
        a+='|'+name+'|'+'|'.join(pct(vals[k]['pct'])for k in ('CE3','B3','CE32dev'))+'|\n'
    src=src.replace('@NOMINAL@',a)
    tabs=rows(part/'s15_means.csv');p={(x['scope'],x['method'],x['reference']):x for x in tabs}
    a='|窗口|方法|对 Current|对 E85-M|对 S14-26|改善数|\n|---|---|---:|---:|---:|---:|\n'
    ledger='|窗口|方法|参考|Y|U|V|6:1:1|状态|\n|---|---|---|---:|---:|---:|---:|---|\n'
    for sc in ['CE32','B8','B3','CE3','CE3alt','C32alt']:
        for m in methods:
            method=m[5:];v=p[sc,m,'s14_merge']
            refs=['Current','E85-M','s14_merge']
            if sc in ['CE32','B8','B3','CE3']:
                a+=f"|{labels[sc]}|{method}|"+'|'.join(pct(p[sc,m,ref]['bd_611_pct'])for ref in refs)+f"|{v['wins']}/{v['sequences']}|\n"
            for ref in refs:
                row=p[sc,m,ref];nm='S14-26'if ref=='s14_merge'else ref
                ledger+=f"|{labels[sc]}|{method}|{nm}|{values(row)}|{row['sequences']} 片四点齐，仅整数重放|\n"
    src=src.replace('@RATE@',a)
    a='|范围|方法|新增分裂|局部价|反馈|载荷|净位数|\n|---|---|---:|---:|---:|---:|---:|\n'
    x=rows(part/'s15_cost.csv')
    for sc in ['CE32','B8','B3','CE3']:
        for m in methods:
            z=[v for v in x if v['cohort']in cohorts[sc] and v['method']==m]
            a+=f"|{labels[sc]}|{m[5:]}|"+'|'.join(format(sum(float(v[k])for v in z),',.2f'if k in ('local','feedback')else',.0f').replace('-','−')for k in ('applied','local','feedback','raw_saved','net_saved'))+'|\n'
    src=src.replace('@COST@',a)
    write(d/'23_bypass.md',src)
    write(part/'README.md','''# E9.15　旁路余数及符号

[报告](../../../atg_e9/23_bypass.md) · [身份及程序摘要](catalog.json) · [冻结条件](frozen.json)

2026-12-17。LB_HIGH，NumSignPred=4，连续短窗，QP22/27/32/37。主组和异位位置沿用[上一阶段](../part8/README.md)。参数拟合使用 fit、transfer。选择使用 main、classB、history、dev32。冻结后使用 hold、extra、unseen32、freshB、market。以往实验片名已知，不宣称全新盲测。未启动全帧。

- [余数计数](rice_count.csv) · [余数码长](rice.csv)。层 0 只有调用点与 Rice 参数，层 1 增加亮度或色度及帧内或帧间，层 2 再增加上一同类码字类别。perm 和 fit_saved 是用拟合组冻结的排列和前缀码节省，opt_perm 与 opt_saved 为各窗口免付模型描述的事后最优，fractional 是长度放松的上界。正数为节省。百分比以 Current 净位数总和归一化。不是 BD-rate。
- [诊断器拟合组](training.csv) · [评估组](observations.csv) · [名义预测逐点](phase_points.csv) · [分组名义代价](phase_totals.csv)。诊断器只读原始 Current 码流。order 为 0、1、2 依次表示原顺序、幅值降序、邻域优先。width 为可用特征列数。absolute 和 unit 按幅值大于一、等于一分解。数值表示减少的名义位数，保留首帧和其它帧。每个符号的单独概率与实际 CABAC 价格可能不同。
- [逐点](s15_points.csv) · [曲线](s15_curves.csv) · [分组](s15_means.csv) · [单点替换](s15_qp.csv) · [MarketPlace](s15_market.csv)。每个完整位置四点，三分量独立积分后按 6:1:1 加权，再对片名等权。负值为节省。逐点净位数排除哈希 SEI，文件总量另记。MarketPlace 单测 QP37。integer_readback 表示按给定事件及请求行完成算术反读，未经原生解码，PSNR 沿用同一决策的 Current。其余状态沿用上一阶段。
- [代价分解](s15_cost.csv)。各方案分别对 S14-26，tested 是直接符号数，applied 是非零修正数。local 是替换符号本身的整数子区间价格差，feedback 记录未替换路径上的累计变化，net_price 是两者之和。raw_saved 是实际熵子流节省，net_saved 与 file_saved 分别为净位数和全文件节省，正值为节省。模型描述及部署时延另行考虑。
''')
    links('part9','23_bypass.md','E9.15　旁路位与符号关系','LB_HIGH，步长 1。15 个四点位置及 MarketPlace QP37 单点。候选仅固定路径整数重放，标记不供原生解码，无全帧结果。\n\n'+ledger,'保留长尾的余数重排和短码字分配在开发组增费。直接符号的 full 模型相对 S14-26 在七条 C/E 32 帧与 RitualDance 八帧的重放结果分别为 −0.01663%、−0.00429%。共 4,524 个算术子流反读，不含新方案原生解码。')
    print('published',len(tabs),'groups',len(x),'cost records')
if __name__=='__main__':publish()

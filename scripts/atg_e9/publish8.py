from record8 import *
N={'s8_leaf':'S8-13','s8_joint':'S8-10','s8_fused':'S8-11','s8_fused_hi':'S8-12','s2_med':'S2 中档','s3_synth':'S3-8','s3_rich':'S3-9','Current':'Current','E85-M':'E85-M'}
groups={'CE3':'C/E 三帧','B3':'B 三帧','CE32':'C/E 32 帧'}
def documents():
    src=(t/'build-notes3.md').read_text()
    end=src[src.index('## 三　脚本需求交接单'):]
    for u,v in [('test_ATG_E93_LB_BCE','test_ATG_E98_LB_BCE'),('E9-S3-HHI.zip 及配套 S2','E9-S8-HHI.zip 及配套 S3'),('05_build.md','09_build.md'),('上表 0 至 4','09_build.md 第二节的 0 至 6'),('3、4 对 0、1、2','3 至 6 对 0、1、2'),('五方法 240 点','七方法 336 点')]:end=end.replace(u,v)
    block='''# E9.8　构建和固定模式核验

## 一　冻结与回退

2026-12-17。源码是隔离工作树的 `runs/atg_e9_20261217/versions/S8/HHI`，以 `E9-SHA256SUMS` 冻结 1,371 项编译输入，清单摘要为 `b9886891f35e4f71b0f665e247f5c52800902b4659996bd0b7b87893fe1a0cbb`。本地完整交接包 `E9-S8-HHI.zip`，仅源码包 `E9-S8-source-only.zip`。所有模型固定，运行不依赖训练数据。独立 Linux x86-64 工作目录中先执行 `sha256sum -c --quiet E9-SHA256SUMS`，再执行 `make -j`。本地 GCC 11.4、CMake 3.22、AVX2、Release，关闭 LTO。已覆盖普通编解码器和分析器构建。文件摘要、声明和测试见[复核表](../results/atg_e9_20261217/part3/README.md)。

默认 `source/Lib/CommonLib/Atg85Config.h` 的 `JVET_BJUT_ATG_E9` 为 10。编译成 0 可禁用 E9 标记。早期工具有独立默认值，基准必须核对程序身份。清除 `HHI_ATG_E81`、`HHI_ATG_E82`、`HHI_ATG_E83`、`HHI_ATG_E84`、`HHI_ATG_E85` 及 `HHI_ATG_E9` 后再选单一环境变量。运行 S8 编码器，仅设 `HHI_ATG_E9=0` 回到无 E9 标记的 Current 路径，正式耗时使用独立重训练程序。解码器按 SPS 选择，不依赖编码端环境。旧程序无法识别 S8 新流，应报错退出。控制检查覆盖有效选择、非法编号、前导零、冲突、各代标记、普通与分析解码、旧程序拒绝未知标记。

## 二　模式和标记

|编号|运行名|程序和选择|mode|标记|
|---|---|---|---:|---|
|0|Current|重训练独立参考|原始程序|无|
|1|E85-M|CP3，HHI_ATG_E85=5|11|0xe855|
|2|S3-8|S3，HHI_ATG_E9=8|19|0xe918|
|3|S8-10|S8，HHI_ATG_E9=10|21|0xe91a|
|4|S8-11|S8，HHI_ATG_E9=11|22|0xe91b|
|5|S8-12|S8，HHI_ATG_E9=12|23|0xe91c|
|6|S8-13|S8，HHI_ATG_E9=13|24|0xe91d|

S8 编码启动含 `ATG E9 encoder compiled=10 revision=S8` 和表中的 mode。S8 解码启动含 `revision=S8 source=SPS`，读取后显示对应的 E9 profile 10、11、12 或 13。S3 显示 `revision=S3`，CP3 显示 `revision=CP3`。E8.4 额外公共提速关闭。方法 6 专作信息来源和硬件代价对照，本次六档同核计时未含它。

'''
    write(d/'09_build.md',block+end)
    data=rows(part/'s8_means.csv')
    rate='|窗口|方法|参考|Y|U|V|6:1:1|\n|---|---|---|---:|---:|---:|---:|\n'
    ledger='|范围|方法|参考|Y|U|V|6:1:1|状态|\n|---|---|---|---:|---:|---:|---:|---|\n'
    for v in data:
        if not v['method'].startswith('s8_')or v['reference']not in ('Current','E85-M','s3_synth'):continue
        line='|'+groups[v['scope']]+'|'+N[v['method']]+'|'+N[v['reference']]+'|'+values(v)+'|'
        if v['scope']=='CE32':rate+=line+'\n'
        ledger+=line+v['sequences']+' 片四点齐，固定路径写出及原生解码|\n'
    test='开发用五条 C/E 各 32 帧，对四个 QP 直接积分。三个输入分支都以共同的基础预测为截距。以下为相对 S3-8 的独立比较。相加对照采用两个专用分支响应之和再扣除 S3-8 的响应。它依赖近似的条件独立假设。均值和三路融合则使用凸组合。\n\n|策略|相对 S3-8|节省片名数|\n|---|---:|---:|\n'
    ix={x['method']:x for x in rows(part/'union/union_means.csv')if x['scope']=='CE32dev'and x['reference']=='s3_synth'}
    for k,y in [('independent','独立相加'),('gated','按语法取单分支'),('joint','联合学习'),('average','标记与配准等权'),('fused','三路融合'),('gated_hi','按语法取单分支，高档'),('joint_hi','联合学习，高档'),('fused_hi','三路融合，高档')]:
        q=ix['u8_'+k];test+=f"|{y}|{pct(q['bd_611_pct'])}|{q['wins']}/5|\n"
    test+='\n只为联合中档、三路融合两档和独立标签选定可运行标记。保留位置在算法、特征和输入清单冻结后打开。下表把七条 C/E 各 32 帧合报，每片四点直接积分。'
    clock='相同重建工作量，各自解自己的短码流。沿用 S3 的两批四点位置，同轮独立重训练 Current、CP3、S3-8、S8-10、S8-11、S8-12。固定逻辑核 10，关闭额外公共提速。各版本预热后六轮轮换，每个方法每个工作点占过六个位置。每次核验程序和码流摘要、模式与逐帧哈希。每点取 CPU 秒中位数，再求和除以同批 Current。两批分别评价。\n\n|范围|方法|CPU 秒|相对 Current|最高单点|\n|---|---|---:|---:|---:|\n'
    for tag,panel in [('三帧','pilot8'),('32 帧','long8')]:
        for v in rows(part/panel/'means.csv'):
            clock+=f"|{tag}|{v['method']}|{float(v['seconds']):.4f}|{float(v['pct_Current']):.2f}%|{float(v['peak']):.2f}%|\n"
    clock+='\n'+(t/'clock8.md').read_text().strip()
    text=(t/'fusion8.md').read_text().replace('@SCREEN@',test).replace('@RATE@',rate).replace('@CLOCK@',clock)
    write(d/'08_fusion.md',text+'\n\n'+end)
    write(d/'07_sources.md',(t/'session8.md').read_text().replace('首个有效亮度变换单元','首个 TU 的亮度分量有效时'))
    write(part/'README.md','''# E9.4–8　多源表示的结果明细

[信息来源与消融](../../../atg_e9/07_sources.md) · [理论与原生结果](../../../atg_e9/08_fusion.md) · [源码及预检](../../../atg_e9/09_build.md) · [程序记录](catalog.json) · [预留数据和参数摘要](freeze.json)

统一 LB_HIGH、QP22/27/32/37、步长 1。复用历史固定决策的原始重训练 Current，E85-M 的标记与载荷独立写出。CE3、B3 各两条三帧，CE32 为七条 C/E 各 32 帧。CE32dev 为先前五条开发位置。两片保留位置已用于 S2、S3 的历史检查。MarketPlace 10 位三帧单点与四点曲线分列。未纳入未齐的 RitualDance 以及正式全帧实验。

- [逐序列逐 QP](s8_points.csv) · [直接曲线](s8_curves.csv) · [均值](s8_means.csv) · [分组](s8_class.csv) · [单点替换](s8_qp.csv) · [替换均值](s8_qp_means.csv) · [分段](s8_pieces.csv) · [单点](market.csv)。逐点表含净位数、文件总位数、码率、逐分量 PSNR、Current 同点、M 的位数、源窗及哈希。共 396 个方法点、396 条配对曲线、1,584 个替换。分段时间按窗口内帧号从 0 计，两端包含。替换只换单一 QP，不可把四项相加。按项目 PCHIP 分量积分和 6:1:1 汇总，片名等权，正号表示回退。
- [原生编码复核](native.csv) · [逐窗解码与 Current 样本比对](s8_verification.csv) · [控制检查](gates8.csv) · [表项](table8.csv) · [S3 包独立构建记录](build_S3.csv)。reference 为原始 Current，offline 表示该表没有配对的本轮原生收据，rewritten_decoded 为独立重写后原生解码，native_exact 为原生编码完整文件吻合。复核表的 sec 是校验时读取的秒数，不参加性能统计。
- [三帧原始计时](pilot8/all.csv) · [逐点](pilot8/points.csv) · [汇总](pilot8/means.csv) · [32 帧原始计时](long8/all.csv) · [逐点](long8/points.csv) · [汇总](long8/means.csv)。每批 144 条，解码程序为普通 DecoderApp。计时与幅值拟合、编译和原生编码隔离。
- 开发对照分为 [S4 累积误差](score/score_means.csv)、[S5 配准](warp/warp_means.csv)、[S6 区域标记](tree/tree_means.csv)、[S7 幅值](frequency/frequency_means.csv)、[S8 联合](union/union_means.csv)。各目录的 points、curves、qp 和 means 后缀分别给出逐点、直接曲线、单点替换与片名均值。使用临时标记计入净位数，不是原生模式的交付标记。S5、S6 高档在对应消融中直接与 S3-9 配对；S8 的各预算统一与 S3-8 比较。不同组不得相加。
- [S5 开发观测](diagnostic/compare5_main.csv) · [S6 开发观测](diagnostic/compare6_main.csv) · [幅值风险集](diagnostic/risk.csv) · [分语法价格](diagnostic/prices.csv)。价格按各自动态区间分段统计，对 M 的节省为正。归属随上下文顺序变化，未把它解释成可加的净码流收益。
'''.replace('；','。'))
    links('part3','08_fusion.md','E9.4–8　多源预测与原生核验','LB_HIGH，QP22/27/32/37，步长 1。七片 32 帧和四片三帧完整。MarketPlace 三帧 QP37 为单点。RitualDance 八帧组未纳入，无全帧结果。\n\n'+ledger,'S8-10、11、12、13 各自 45 个窗口、947 帧核验。七条 C/E 的 32 帧组相对 Current 分别为 −2.09003%、−2.14600%、−2.25000% 和 −2.05489%。两条 B 三帧独立统计。')
    insert(d/'README.md','当前仅有阶段证据','[累积误差、运动对齐、标签和幅值](07_sources.md) · [S8 构建和交接](09_build.md)','07_sources.md')
    insert(baseD/'README.md','- [E9　统一','- [E9.4–7　信息来源与消融](atg_e9/07_sources.md) · [E9.8 构建与交接](atg_e9/09_build.md)','atg_e9/07_sources.md')
if __name__=='__main__':documents()

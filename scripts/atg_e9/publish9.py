from record9b import *
names={'s9_node64':'S9-17','s9_adaptive':'S9-16','s9_early':'S9-15','s9_pressure':'S9-14','s8_joint':'S8-10','s8_fused':'S8-11','s8_fused_hi':'S8-12','s3_synth':'S3-8','Current':'Current','E85-M':'E85-M'}
groups={'CE3':'C/E 三帧','B3':'B 三帧','CE32':'C/E 32 帧'}
def encodes():
    path=r/'encodeCPU9'
    data=rows(path/'all.csv');agg=rows(path/'means.csv')
    assert len(data)==8 and len(agg)==4 and len({x['output']for x in data})==1
    for v in data:
        d0=path/(v['round']+'-'+v['position']+'-'+v['method'])
        assert sha(d0/'stream.bin')==v['stream']and sha(d0/'enc.log')==v['log']
        assert sha(d0/'rec.yuv')==sha(d0/'decoded.yuv')==v['output']
        assert v['core']=='10'and int(v['bits'])==count((d0/'stream.bin').read_bytes())
    s='另对 BasketballPass 96、两帧、QP37 作 D 类编码端快速核验。单核 10，四个独立程序按正序和反序执行，均有重建及逐帧哈希复核。只用于检查编码器开销，不进入 B/C/E 收益评价。'
    s+=('全批在同一次主机启动内完成。'if len({x['boot']for x in data})==1 else '存在主机重启，各次计时不在同一启动区间，结果仅供排查。')
    s+='\n\n|方法|正序 CPU 秒|反序 CPU 秒|平均相对 Current|净位数|\n|---|---:|---:|---:|---:|\n'
    for v in agg:
        a,b=[x for x in data if x['method']==v['method']]
        assert a['stream']==b['stream']and int(a['position'])+int(b['position'])==3
        proof_same(.5*(float(a['cpu_sec'])+float(b['cpu_sec'])),v['mean_sec'])
        proof_same(100*float(v['mean_sec'])/float(agg[0]['mean_sec']),v['pct_Current'])
        s+=f"|{v['method']}|{float(a['cpu_sec']):.3f}|{float(b['cpu_sec']):.3f}|{float(v['pct_Current']):.2f}%|{v['bits']}|\n"
    for f in ('means.csv','all.csv'):cp(path/f,part/'encode'/f)
    return s+'\n这项两帧检查无法估计复杂运动、长参考链或正式全帧编码时间。'
def publish():
    end=(d/'09_build.md').read_text().split('## 三　脚本需求交接单')[1]
    for u,v in [('E98','E99'),('09_build.md','11_build.md'),('E9-S8-HHI.zip 及配套 S3','E9-S9-HHI.zip 及配套 S8、S3'),('0 至 6','0 至 7'),('3 至 6 对 0、1、2','4 至 7 对 0、1、2、3'),('七方法 336 点','八方法 384 点')]:end=end.replace(u,v)
    end='## 三　脚本需求交接单'+end
    write(d/'11_build.md','''# E9.9　编译、方法身份及回退

## 一　构建

S9 源码冻结在隔离工作树 `runs/atg_e9_20261217/versions/S9/HHI`。独立包 `E9-S9-HHI.zip`，纯源码包 `E9-S9-source-only.zip`。新建空目录后解压完整包，进入 HHI，先运行 `sha256sum -c --quiet E9-SHA256SUMS`，再运行 `make -j`。清单 1,371 个输入，摘要 `2e6b68e84447210efcba0ddf07118473a0c4ed8f8382a56b2d8311b23fd44225`。参考环境为 Linux x86-64、GCC 11.4、CMake 3.22、AVX2、Release，关闭 LTO。默认构建普通程序及分析器。源代码、短流和构建程序只作本地交接。

控制头 `source/Lib/CommonLib/Atg85Config.h` 中 `JVET_BJUT_ATG_E9` 默认为 14。将其编译为 0 可关闭 E9 标记。清除所有 HHI_ATG 环境项后只设一种模式。仅设 `HHI_ATG_E9=0` 退回 Current 路径，计时用原始重训练参考程序。额外公共提速均关闭。兼容性用独立的旧流比对和模式开关检查。计算效率核验应使用同一 CPU 与额定构建参数，不能用禁用查询后速度变慢的实验程序代替 Current。

## 二　方法表

|编号|方法|程序和运行环境|mode|SPS 标记|
|---|---|---|---:|---|
|0|Current|原始重训练程序|原始程序|无|
|1|E85-M|CP3，HHI_ATG_E85=5|11|0xe855|
|2|S3-8|S3，HHI_ATG_E9=8|19|0xe918|
|3|S8-12|S8，HHI_ATG_E9=12|23|0xe91c|
|4|S9-14|S9，HHI_ATG_E9=14|25|0xe91e|
|5|S9-15|S9，HHI_ATG_E9=15|26|0xe91f|
|6|S9-16|S9，HHI_ATG_E9=16|27|0xe920|
|7|S9-17|S9，HHI_ATG_E9=17|28|0xe921|

S9 默认编译对应 `ATG E9 encoder compiled=14 revision=S9` 加表列 mode。解码端读出对应 E9 profile。旧版本程序不得接收不认识的新码流。S3、S8 的原程序分别显示 `revision=S3` 和 `revision=S8`。CP3 单独显示 `revision=CP3` 和 E8.5 profile 5。站点如改编译默认值，应相应核验启动行。复核资料见[结果目录](../results/atg_e9_20261217/part4/README.md)。

'''+end)
    ledger='|范围|方法|参考|Y|U|V|6:1:1|状态|\n|---|---|---|---:|---:|---:|---:|---|\n'
    rate='|窗口|方法|参考|Y|U|V|6:1:1|\n|---|---|---|---:|---:|---:|---:|\n'
    for v in rows(part/'s9_means.csv'):
        if v['reference']not in ('Current','E85-M','s3_synth','s8_fused_hi') or not v['method'].startswith('s9_'):continue
        line='|'+groups[v['scope']]+'|'+names[v['method']]+'|'+names[v['reference']]+'|'+values(v)+'|'
        if v['scope']=='CE32' and v['reference']!='s3_synth':rate+=line+'\n'
        ledger+=line+v['sequences']+' 片四点齐，原生解码|\n'
    check=rows(part/'node/interval.csv')
    assert len(check)==3788 and max(abs(float(v['loss_difference']))for v in check)<7.76082
    bound='穷举了 64 至 510 的全部宽度和由行对称性得到的 256 个小区间参数。独立写出器对上述两路分别输出 24 位和 32 位，累计价格为 8 位和 25.9943534369 位，差额为 9.9943534369 位。在 S9 四档对 S8-12 的 3,788 个逐帧比较中，绝对差额最大 7.76081 位，出现在 FourPeople 96、QP32、窗内索引 5 的 S9-14。'
    clock='两组分别测量。固定逻辑核 10，各程序预热，六轮交替，方法的执行位置完整轮换。CPU 秒按每点中位数再求和。同一批每个工作点的原始重训练 Current 作分母，关闭额外公共提速。仅计普通解码器。每次均检查文件摘要、程序标识及逐帧 MD5。\n\n|范围|程序|CPU 秒|相对 Current|最高单点|\n|---|---|---:|---:|---:|\n'
    for label,k in [('三帧','pilot9'),('32 帧','long9')]:
        check_clock(part/k)
        for v in rows(part/k/'means.csv'):
            clock+=f"|{label}|{v['method']}|{float(v['seconds']):.4f}|{float(v['pct_Current']):.2f}%|{float(v['peak']):.2f}%|\n"
    clock+='''
S9-14 和 S9-16 在 32 帧组均未达到 105%。RaceHorsesC QP22 的解码时间分别为 2.9115 秒和 2.8830 秒，相比同轮 S8-12 的 3.0790 秒缩短约 5.44% 和 6.37%。最高点仍比 Current 多 10.24% 和 9.16%。该点 31 张帧间图共 151,197 次节点访问。两种策略分别批准 38,224 和 27,305 次高档路径，比例为 25.28% 和 18.06%。按上限计的附加表项分别降至 S8-12 的 36.05% 和 23.09%。这些比例不表示整机耗时能按相同比例下降。

'''+encodes()
    body=(t/'budget-note.md').read_text().replace('@BOUND@',bound).replace('@RATE@',rate).replace('@CLOCK@',clock)
    write(d/'10_budget.md',body+'\n\n'+end)
    write(part/'README.md','''# E9.9　节点准入与有限区间价格

[模型与验证](../../../atg_e9/10_budget.md) · [构建和脚本交接](../../../atg_e9/11_build.md) · [身份](catalog.json) · [冻结记录](freeze.json)

LB_HIGH，QP22、27、32、37，步长 1。CE3 和 B3 各两条三帧，CE32 七条各 32 帧。独立列 MarketPlace 三帧 QP37。未包含尚在验证的 RitualDance 八帧组。未运行正式全帧实验。参考和训练范围与 S8 相同。S9-14 为 pressure，S9-15 为 early，S9-16 为 adaptive，S9-17 为 node64。

- [逐序列逐 QP](s9_points.csv) · [四点曲线](s9_curves.csv) · [分组均值](s9_means.csv) · [类别](s9_class.csv) · [单点替换](s9_qp.csv) · [替换均值](s9_qp_means.csv) · [分段](s9_pieces.csv) · [单点](market.csv)。共 440 个方法点、462 条直接曲线、1,848 个单点替换。逐点含净位数、文件总位数、总码率、质量、Current、M、哈希及来源。先对 Y/U/V 在各自公共区间积分，再取 6:1:1，按片名等权。替换值不相加。分段从 0 计，两端包含。reference 为 Current，offline 无本表配对收据，rewritten_decoded 为重放后原生解码，native_exact 为原生编码完整字节吻合。
- [逐位预算消融](budget/budget_means.csv) · [费用计数](budget/charges.csv) · [逐节点消融](node/node_means.csv) · [按窗口核验](node/checked.csv) · [访问类型](node/visits.csv)。子目录内的 points、curves、qp 按同一前缀列出全部开发结果。只在正式研究标记下检查新解码器。开发阶段预留组和 MarketPlace 仅用于核对计数，未加入开发 BD-rate。charged 是按名义表项上限记账，未使用的零散预算可能被舍弃。硬件和 CPU 时间须另测。
- [逐帧价格和原始子流](node/interval.csv) · [达到上界的构造](node/sharp.csv)。不含 SPS 和转义，负号表示候选更短。参照为 S8-12。
- [S9 原生编码](native.csv) · [逐窗解码](s9_verification.csv) · [S8 旧流复核](compat9.csv) · [模式检查](gates9.csv) · [上代独立构建](build_S8.csv)。
- [三帧解码](pilot9/all.csv) · [逐点](pilot9/points.csv) · [汇总](pilot9/means.csv) · [32 帧解码](long9/all.csv) · [逐点](long9/points.csv) · [汇总](long9/means.csv)。各 144 项 CPU 计时，核验收据的 sec 不用作计时。D 类两帧仅作[编码开销检查](encode/all.csv)与[汇总](encode/means.csv)。
''')
    links('part4','10_budget.md','E9.9　预测预算和载荷价格界','LB_HIGH，步长 1，QP22/27/32/37。四片三帧和七片 32 帧，MarketPlace 单点另列。D 只核验时间。无正式全帧结果。\n\n'+ledger,'S9-14 与 S9-16 对 Current 的七片 32 帧结果为 −2.20501% 和 −2.16278%，同核长窗时间为 105.87% 和 105.36%。3,788 组逐帧区间价格检查和独立极端行构造均通过。')
    insert(d/'README.md','当前仅有阶段证据','[S9 构建与脚本预检](11_build.md)','11_build.md')
    insert(baseD/'README.md','- [E9　统一','- [E9.9　源码与脚本预检](atg_e9/11_build.md)','atg_e9/11_build.md')
if __name__=='__main__':publish()

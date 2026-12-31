from record10 import *
N={'s10_metadata':'S10-21','s10_range':'S10-19','s10_pair':'S10-18','s10_pairLite':'S10-20','s9_pressure':'S9-14','s9_adaptive':'S9-16','s8_fused_hi':'S8-12','s3_synth':'S3-8','Current':'Current','E85-M':'E85-M'}
groups={'CE3':'C/E 三帧','B3':'B 三帧','CE32':'C/E 32 帧'}
def publish():
    a=rows(part/'s10_means.csv')
    trade=rows(part/'long10/means.csv')
    end=(d/'11_build.md').read_text().split('## 三　脚本需求交接单')[1]
    for h,z in [('test_ATG_E99_LB_BCE','test_ATG_E910_LB_BCE'),('11_build.md','13_build.md'),('E9-S9-HHI.zip 及配套 S8、S3','E9-S10-HHI.zip 及配套 S9、S8')]:end=end.replace(h,z)
    instructions='''# E9.10　源码、运行控制与脚本交接

## 一　编译和恢复基准

独立构建输入存于隔离工作树 `runs/atg_e9_20261217/versions/S10/HHI`。完整包 `E9-S10-HHI.zip`，仅源码包 `E9-S10-source-only.zip`。构建清单 1,372 项，摘要 `296722b5f1713cf015d19c5814c85a6288d00918f8a02aae491668b65c08cae9`。解压至新目录，进入 HHI，执行 `sha256sum -c --quiet E9-SHA256SUMS` 后运行 `make -j`。本机为 Linux x86-64、GCC 11.4、Release、AVX2、LTO 关闭。无需训练记录。包内保留普通及分析器构建。

`source/Lib/CommonLib/Atg85Config.h` 的 `JVET_BJUT_ATG_E9` 默认 18，设为 0 后不识别 E9 实验流。运行前清除 HHI_ATG 各版本环境变量，再仅设置所选一项。仅设 `HHI_ATG_E9=0` 恢复无 E9 标记路径，确认 mode 为 0。速度基线用独立重训练程序。关闭额外公共提速。解码端使用 SPS 标记选择固定表，未识别标记须拒绝。

## 二　方法表

|编号|方法|程序与环境|mode|SPS|
|---|---|---|---:|---|
|0|Current|独立重训练参考|原版|无|
|1|E85-M|CP3，HHI_ATG_E85=5|11|0xe855|
|2|S8-12|S8，HHI_ATG_E9=12|23|0xe91c|
|3|S9-14|S9，HHI_ATG_E9=14|25|0xe91e|
|4|S10-18|S10，HHI_ATG_E9=18|29|0xe922|
|5|S10-19|S10，HHI_ATG_E9=19|30|0xe923|
|6|S10-20|S10，HHI_ATG_E9=20|31|0xe924|
|7|S10-21|S10，HHI_ATG_E9=21|32|0xe925|

S10 编码器显示 `compiled=18 revision=S10` 加表列 mode。新解码器按标记显示对应 profile。旧版本预期为 `revision=S8`、`revision=S9` 或 `revision=CP3`。改变编译默认值时应同步核查启动信息。各模式的程序指纹、标记及复核记录见[数据目录](../results/atg_e9_20261217/part5/README.md)。

'''
    write(d/'13_build.md',instructions+'## 三　脚本需求交接单'+end)
    rate='|窗口|方法|参考|Y|U|V|6:1:1|\n|---|---|---|---:|---:|---:|---:|\n'
    ledger='|窗口|方法|参考|Y|U|V|6:1:1|完整性|\n|---|---|---|---:|---:|---:|---|\n'
    for z in a:
        if z['reference']not in ('Current','E85-M','s8_fused_hi','s9_pressure')or not z['method'].startswith('s10_'):continue
        line='|'+groups[z['scope']]+'|'+N[z['method']]+'|'+N[z['reference']]+'|'+values(z)+'|'
        if z['scope']=='CE32'and z['reference']!='s9_pressure' or z['scope']=='B3'and z['reference']=='Current':rate+=line+'\n'
        ledger+=line+z['sequences']+' 片四点齐，固定决策重写及原生解码|\n'
    clock='相同逻辑核 10，按各自码流解码并核验程序、模式、全文件摘要及每帧哈希。每批四个点，预热后六个方法执行六轮，每个方法在每个点经历六种顺序位置。逐点 CPU 秒取中位数，按相同工作量求和后再除以独立重训练 Current。未将公共优化计入算法节省。\n\n|范围|版本|CPU 秒|相对 Current|最高单点|\n|---|---|---:|---:|---:|\n'
    for label,key in [('三帧','pilot10'),('32 帧','long10')]:
        check_clock(part/key)
        for z in rows(part/key/'means.csv'):
            clock+=f"|{label}|{z['method']}|{float(z['seconds']):.4f}|{float(z['pct_Current']):.2f}%|{float(z['peak']):.2f}%|\n"
    clock+='\n'+(t/'clock10.md').read_text().strip()
    text=(t/'stencil10.md').read_text().replace('@RATES@',rate).replace('@TIMES@',clock)
    text=text.replace('为何调整观测而非只减少查表','为何要调整观测范围')
    write(d/'12_stencil.md',text+'\n\n## 五　脚本需求交接单'+end)
    write(part/'README.md','''# E9.10　按前缀选择观测范围

[报告及限制](../../../atg_e9/12_stencil.md) · [方法控制与交接](../../../atg_e9/13_build.md) · [程序身份](catalog.json) · [冻结记录](freeze.json)

LB_HIGH、QP22/27/32/37、步长 1。S10-18、19、20、21 在表中依次用 s10_pair、s10_range、s10_pairLite、s10_metadata。CE3 和 B3 各两条三帧。CE32 七条各 32 帧。另列 MarketPlace 三帧 QP37。没有正式全帧或未齐的 RitualDance 独立点。

- [逐序列逐 QP](s10_points.csv) · [直接曲线](s10_curves.csv) · [均值](s10_means.csv) · [类别](s10_class.csv) · [单点替换](s10_qp.csv) · [替换均值](s10_qp_means.csv) · [分段](s10_pieces.csv) · [单点](market.csv)。440 个方法点、495 条直接曲线、1,980 个单点替换。净位数按 HHI 排除画面哈希 SEI，文件总位数另列。原始重训练 Current 的质量及码率随行给出。PCHIP 在每个分量的公共质量区间分别积分，6:1:1 后按片名等权。单点替换仅用于解释影响，不能求和。分段从 0 计、首尾均包含。
- [标签与高档的分配方式](coarse/coarse_means.csv) · [计数](coarse/usage.csv) · [参考采样对照](stencil/stencil_means.csv) · [计数](stencil/usage.csv)。同目录 points、curves、qp 均保留。消融表中 charged 是名义查表上限，不能替代实际 CPU 时间。每个开发对照只用早期四组窗口计价。保留组只登记固定选择后的计数和结果。
- [实际字段](fields.csv) · [表项和大小](table10.csv) · [模式检查](gates10.csv) · [原生编码](native.csv) · [逐窗解码](s10_verification.csv) · [S9 独立构建](build_S9.csv)。reference 为原始 Current，offline 为该表未附配对回执，rewritten_decoded 为固定路径重写后原生解码，native_exact 为独立编码逐字节匹配。
- [三帧同核记录](pilot10/all.csv) · [逐点](pilot10/points.csv) · [汇总](pilot10/means.csv) · [32 帧同核记录](long10/all.csv) · [逐点](long10/points.csv) · [汇总](long10/means.csv)。各 144 份，单次验证过程的 sec 不进入同核结论。
''')
    links('part5','12_stencil.md','E9.10　按前缀选择参考图观测范围','LB_HIGH，四个 QP，四片三帧及七片 32 帧。MarketPlace 单点另列。未纳入独立八帧组。无全帧结果。\n\n'+ledger,'双参考主档和轻量档对重训练 Current 的七片 32 帧组为 −2.16174% 与 −2.13118%，各 45 个短窗解码核验。32 帧计时为 '+ '、'.join(z['method']+' '+format(float(z['pct_Current']),'.2f')+'%'for z in trade if z['method'].startswith('S10-'))+'。')
    insert(d/'README.md','当前仅有阶段证据','[S10 源码及脚本交接](13_build.md)','13_build.md')
    insert(baseD/'README.md','- [E9　统一','- [E9.10　源码及脚本交接](atg_e9/13_build.md)','atg_e9/13_build.md')
if __name__=='__main__':publish()

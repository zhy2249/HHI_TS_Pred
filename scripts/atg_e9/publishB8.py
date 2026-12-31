from recordB8 import *
from collections import defaultdict
def rounded(k):return f'{float(k):.3f}%'
def publish():
    extra=rows(r/'extra10/comparison.csv');assert len(extra)==16
    for scope in ['bq','ra']:
        a=[v for v in extra if v['scope']==scope]
        assert len(a)==8 and len({x['output']for x in a})==1
        for x in a:
            f=r/'extra10'/x['case']/x['method']/'stream.bin'
            assert sha(f)==x['sha256']and count(f.read_bytes())==int(x['bits'])and int(x['checked'])==3
    cp(r/'extra10/comparison.csv',part/'alternate.csv')
    line='|方法|对 Current 的 Y|U|V|6:1:1|对 M 的 6:1:1|\n|---|---:|---:|---:|---:|---:|\n'
    ledger='|方法|参考|Y|U|V|6:1:1|状态|\n|---|---|---:|---:|---:|---:|---|\n'
    a=rows(part/'B8/ritual_means.csv')
    for v in a:
        if v['reference'] not in ['Current','E85-M'] or v['method']=='Current':continue
        ledger+='|'+v['method']+'|'+v['reference']+'|'+values(v)+'|四点齐，固定路径写出，解码核验|\n'
        if v['reference']=='Current':
            second=next((pct(x['bd_611_pct'],4) for x in a if x['reference']=='E85-M'and x['method']==v['method']),'同版')
            line+='|'+v['method']+'|'+'|'.join(pct(v[c],4)for c in BD)+'|'+second+'|\n'
    short='|前缀帧数|Current 首帧占比|E85-M|S8-12|S9-14|S10-18|S10-20|\n|---:|---:|---:|---:|---:|---:|---:|\n'
    q=rows(part/'B8/prefix_curves.csv')
    for n in range(1,9):
        g={x['method']:x for x in q if int(x['frames'])==n}
        assert len(g)==19
        short+=f"|{n}|{float(g['E85-M']['idr_share_pct']):.2f}%|"+'|'.join(pct(g[nm]['bd_611_pct'],4)for nm in ['E85-M','S8-12','S9-14','S10-18','S10-20'])+'|\n'
    def clock(sub):
        check_clock(part/sub)
        txt='|方法|四点 CPU 秒|相对 Current|最高单点|\n|---|---:|---:|---:|\n'
        for z in rows(part/sub/'means.csv'):
            txt+=f"|{z['method']}|{float(z['seconds']):.4f}|{rounded(z['pct_Current'])}|{rounded(z['peak'])}|\n"
        return txt
    study=(t/'hold_note.md').read_text().replace('@RESULTS@',line).replace('@PREFIX@',short).replace('@TIMES@',clock('ritual10'))
    study=study.replace('它用于控制','本表后五列为相对 Current 的四点加权结果。此法用于控制')
    study=study.replace('逐片四点积分','同一片名的四点积分')
    write(d/'15_ritual.md',study)
    slow=clock('long12')+'''
候选相对重新链接的 F12-0 分别少 0.0375 秒和 0.0365 秒，相对实际交付的 S10-20 却分别多 0.0030 秒和 0.0040 秒。S10-20 本轮对 Current 为 105.154%，先前独立计时为 105.074%。本次保留原版，不把相对变慢的链接对照所得的差额计入算法改善，也不以这两个快捷路径替换正式候选。
'''
    combined='''以下各列是相同参考下的独立短窗成绩。B 三帧含两个片名，B 八帧含一条独立片名。C/E 32 帧含七片。表内没有混合平均。解码时间是各自对同轮 Current 的比例，最后两列均与 S8-12、S9-14、S10 两档共同出现在相应计时组。

|方法|B 三帧|B 八帧|C/E 32 帧|B 八帧时间|C/E 32 帧时间|
|---|---:|---:|---:|---:|---:|
'''
    cv=rows(outD/'part5/s10_means.csv')
    keys={'E85-M':'E85-M','S8-12':'s8_fused_hi','S9-14':'s9_pressure','S10-18':'s10_pair','S10-20':'s10_pairLite'}
    for nm,raw in keys.items():
        bd=lambda entries,scope,name:pct(next(x['bd_611_pct']for x in entries if x['scope']==scope and x['method']==name and x['reference']=='Current'),4)
        cpu=lambda f:rounded(next(x['pct_Current']for x in rows(f) if x['method']==nm))
        combined+='|'+nm+'|'+'|'.join([bd(cv,'B3',raw),bd(a,'B8',nm),bd(cv,'CE32',raw),cpu(part/'ritual10/means.csv'),cpu(outD/'part5/long10/means.csv')])+'|\n'
    combined+='''
另用已有三帧 QP37 数据进行两个补充核对。BQTerrace 256，LB_HIGH，Current 为 185,232 位，S8-12 与 S10-20 均为 182,976 位，减少 1.21793%。BQMall 400，RA_HIGH，Current 为 89,072 位，两者均为 88,128 位，减少 1.05982%。两点均用各自原生程序解码并核对重建。它们是单点，不能补成缺少的 B 曲线，亦不构成跨配置四点证据。
'''
    text=(t/'recommend.md').read_text().replace('@CANDIDATES@',combined).replace('@LAYOUT@',slow)
    hand='''## 四　脚本需求交接单

```text
请按 scripts/README_批量测试规范.md 进行预检。
1. 轮次与源码　test_ATG_E9_confirm_LB_BCE，HHI_TS_pred，codex/atg-e9-lab 文档分支，使用本地独立重训练 Current、CP3、E9-S8-HHI.zip、E9-S10-HHI.zip，参照 docs/experiments/atg_e9/16_review.md 及 09_build.md、13_build.md 的指纹。
2. 方法与顺序　0 Current 独立重训练参考。1 CP3，HHI_ATG_E85=5，revision=CP3，mode=11。2 S8-12，HHI_ATG_E9=12，revision=S8，mode=23，SPS 0xe91c。3 S10-20，HHI_ATG_E9=20，revision=S10，mode=31，SPS 0xe924。清空互斥环境，均关闭公共优化。
3. 对照与通道　重训练 Current 按 retrained_cabac_anchor_20261211 核验，同轮 LBeu1。其它方法 LBeu2，核对模板语义、指令集、编译选项与处理器。直接比较每个方法对 Current 和 E85-M。
4. 测试矩阵　LB_HIGH，NumSignPred=4，起始 0，步长 1，QP22/27/32/37。B 为 MarketPlace 600、RitualDance 600、Cactus 500、BasketballDrive 500、BQTerrace 600。C 为 BasketballDrill 500、BQMall 600、PartyScene 500、RaceHorsesC 300。E 为 FourPeople、Johnny、KristenAndSara 各 600。每方法 48 点，共 192 点。
5. 程序与产物　EncoderApp、DecoderApp，分析器只构建。保留输入和程序摘要、实际参数、净位数和文件字节、画质、逐帧哈希、编解码 CPU 秒及失败记录，关闭观察器。核查基准和各方法重建一致。
6. 写表与回传　每组齐备自动制表，回传 reports/、运行计划、回执及每点核验状态。分别积分 Y/U/V，再按 6:1:1 汇总，十二片名等权。缺点不补，失败曲线不计。
7. 本轮验收　仅离线预检和模拟调度，未经单独授权不得启动正式作业。请回复最小复制清单、无参数运行和汇总命令、输出位置及实际预检结果。
```'''
    write(d/'16_review.md',text+'\n\n'+hand)
    write(d/'14_signalling.md',(t/'side11.md').read_text())
    write(part/'README.md','''# E9　独立片名、信令与复核

[独立八帧组](../../../atg_e9/15_ritual.md) · [主动表示](../../../atg_e9/14_signalling.md) · [实现审查及脚本交接](../../../atg_e9/16_review.md) · [程序身份](catalog.json) · [独立构建 S10](build_S10.csv)

2026-12-17。所有短窗都以完整重训练 Current 和原有配置为参照。Class B 的 RitualDance 从 256 开始连续八帧，步长 1，QP22/27/32/37。原始 Current 从 YUV 编码。其它模式的实际算术流使用同一决策和重建，分别原生解码。无完整十二片名全帧结论。

- [源片段](B8/segment.json) · [Current 逐点收据](B8/ritual_catalog.csv) · [二十种程序与模式逐点](B8/ritual_points.csv) · [直接比较](B8/ritual_curves.csv) · [单序列分量](B8/ritual_means.csv) · [四个替换点](B8/ritual_qp.csv)。各方法对每个指定参考独立积分，从同片段同 QP 比较。替换不是可加贡献。净位数排除哈希 SEI，文件总长度另存。
- [分段](B8/ritual_pieces.csv) · [总位数汇总](B8/net_bits.csv) · [逐代解码](B8/ritual_decoded.csv) · [统一解码器](B8/single_decoder.csv)。逐代解码器收据含 76 个候选点，统一解码器另读包括 Current 的 80 份文件。sec 为校验记录，同核结果另列。
- [原始质量](B8/prefix_original.csv) · [同一流前缀逐点](B8/prefix_points.csv) · [前缀曲线](B8/prefix_curves.csv) · [替换](B8/prefix_qp.csv)。1 至 8 帧有重叠，均重新计算码率与三个分量的平均质量，不是八项独立实验。[其它配置及补充单点](alternate.csv) 单列。
- [B8 计时](ritual10/all.csv) · [逐点](ritual10/points.csv) · [各轮](ritual10/rounds.csv) · [汇总](ritual10/means.csv)。[等价路径检查](speed/decoder.csv) · [同核计时](long12/all.csv) · [逐点](long12/points.csv) · [各轮](long12/rounds.csv) · [汇总](long12/means.csv)。两组均各有 144 条，不能直接套用一组的 Current 秒数到另一组。
- [主动修正逐点](side/act_points.csv) · [直接比较](side/act_curves.csv) · [替换](side/act_qp.csv) · [含前缀代价汇总](side/act_means.csv) · [逐帧回读](side/reads.csv)。表内 hhi_saving 为对 S10-18 的净位数差，和每行 reference 指定的 BD-rate 参照分开。只计固定轨迹的算术读写，未集成原生解码。
'''.replace('，不是八项独立实验','，各前缀不独立'))
    links('part6','15_ritual.md','E9.11–12　独立片名、主动信令与等价实现','独立 B8，RitualDance 256，连续八帧，四个 QP 完整，20 种模式。同一完整流的前缀、另两个三帧单点及主动信令离线消融独立登记。未做正式全帧。\n\n'+ledger,'B8 单片 S8-12 对 Current 为 −1.55019%，S10-18 为 −1.52347%，S10-20 为 −1.51461%。处于既定保留范围。主动信令未纳入原生候选，两项等价改写未超过交付版。')
    insert(d/'README.md','当前仅有阶段证据','[主动修正](14_signalling.md) · [实现审查与预检安排](16_review.md)','14_signalling.md')
    insert(baseD/'README.md','- [E9　统一','- [E9.11–12　实际信令](atg_e9/14_signalling.md) · [等价实现和测试建议](atg_e9/16_review.md)','atg_e9/14_signalling.md')
if __name__=='__main__':publish()

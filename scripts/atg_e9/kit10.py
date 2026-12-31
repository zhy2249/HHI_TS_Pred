from foundation import *
import re
published=w/'docs/experiments/atg_e9'
a='2e6b68e84447210efcba0ddf07118473a0c4ed8f8382a56b2d8311b23fd44225'
b='296722b5f1713cf015d19c5814c85a6288d00918f8a02aae491668b65c08cae9'
names="'s3_synth','s8_fused_hi','s9_pressure','s9_adaptive','s10_pair','s10_range','s10_pairLite','s10_metadata'"
s=(t/'package_s9.py').read_text().replace(a,b).replace('S9','S10').replace('s9_points','s10_points').replace('part4','part5').replace('verify_s9','verify_s10').replace('10_budget.md 11_build.md','12_stencil.md 13_build.md').replace('1371','1372')
s=s.replace("'s3_synth','s8_joint','s8_fused','s8_fused_hi','s9_pressure','s9_early','s9_adaptive','s9_node64'",names)
assert 's10_pairLite' in s
(t/'package_s10.py').write_text(s)
s=(t/'verify_s9.py').read_text()
s=s.replace('part4','part5').replace('gates9.csv','gates10.csv').replace('==154','==194').replace("'pilot9','long9'","'pilot10','long10'").replace("['S9']","['S10']").replace('s9_points','s10_points').replace('s9_verification','s10_verification')
s=s.replace("('s9_pressure','s9_early','s9_adaptive','s9_node64')","('s10_pair','s10_range','s10_pairLite','s10_metadata')")
s=s.replace("rates(d,'s9')","rates(d,'s10')").replace('E9-S9','E9-S10').replace("packaged S9","packaged S10").replace("['budget','node']","['coarse','stencil']")
s=re.sub('    modes=.*','''    modes={'Current':0,'E85-M':0xe855,'s3_synth':0xe918,'s8_fused_hi':0xe91c,'s9_pressure':0xe91e,'s9_adaptive':0xe920,'s10_pair':0xe922,'s10_range':0xe923,'s10_pairLite':0xe924,'s10_metadata':0xe925}''',s)
s=re.sub('            tag=.*','''            tag={'S8-12':'s8_fused_hi','S9-14':'s9_pressure','S10-18':'s10_pair','S10-20':'s10_pairLite'}.get(x['method'],x['method'])''',s)
s=s[:s.index('    old=rows(')]+'''    for v in rows(d/'fields.csv'):
        mode=int(v['tier'])
        typ=v['bucket']
        i=int(v['attribute'])
        assert (typ=='tag'and 74<=i<=105)or(typ=='luma'and mode in (4,7)and i in (0,1,12,32,36,44))or(typ=='two'and mode==7 and i in (4,6,19,20,21,22,23,24,34,35,38,39,41,46,47,61))
    for v in rows(d/'stencil/usage.csv'):
        if v['method']in ('pair','pairLite','range','metadata'):assert int(v['full'])<=int(v['ctus'])*64
    print('E9-S10 release verified')
'''
(t/'verify_s10.py').write_text(s)
if not (r/'clocks/long10/means.csv').exists():sys.exit()
costs={v['method']:float(v['pct_Current'])for v in rows(r/'clocks/long10/means.csv')}
stamp=f"同批四个 32 帧点的 CPU 时间为 Current 的 {costs['S10-18']:.2f}% 和 {costs['S10-20']:.2f}%。单点回退及独立性限制见报告。"
s=(t/'START-S9.md').read_text().replace(a,b).replace('E9-S9','E9-S10').replace('1,371','1,372').replace('verify_s9','verify_s10').replace('E9.9 的冻结实现，默认选择 S9-14','E9.10 的冻结实现，默认选择 S10-18').replace('默认 14，','默认 18，').replace('revision=S9','revision=S10')
s=s.replace('|0xe921|','|0xe921|\n|S10-18|HHI_ATG_E9=18|29|0xe922|\n|S10-19|HHI_ATG_E9=19|30|0xe923|\n|S10-20|HHI_ATG_E9=20|31|0xe924|\n|S10-21|HHI_ATG_E9=21|32|0xe925|')
s=s.replace('HHI_ATG_E9=14 bin/release','HHI_ATG_E9=18 bin/release').replace('s9_pressure.bin','s10_pair.bin')
s=s.split('末行需有本机短流包')[0]+'''末行需要本地短流包。两次独立原生编码采用 RaceHorsesC 224、三帧、QP37。S10-18 为 76,792 位，S10-20 为 76,800 位，净位数排除哈希 SEI。以本机编解码后的日志、文件内容及重建比对为准。

## 材料与范围

[代价与验证](docs/experiments/atg_e9/12_stencil.md) · [编译和回退](docs/experiments/atg_e9/13_build.md) · [复算数据](docs/experiments/results/atg_e9_20261217/part5/README.md)

每个模式已核验 45 份固定决策短流的大部分或全部重建。'''.replace('大部分或全部','全部')+stamp+'这里没有完整全帧结果。包内无原始视频、训练数据或可执行文件。\\n'
(t/'START-S10.md').write_text(s.replace('\\n','\n'))
s=(t/'print9.py').read_text()
j=s.index('exec(source)');k=s.index('    s=(md/name)',j)
s=s[:j]+"""source=source.replace('E9.9','E9.10').replace('按节点分配预测计算','按前缀选择观测范围').replace('−2.2050%','−2.1617%').replace('−1.0475%','−1.0417%').replace('S9-14 对重训练','S10-18 对重训练')
source=source.replace('("S9-14",2.20501,accent)','("S10-18",2.16174,accent)')
source=source.replace('S9-14 对 E85-M 再省 1.11135%。32 帧组解码时间从同轮 S8-12 的 108.48% 降到 105.87%，仍高于 105%。给出单子流区间价格误差的紧界，并记录原生编码和重建检查。','S10-18 相对 E85-M 再省 1.06767%。S10-18 和 S10-20 的"""+stamp+"""')
source=source.replace('准入与计数　　有限区间界　　码率与时间　　构建与预检','条件信息　　观测范围　　实测与代价　　编译与预检')
exec(source)
header=header.replace("09.2","09.10").replace("ATG · E8.5","ATG · E9.10").replace("size:10.5pt,lang","size:10.55pt,lang")
arr=[]
for name,cuts in [('12_stencil.md',['二　信息可用性和实现','三　独立增量与不可获益的情况','四　调用结构和原生解码时间']),('13_build.md',['三　脚本需求交接单'])]:
"""+s[k:]
s=s.replace("name=='10_budget.md'","name=='12_stencil.md'").replace("name=='11_build.md'","name=='13_build.md'").replace('E9-S9','E9-S10').replace("f's9-","f's10-")
(t/'print10.py').write_text(s)

from foundation import *
def gen():
    source=(t/'print3.py').read_text()
    a=source.index('exec(source)')
    source=source[:a]+"""source=source.replace('E9.3','E9.8').replace('块尺度与语法计算分配','多源观测与联合预测').replace('−2.0129%','−2.2500%').replace('−1.0027%','−1.0593%').replace('S3-8 对重训练','S8-12 对重训练')
source=source.replace('(\"S2 中档\",1.96992,ink),(\"S3-8\",2.01291,accent),(\"S3-9\",2.08503,ochre)','(\"S3-8\",2.01291,ink),(\"S8-10\",2.09003,accent),(\"S8-12\",2.25000,ochre)')
source=source.replace('以同轮 Current 为 100%，S3-8 三帧与 32 帧组分别为 104.57% 与 104.55%。S3-9 为 104.82% 与 105.09%。两档均有低 QP 点超过 107%。','高档融合相对 E85-M 再省 1.15676%，相对 S3-8 再省 0.24208%。32 帧组解码时间为 Current 的 108.22%，尚未达到 105%。上述曲线为固定决策整数写出，原生编码单点另列。')
source=source.replace('第一章　模型与实验　　　　第二章　构建与预检','第一章　诊断　　第二章　融合与代价　　第三章　构建与预检')
"""+source[a:]
    j=source.index('for name,cuts in ');k=source.index('    s=(md/name)',j)
    source=source[:j]+"""for name,cuts in [('07_sources.md',['二　两张参考图上的运动对齐','四　按幅值门限进行条件预测']),('08_fusion.md',['二　融合权重和可检验界','三　可执行的表示和编解码顺序','四　消融与实际证据','五　开销与可替代项']),('09_build.md',['三　脚本需求交接单'])]:
"""+source[k:]
    source=source.replace('06_relative.md','08_fusion.md').replace('05_build.md','09_build.md').replace('E9-S3','E9-S8').replace("f's3-","f's8-").replace('\"09.3\"','\"09.8\"').replace('ATG · E9.3','ATG · E9.8').replace('size:11.2pt,lang','size:10.6pt,lang')
    source=source.replace("    arr.append(z)","    if name=='08_fusion.md':z=z.replace('只为联合中档、',' #pagebreak(weak:true)\\n只为联合中档、')\n    arr.append(z)")
    (t/'print8.py').write_text(source)
    mark='b9886891f35e4f71b0f665e247f5c52800902b4659996bd0b7b87893fe1a0cbb'
    old='03ddebae7bac656a0ec89037f5f4a09dac3fdaea1984007097b330a14a61b382'
    v=(t/'verify_s3.py').read_text().replace('part2','part3').replace('gates3.csv','gates8.csv').replace('==84','==118')
    v=v.replace("'pilot3','long3'","'pilot8','long8'").replace("['S3']","['S8']").replace('s3_points','s8_points')
    v=v.replace("'s2_high':0xe915,","").replace("'s3_rich':0xe919","'s3_rich':0xe919,'s8_joint':0xe91a,'s8_fused':0xe91b,'s8_fused_hi':0xe91c,'s8_leaf':0xe91d")
    v=v.replace("('s3_synth','s3_rich')","('s8_joint','s8_fused','s8_fused_hi','s8_leaf')").replace('270 bitstreams','405 bitstreams').replace('==270','==405').replace('==90','==180')
    v=v.replace('reconstruction.csv','s8_verification.csv').replace("rates(d,'s3')","rates(d,'s8')").replace("E9-S3","E9-S8").replace("packaged S3","packaged S8")
    v=v.replace("'S3-9':'s3_rich','S2-med':'s2_med'","'S8-10':'s8_joint','S8-11':'s8_fused','S8-12':'s8_fused_hi'")
    v=v.replace("    print('E9-S8 release verified')","""    for k in ['score','warp','tree','frequency','union']:
        p=d/k
        x=rows(p/(k+'_points.csv'))
        for m in rows(p/(k+'_means.csv')):
            a={(v['title'],v['name'],int(v['qp'])):v for v in x if v['scope']==m['scope']}
            result=[curve(a,t,m['reference'],m['method']) for t in sorted({j[0]for j in a})]
            assert sum(v['bd_611_pct']<0 for v in result)==int(m['wins']) and len(result)==int(m['sequences'])
            for col in BD:near(m[col],st.mean(z[col]for z in result))
    print('E9-S8 release verified')""")
    (t/'verify_s8.py').write_text(v)
    note=(t/'START-S3.md').read_text().replace('E9-S3','E9-S8').replace('1,369','1,371').replace(old,mark).replace('270 个','405 个').replace('verify_s3','verify_s8')
    note=note.replace('E9.3 的冻结实现，默认选择 S3-8','E9.8 的冻结实现，默认选择 S8-10').replace('默认 8，','默认 10，').replace('revision=S3','revision=S8')
    note=note.replace('|0xe919|','|0xe919|\n|S8-10 联合|HHI_ATG_E9=10|21|0xe91a|\n|S8-11 融合|HHI_ATG_E9=11|22|0xe91b|\n|S8-12 高档|HHI_ATG_E9=12|23|0xe91c|\n|S8-13 标签|HHI_ATG_E9=13|24|0xe91d|')
    note=note.replace('MarketPlace_1920x1080_60fps_10bit_420.yuv','RaceHorses_832x480_30.yuv').replace('classB','classC').replace('MarketPlace.cfg','RaceHorsesC.cfg').replace('MarketPlace 的 10 位','RaceHorsesC 的 8 位')
    note=note.replace('MarketPlace_s160','RaceHorsesC_s224').replace('-fs 160','-fs 224').replace('HHI_ATG_E9=8 bin/release','HHI_ATG_E9=12 bin/release').replace('s3_synth.bin','s8_fused_hi.bin').replace('market-check','native-check')
    note=note.split('末行需有本机短流包')[0]+'''末行需有本机短流包。RaceHorsesC 224 三帧 QP37 两个已独立原生编码的点为 S8-10 的 76,848 位和 S8-12 的 76,776 位，均排除 MD5 SEI。以实际编码决策、解码器哈希和重建文件为准。机器及构建引起的差异应单独登记。

## 文档和限制

[观测和负结果](docs/experiments/atg_e9/07_sources.md) · [联合模型与实际开销](docs/experiments/atg_e9/08_fusion.md) · [交接](docs/experiments/atg_e9/09_build.md) · [数据与复核](docs/experiments/results/atg_e9_20261217/part3/README.md)

S8 为研究对照。四档各 45 个短窗解码已核验，大部分码流来自固定路径的整数重放。三档 32 帧同核解码时间均高于 105%。未启动正式全帧实验。压缩包只含可构建输入和派生核验资料。短流另包，本地保留。
'''
    raw=json.loads((r/'smoke8/lowdelay_RaceHorsesC_s224_f3_q37/s8_fused_hi/request.json').read_text())['command']
    inp=raw[raw.index('-i')+1]
    note=note.replace('classC/RaceHorses_832x480_30.yuv',str(Path(inp).relative_to(Path.home()/'videos')))
    (t/'START-S8.md').write_text(note)
    pack=(t/'package_s3.py').read_text().replace(old,mark).replace('1369','1371').replace('S3','S8').replace('verify_s3','verify_s8').replace('s3_points','s8_points').replace('part2','part3')
    pack=pack.replace("'05_build.md 06_relative.md'","'07_sources.md 08_fusion.md 09_build.md'").replace("'s2_high',","").replace("'s3_rich'):","'s3_rich','s8_joint','s8_fused','s8_fused_hi','s8_leaf'):").replace('==270','==405')
    (t/'package_s8.py').write_text(pack)
if __name__=='__main__':gen()

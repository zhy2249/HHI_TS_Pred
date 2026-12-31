"""Reproducible S9 snapshot without any training-input dependencies."""
from foundation import *
s=(t/'print8.py').read_text()
i=s.index('exec(source)');j=s.index('    s=(md/name)',i)
s=s[:i]+"""source=source.replace('E9.8','E9.9').replace('多源观测与联合预测','按节点分配预测计算').replace('−2.2500%','−2.2050%').replace('−1.0593%','−1.0475%').replace('S8-12 对重训练','S9-14 对重训练')
source=source.replace('(\"S8-10\",2.09003,accent),(\"S8-12\",2.25000,ochre)','(\"S9-14\",2.20501,accent),(\"S8-12\",2.25000,ochre)')
source=source.replace('高档融合相对 E85-M 再省 1.15676%，相对 S3-8 再省 0.24208%。32 帧组解码时间为 Current 的 108.22%，尚未达到 105%。上述曲线为固定决策整数写出，原生编码单点另列。','S9-14 对 E85-M 再省 1.11135%。32 帧组解码时间从同轮 S8-12 的 108.48% 降到 105.87%，仍高于 105%。给出单子流区间价格误差的紧界，并记录原生编码和重建检查。')
source=source.replace('第一章　诊断　　第二章　融合与代价　　第三章　构建与预检','准入与计数　　有限区间界　　码率与时间　　构建与预检')
exec(source)
header=header.replace("09.2","09.9").replace("ATG · E8.5","ATG · E9.9").replace("size:10.5pt,lang","size:10.7pt,lang").replace("size:8.6pt)\\n#show table","size:9.1pt)\\n#show table")
arr=[]
for name,cuts in [('10_budget.md',['二　区间价格与载荷差的严格界','三　短窗证据','四　资源取舍']),('11_build.md',['三　脚本需求交接单'])]:
"""+s[j:]
s=s.replace("name=='08_fusion.md':s=s.split('## 三","name=='10_budget.md':s=s.split('## 五").replace("name=='09_build.md'","name=='11_build.md'").replace("name=='08_fusion.md':z=z.replace('只为联合中档、',' #pagebreak(weak:true)\\n只为联合中档、')","name=='10_budget.md':z=z.replace('另对 BasketballPass',' #pagebreak(weak:true)\\n== 编码端快速核验\\n\\n另对 BasketballPass')").replace('E9-S8','E9-S9').replace("f's8-","f's9-")
(t/'print9.py').write_text(s)
a='b9886891f35e4f71b0f665e247f5c52800902b4659996bd0b7b87893fe1a0cbb'
b='2e6b68e84447210efcba0ddf07118473a0c4ed8f8382a56b2d8311b23fd44225'
methods="'s3_synth','s8_joint','s8_fused','s8_fused_hi','s9_pressure','s9_early','s9_adaptive','s9_node64'"
note=(t/'START-S8.md').read_text().replace('E9-S8','E9-S9').replace(a,b).replace('405 个','450 个').replace('verify_s8','verify_s9')
note=note.replace('E9.8 的冻结实现，默认选择 S8-10','E9.9 的冻结实现，默认选择 S9-14').replace('默认 10，','默认 14，').replace('revision=S8','revision=S9')
note=note.replace('|0xe91d|','|0xe91d|\n|S9-14|HHI_ATG_E9=14|25|0xe91e|\n|S9-15|HHI_ATG_E9=15|26|0xe91f|\n|S9-16|HHI_ATG_E9=16|27|0xe920|\n|S9-17|HHI_ATG_E9=17|28|0xe921|')
note=note.replace('HHI_ATG_E9=12 bin/release','HHI_ATG_E9=14 bin/release').replace('s8_fused_hi.bin','s9_pressure.bin')
note=note.split('末行需有本机短流包')[0]+'''末行需有本机短流包。RaceHorsesC 224 三帧 QP37，S9-14 为 76,792 位，S9-16 为 76,800 位，排除哈希 SEI。独立核查编码结果、码流和两端的重建文件。不同机器编译器的差异应独立记录。

## 报告与边界

[预算、价格界与实测](docs/experiments/atg_e9/10_budget.md) · [运行和回退](docs/experiments/atg_e9/11_build.md) · [明细和来源](docs/experiments/results/atg_e9_20261217/part4/README.md)

四档各 45 条短流已解码，绝大多数为固定路径整数重写。两档受测版本的 32 帧组解码 CPU 分别为 105.87% 和 105.36%，尚未达到 105%。无正式全帧试验。所有码流另行保存在本机。独立包不含原始视频。
'''
(t/'START-S9.md').write_text(note)
pack=(t/'package_s8.py').read_text().replace(a,b).replace('S8','S9').replace('s8_points','s9_points').replace('part3','part4').replace('verify_s8','verify_s9').replace('07_sources.md 08_fusion.md 09_build.md','10_budget.md 11_build.md').replace('==405','==450')
pack=pack.replace("'s2_med','s3_synth','s3_rich','s8_joint','s8_fused','s8_fused_hi','s8_leaf'",methods)
(t/'package_s9.py').write_text(pack)
v=(t/'verify_s8.py').read_text().replace('part3','part4').replace('gates8.csv','gates9.csv').replace('==118','==154')
v=v.replace("'pilot8','long8'","'pilot9','long9'").replace("['S8']","['S9']").replace('s8_points','s9_points').replace('s8_verification','s9_verification')
v=v.replace("'s2_med':0xe916,","").replace("'s3_rich':0xe919,","").replace("'s8_leaf':0xe91d","'s9_pressure':0xe91e,'s9_early':0xe91f,'s9_adaptive':0xe920,'s9_node64':0xe921")
v=v.replace("('s8_joint','s8_fused','s8_fused_hi','s8_leaf')","('s9_pressure','s9_early','s9_adaptive','s9_node64')").replace('405 bitstreams','450 bitstreams').replace('==405','==450')
v=v.replace("rates(d,'s8')","rates(d,'s9')").replace('E9-S8','E9-S9').replace("packaged S8","packaged S9").replace("'S8-10':'s8_joint','S8-11':'s8_fused',","'S9-14':'s9_pressure','S9-16':'s9_adaptive',").replace("['score','warp','tree','frequency','union']","['budget','node']")
v=v.replace("    print('E9-S9 release verified')",'''    old=rows(d/'compat9.csv')
    assert len(old)==180 and sum(int(x['checked'])for x in old)==3788
    for x in rows(d/'node/checked.csv'):
        assert int(x['expensive'])<=int(x['ctus'])*(32 if x['mode']=='early' else 64)
    finite=rows(d/'node/interval.csv')
    bound=7.+math.log2(510./64.)
    assert len(finite)==3788
    for x in finite:
        v=float(x['payload_delta'])-float(x['interval_delta'])
        assert abs(v)<bound+1.e-8
        near(v,x['loss_difference'])
    example=[]
    for q in (255,511):
        value=510
        n=0;cost=0.
        for _ in range(3):
            lp=1+(value*min(q,511-q)//512)
            u=lp if q>=256 else value-lp
            k=min(6,9-u.bit_length())if q>=256 else int(u<256)
            cost+=math.log2(value/u);n+=k;value=u<<k
        n+=5;cost+=5.
        example.append((n//8+2)*8-cost)
    near(max(example)-min(example),bound)
    for v in rows(d/'encode/means.csv'):
        pts=[x for x in rows(d/'encode/all.csv') if x['method']==v['method']]
        assert len(pts)==2 and pts[0]['stream']==pts[1]['stream']
        near(st.mean(float(x['cpu_sec'])for x in pts),v['mean_sec'])
    print('E9-S9 release verified')''')
(t/'verify_s9.py').write_text(v)

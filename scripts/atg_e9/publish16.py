from record16 import *
def publish():
    a=rows(part/'s16_means.csv')
    ix={(x['scope'],x['method'],x['reference']):x for x in a}
    stat=rows(part/'nominal.csv')
    body='|开发组|同窗全族|仅同编号|排除同编号|多种历史|历史及瞬时特征|\n|---|---:|---:|---:|---:|---:|\n'
    for x in stat:body+=f"|{x['scope']}|"+'|'.join(pct(x[k])for k in ('past','same','others','history','joint'))+'|\n'
    theory=(t/'law16.md').read_text().replace('@NOMINAL16@',body)
    z=json.loads((part/'law16.json').read_text())
    assert z==dict(paths=12264,sharp_families=108,integer_events=120000,storage_bytes=1212,tables=1360,maximum=99745792,rows=120),z
    theory=theory.replace('@LAW16@','用整数表示的精确二进制分数，对 108 组权重、批次大小及序列长度组合共枚举 12,264 条极值输入，逐一核对递推展开和最坏值可达性。另以独立 Python 整数实现复核五个模式的 120,000 次请求，含连续极端残差、转向及随机状态。原生测试程序开启未定义行为检测。上述有限检查辅助验证推导。')
    write(d/'24_drift.md',theory)
    screen='|误差特征|C/E 三帧|B 三帧|五片 C/E 32 帧|\n|---|---:|---:|---:|\n'
    small=rows(part/'proj28/proj28_means.csv')
    for name,desc in [('family','本族三尺度'),('global','全局三尺度'),('two','本族中长两尺度'),('shared','本族与全局'),('oriented','本族与极性'),('split','本族与修正方向'),('regional','本族与粗分类'),('all','完整 24 项'),('clock','逐次七项')]:
        k={x['scope']:x for x in small if x['method']=='bank_'+name and x['reference']=='s14_plain'}
        screen+='|'+desc+'|'+'|'.join(pct(k[s]['bd_611_pct'])for s in ('CE3','B3','CE32dev'))+'|\n'
    res=(t/'body16.md').read_text().replace('@SCREEN16@',screen)
    rates='|窗口|版本|对 Current|对 E85-M|对 14-26|对 14-30|\n|---|---|---:|---:|---:|---:|\n'
    ledger='|范围|方法|参考|Y|U|V|6:1:1|状态|\n|---|---|---|---:|---:|---:|---|\n'
    for sc in ('CE32','B8','B3','CE3','CE3alt','C32alt'):
        for m,label in candidates.items():
            refs=['Current','E85-M','s14_merge','s14_peak']
            if sc in ('CE32','B8','B3','CE3'):
                rates+=f'|{labels[sc]}|{label}|'+'|'.join(pct(ix[sc,m,q]['bd_611_pct'],4)for q in refs)+'|\n'
            for r0 in refs+(['s14_plain']if m=='s16_light' else []):
                row=ix[sc,m,r0]
                ledger+=f"|{labels[sc]}|{label}|{preferred[r0]}|{values(row)}|{row['sequences']} 片四点齐，重写及原生解码|\n"
    res=res.replace('@RATES16@',rates)
    cross=rows(part/'interaction.csv')
    table='|范围|A 对 26|34 对 A|35 对 A|34 对 31|35 对 32|\n|---|---:|---:|---:|---:|---:|\n'
    for sc in ['CE32','B8','B3','CE3','CE3alt','C32alt']:
        cols=[]
        for m in ('expanded_base','s16_expand','s16_expandB'):
            q=[x for x in cross if x['scope']==sc and x['method']==m]
            assert len(q)==int(ix[sc,'s16_main','Current']['sequences'])
            cols.append(pct(st.mean(float(z['bd_611_pct']) for z in q)))
        for m,ref in [('s16_expand','s16_main'),('s16_expandB','s16_batch')]:
            cols.append(pct(ix[sc,m,ref]['bd_611_pct']))
        table+='|'+labels[sc]+'|'+'|'.join(cols)+'|\n'
    res=res.replace('@CROSS16@',table)
    pts=rows(part/'s16_points.csv');seq=rows(part/'s16_curves.csv')
    show='S16-35 的四个中间列为相对 Current 的实际单点净位数变化，末两列为分别直接计算的四点 6:1:1 BD-rate。负值表示节省。\n\n|片名|帧数|QP22|QP27|QP32|QP37|对 Current|对 14-26|\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
    for sc in ('CE32','B3','B8'):
        z=[x for x in pts if x['scope']==sc and x['name']=='s16_expandB']
        for title in sorted({x['title'] for x in z}):
            v=sorted([x for x in z if x['title']==title],key=lambda x:int(x['qp']))
            assert len(v)==4
            cols=[pct(x['pct_cur'],3) for x in v]
            for a0 in ('Current','s14_merge'):
                x,=[x for x in seq if x['scope']==sc and x['method']=='s16_expandB' and x['title']==title and x['reference']==a0]
                cols.append(pct(x['bd_611_pct'],4))
            show+=f"|{title}|{v[0]['frames']}|"+'|'.join(cols)+'|\n'
    res=res.replace('@DETAIL16@',show)
    indexes=['三帧','32 帧首批','B 八帧','32 帧补组','32 帧复测']
    clock='|范围|方法|CPU 秒|对 Current|最高点|\n|---|---|---:|---:|---:|\n'
    for lab,name in zip(indexes,clocks16):
        check_clock(part/name)
        for z in rows(part/name/'means.csv'):
            clock+=f"|{lab}|{z['method']}|{float(z['seconds']):.4f}|{float(z['pct_Current']):.2f}%|{float(z['peak']):.2f}%|\n"
    res=res.replace('@CLOCK16@',clock).replace('@VERDICT16@',(t/'verdict16.md').read_text().strip())
    assert not any(k in theory+res for k in ['@VERDICT','@CLOCK','@SCREEN','@RATES','@CROSS','@LAW','@NOMINAL'])
    guide=(t/'compile16.md').read_text()
    hand=guide[guide.index('## 三　脚本需求'):].replace('## 三','## 九')
    write(d/'25_score.md',res+'\n\n'+hand)
    write(d/'26_build.md',guide)
    write(part/'README.md',(t/'index16.md').read_text())
    links('part10','25_score.md','E9.16　共享预测误差和分批更新','LB_HIGH，NumSignPred=4，连续短窗。15 个四点位置及 MarketPlace QP37 单点。两次独立原生编码另列。无全帧结果。\n\n'+ledger,'用户将同条件 Current 解码 CPU 时间的允许上限放宽至 108%。S16-35 在 C/E 七片 32 帧对 Current 为 −2.26141%，对 E85-M 为 −1.16847%，对 S14-26 为 −0.08254%。B 两片三帧与 RitualDance 八帧对 Current 分别为 −1.11124% 和 −1.65137%。首批 32 帧有波动，明细保留独立复测和逐点峰值。')
    insert(d/'README.md','当前仅有阶段证据','[共享误差与分批偏差证明](24_drift.md) · [S16 独立构建](26_build.md)','24_drift.md')
    insert(baseD/'README.md','- [E9　统一','- [E9.16　多时钟误差证明](atg_e9/24_drift.md) · [编译和预检](atg_e9/26_build.md)','atg_e9/24_drift.md')
    print('published',len(theory),len(res),len(ledger))
if __name__=='__main__':publish()

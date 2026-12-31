from record14 import *
def publish():
    main=rows(part/'s14_means.csv')
    lookup={(v['scope'],v['method'],v['reference']):v for v in main}
    cp(r/'law14.json',part/'law14.json')
    q=json.loads((part/'law14.json').read_text());assert q['state_tests']==24001 and q['exhaustive_matrices']==19683 and q['sharp_cases']==45 and q['bound']==1864236859840790528
    theory=(t/'math14.md').read_text().replace('无限级数约束下的','不限制等级个数时的').replace('若总代价每行','若价格矩阵每行')
    law=rows(part/'oracle14.csv')
    assert len(law)==72
    price='|静态限制或在线方法|显著性|幅值|合计|\n|---|---:|---:|---:|\n'
    for k,cap in [('K1','单调 1 级'),('K2','单调至多 2 级'),('K4','单调至多 4 级'),('K8','单调至多 8 级'),('affine','每窗最佳仿射'),('monotone','最优单调'),('unconstrained','逐格自由'),('online','在线二维校准')]:
        a,b=[sum(float(z['identity'])-float(z[k])for z in law if int(z['g'])==g) for g in (12,13)]
        price+=f'|{cap}|{a:,.2f}|{b:,.2f}|{a+b:,.2f}|\n'
    price+='\n矩阵中显著性共 5,430,238 次，幅值共 3,788,790 次。列内对不同长度和码率的实际事件求和，不是片名平均。另以 19,683 个三阶小整数矩阵逐个穷举验证递推与两条上界，用 45 个对角构造核对等号。独立整数实现和开启未定义行为检查的 C++ 代码在 24,001 次连续状态更新中一致。解析证明与有限核验的范围分别如上。'
    write(d/'20_price.md',theory.replace('@ORACLE@',price))
    md=(t/'analysis14.md').read_text()
    screen='|开发干预|C/E 三帧|B 三帧|五片 C/E 32 帧|\n|---|---:|---:|---:|\n'
    for z,head,sel in [
       ('static','front14_',[('six','全替换固定六表'),('pure','仅四级历史'),('intra','只替换帧内'),('inter','只替换帧间')]),
       ('online','joint14_',[('joint','两族均联合校准'),('raw','零初始位移再校准'),('deltaOnly','仅改帧间显著性为四级历史')]),
       ('reuse','share14_',[('intra6','帧内两族保留校准再修正'),('merge','再加帧间联合校准'),('reuse','并复用低档小节点观测'),('prune','改为跳过低档小节点观测'),('basis','只复用低档小节点观测')]),
       ('center','region14_',[('center','只替换中心标签'),('full','两类新修正并用中心标签'),('fine','全部小节点中心标签加帧内修正'),('pair','大节点降为双参考加帧内修正')])]:
        small=rows(part/z/(z+'_means.csv'))
        for suffix,cap in sel:
            x={v['scope']:v for v in small if v['method']==head+suffix and v['reference']=='s10_pairLite'}
            screen+='|'+cap+'|'+'|'.join(pct(x[k]['bd_611_pct'])for k in ('CE3','B3','CE32dev'))+'|\n'
    md=md.replace('@SCREEN@',screen)
    table='|测试|C/E 32 帧|改善数|B 三帧|B 八帧|\n|---|---:|---:|---:|---:|\n'
    for m,a in [('s14_delta','s14_plain'),('s14_delta','s14_both'),('s14_peak','s14_merge'),('s14_both','s14_merge')]:
        z=lookup['CE32',m,a]
        table+=f"|{profiles[m]} 对 {profiles[a]}|{pct(z['bd_611_pct'])}|{z['wins']}/7|"+'|'.join(pct(lookup[k,m,a]['bd_611_pct'])for k in ['B3','B8'])+'|\n'
    md=md.replace('@MATCHED@',table)
    table='|范围|版本|对 Current|对 E85-M|对 S10-20|对 S13|\n|---|---|---:|---:|---:|---:|\n'
    ledger='|范围|方法|参考|Y|U|V|6:1:1|完整性|\n|---|---|---|---:|---:|---:|---:|---|\n'
    for sc in ['CE32','B8','B3','CE3','CE3alt','C32alt']:
        for m,display in candidates.items():
            refs=['Current','E85-M','s10_pairLite','s13_high' if m=='s14_peak'else 's13_lite']
            if sc in ('CE32','B8','B3','CE3'):
                table+=f'|{labels[sc]}|{display}|'+'|'.join(pct(lookup[sc,m,a]['bd_611_pct'],4)for a in refs)+'|\n'
            for a in refs:
                v=lookup[sc,m,a];ledger+=f"|{labels[sc]}|{display}|{preferred[a]}|{values(v)}|{v['sequences']} 片四点齐，重写及原生解码|\n"
    md=md.replace('@MAIN@',table)
    seq=rows(part/'s14_curves.csv')
    pts=rows(part/'s14_points.csv')
    diag='下表列 S14-26 的逐片数据。中间四列是对 Current 的单点净位数变化，最后两列是各自直接积分的四点加权 BD-rate。三帧和八帧只取主组。分量和异位测试完整记录另附。\n\n|片名|帧数|QP22|QP27|QP32|QP37|对 Current|对 24|\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
    for sc in ['CE32','B3','B8','CE3']:
        group=[x for x in seq if x['method']=='s14_merge'and x['scope']==sc]
        for title in sorted({x['title']for x in group}):
            one=[x for x in pts if x['scope']==sc and x['name']=='s14_merge'and x['title']==title]
            vals=[pct(x['pct_cur'],3) for x in sorted(one,key=lambda x:int(x['qp']))]
            assert len(vals)==4
            for ref in ('Current','s13_lite'):
                v,=[x for x in group if x['title']==title and x['reference']==ref]
                vals.append(pct(v['bd_611_pct'],4))
            diag+=f"|{title}|{v['frames']}|"+'|'.join(vals)+'|\n'
    md=md.replace('@STABLE@',diag)
    cap=['三帧','主组 32 帧','B 八帧','补组 32 帧']
    times='|范围|版本|CPU 秒|相对 Current|最高点|\n|---|---|---:|---:|---:|\n'
    for label,stage in zip(cap,clocks14):
        check_clock(part/stage)
        for z in rows(part/stage/'means.csv'):
            times+=f"|{label}|{z['method']}|{float(z['seconds']):.4f}|{float(z['pct_Current']):.2f}%|{float(z['peak']):.2f}%|\n"
    md=md.replace('@TIMES@',times).replace('@DECISION@',(t/'decision14.md').read_text().strip())
    guide=(t/'compile14.md').read_text().replace('。正式兼容性仍限本研究的配套软件。','。这些研究标记仅由配套软件识别。')
    assert not re.search('@[A-Z]+@',md)
    hand=guide[guide.index('## 三　脚本需求'):].replace('## 三','## 八')
    write(d/'21_joint.md',md+'\n\n'+hand)
    write(d/'22_build.md',guide)
    write(part/'README.md',(t/'index14.md').read_text())
    links('part8','21_joint.md','E9.14　联合校准与中心标签','LB_HIGH，步长 1，QP22/27/32/37。15 个四点位置和 MarketPlace 单点。原生编码两点另列。无全帧结果。\n\n'+ledger,'S14-26 在 C/E 七片 32 帧对重训练 Current 为 −2.18052%，对 E85-M 为 −1.08675%，对 S13-24 为 −0.03323%。S14-28 相应同轮 32 帧计时为 Current 的 104.55%。305 个短窗解码、两点原生编码与 298 项控制核验通过。')
    insert(d/'README.md','当前仅有阶段证据','[价格边界与证明](20_price.md) · [S14 独立构建](22_build.md)','20_price.md')
    insert(baseD/'README.md','- [E9　统一','- [E9.14　价格边界与证明](atg_e9/20_price.md) · [运行和短窗预检](atg_e9/22_build.md)','atg_e9/20_price.md')
    print('published',len(md),len(ledger))
if __name__=='__main__':publish()

from common_report import *
from combine import inventory
part=outD/'part1'
def registry():
    part.mkdir(exist_ok=True,parents=True)
    ident={name:app_info(name)for name in ['R0','S1','S2']}
    ident.update(reference=sha(src/'DecoderApp'),reference_encoder=sha(src/'EncoderApp'),M=sha(m/'DecoderApp'),encoder_M=sha(m/'EncoderApp'),
                 prepare='618db0f6469b50c1edefddb347a4513091a52a98',input='retrained Current',versions={'R0':1,'s1_full':2,'s1_med':3,'s1_lite':4,'s2_high':5,'s2_med':6,'s2_lite':7},
                 markers='0xe910 + profile',new_shared=False,clock='pinned 10 AVX2 GCC 11.4 Release LTO off',
                 ground=sha(r/'ground.bin'),freeze=sha(r/'fresh/freeze.json'),calculation='scripts/ts_results_ledger.py',
                 source={p.name:sha(p)for p in t.iterdir()if p.suffix in ['.cpp','.py','.hpp','.inc'] and p.name not in ('record1.py','common_report.py')},
                 cohorts={'CE3':['main'],'B3':['classB'],'CE32':['history','dev32','unseen32'],'CE32-dev':['history','dev32']})
    write(part/'catalog.json',json.dumps(ident,indent=2))
    for label in ('first','prototype'):
        recheck(r/'report1',label)
        for f in (r/'report1').glob(label+'_*.csv'):cp(f,part/f.name)
    for name in ('long2a','s2a','s1a','r0a'):
        check_clock(r/'clocks'/name)
        for f in (r/'clocks'/name).glob('*'):cp(f,part/name/f.name)
    for f in ('compact.csv','table2.csv','gates2.csv','alt/alternates.csv','actual_market/points.csv','ce/dev32.csv','ce/unseen32.csv','intervals/CE32_combined.csv','base/catalog.csv'):
        cp(r/f,part/('market.csv'if f=='actual_market/points.csv'else 'initial.csv' if f=='base/catalog.csv' else Path(f).name))
    for f in ('points.csv','increments.csv','sequence_increments.csv','curves.csv','qp.csv','means.csv'):
        cp(r/'layers'/f,part/'layers'/f)
    for f in ['means.csv','curves.csv','points.csv','qp.csv']:cp(r/'cut_eval'/f,part/'cuts'/f)
    checks=[]
    for key,n,fcount in [('R0',24,304),('s1_med',36,688),('s2_med',45,947),('s2_high',45,947),('s2_lite',45,947)]:
        z=rows(r/key/'decoded.csv')
        assert len(z)==n and sum(int(x['frames'])for x in z)==fcount
        for v in z:
            name=v['case']
            assert int(v['profile'])==ident['versions'][key] and v['checked']==v['frames']
            assert v['output']==v['cur_sha'] and v['input']==sha(r/key/name/'stream.bin')
            assert v['decoder']==ident[{'R0':'R0','s1_med':'S1'}.get(key,'S2')]['apps']['DecoderApp']
            checks.append(dict(algorithm=key,**v))
    save(part/'reconstruction.csv',checks)
    native=[]
    for f in sorted([*(r/'smoke').glob('*/verified.json'),*(r/'smoke2').glob('*/*/verified.json')]):
        v=json.loads(f.read_text())
        assert sha(f.parent/'stream.bin')==v['input']and v['checked']==v['frames']
        key=v['case'];group={1:'R0',5:'s2_high',6:'s2_med'}[v['profile']]
        if 'BasketballPass' in key:
            a=r/'alt'/key/('high' if group=='s2_high'else group)/'stream.bin'
        else:a=r/group/key/'stream.bin'
        match=a.exists() and sha(a)==v['input']
        if 'RaceHorsesC'in key or group=='s2_high':assert match
        native.append(dict(case=key,method=group,frames=v['frames'],bits=v['bits'],sha256=v['input'],rec=v['output'],encoder=v['encoder'],decoder=v['decoder'],match='yes'if match else 'not_compared'))
    key='lowdelay_MarketPlace_s160_f3_q37'
    for name in ['Current','E85-M','S1-med','S2-med']:
        folder=r/'independent'/key/name
        info=json.loads((folder/'ok.json').read_text())
        ref=next(x for x in rows(part/'market.csv') if x['name']=={'S1-med':'s1_med','S2-med':'s2_med'}.get(name,name))
        assert sha(folder/'stream.bin')==info['sha']==ref['sha256']and sha(folder/'rec.yuv')==info['rec']
        native.append(dict(case=key,method=name,frames=3,bits=info['bits'],sha256=info['sha'],rec=info['rec'],encoder=info['job']['encoder'],decoder=info['job']['decoder'],match='yes'if name!='Current'else 'original'))
    assert len(native)==8
    save(part/'native.csv',native)
    print('registered',len(checks),'checks,',len(native),'direct encodes')
def documents():
    write(d/'02_geometry.md',(t/'part1.md').read_text())
    table=['|窗口|方法|CPU 秒|相对 Current|最高单点|','|---|---|---:|---:|---:|']
    for k,name in [('s2a','三帧'),('long2a','32 帧')]:
        for z in rows(part/k/'means.csv'):
            table.append(f"|{name}|{z['method']}|{float(z['seconds']):.3f}|{float(z['pct_Current']):.2f}%|{float(z['peak']):.2f}%|")
    boundary='中档两组点估计都低于 105%，三帧组距离门槛仅 0.07 个百分点，不能保证在复测时稳定低于该值。RaceHorsesC QP22 长窗中档达 108.77%，M 同点约 105.90%。没有达到平均 103% 的优选目标。对 S2 两批计时，编码检查点写入结束后只暂挂本轮编码任务，计时退出时恢复。与直接参考相比，CP3 和 S2 的解码器 ELF text 段分别为 28,913,621 和 29,608,245 字节，两者相差 694,624 字节，包含共存的 R0 树表。'
    write(d/'03_temporal.md',(t/'part2.md').read_text().replace('@TIME@','\n'.join(table)).replace('@BOUNDARY@',boundary))
    write(d/'04_dependence.md',(t/'hardware.md').read_text())
    write(part/'README.md','''# E9.1 和 E9.2　短窗与原生核验

[空间模型](../../../atg_e9/02_geometry.md) · [时间模型](../../../atg_e9/03_temporal.md) · [信息依赖](../../../atg_e9/04_dependence.md) · [身份](catalog.json) · [模型档位](table2.csv)

主入口为 [全部逐点值](first_points.csv)、[各片曲线](first_curves.csv)、[分组均值](first_means.csv)、[类别](first_class.csv)、[单点替换](first_qp.csv)、[按 QP 分组](first_qp_means.csv)与[时间切分](first_pieces.csv)。scope 为 CE3、B3 或 CE32。CE3 与 B3 各两个片名三个连续画面。CE32 为七个 C/E 片名，每条 32 帧，不是全帧。cohort 为 main、classB、history、dev32、unseen32。后两批的源记录为 [三片开发位置](dev32.csv)与[两个保留位置](unseen32.csv)。相应 Current 参考都为原始重训练路径，S2 三档均使用独立整数写出并原生解码。逐点 status 里的 native_exact 仅表示该点还有新的原生回执。原始码率以 HHI 位数计算，文件总位数另列。分量按 Y/U/V 公共质量区间直接积分，6:1:1 先分量后加权，片名等权。

[原型曲线](prototype_curves.csv)及同名前缀的表将 geoA、R0 与 S1 中档分列。CE32-dev 仅五个片名。与主入口共享的参考行不得再次计数。单点替换列只替换指定 QP，另外三个点使用对应参考，结果不可相加。

[新原生编码](native.csv) · [解码与样本比较](reconstruction.csv) · [MarketPlace](market.csv) · [配置补测](alternates.csv) · [控制检查](gates2.csv)。MarketPlace 以及 RA 和 D 组仅有 QP37，不计算四点 BD-rate。MarketPlace 表中的 integer-replay 表示数值来源，四份字节核验见 native.csv。重启检查点、并行或诊断运行的编码耗时不得用于速度结论。

计时目录保存 meta、all、points 和 means。按 [R0](r0a/means.csv)、[S1](s1a/means.csv)、[S2 三帧](s2a/means.csv)、[S2 长窗](long2a/means.csv) 独立分母查询。每次用当批的原始参考程序，相同条件，不借用其它批次的 CPU 秒。

[分层新增贡献](layers/increments.csv) · [逐片名贡献](layers/sequence_increments.csv) · [逐点](layers/points.csv) · [累积曲线](layers/curves.csv) · [QP](layers/qp.csv)。各层按同预算重新拟合时间条件模型，次序为无新增参考、亮度范围、首图梯度、第二参考图、深度、运动。omit_full 即 S2 中档。其余仅作离线诊断，没有分配可部署标记。

[成本干预](cuts/means.csv)只在开发窗口计价。A 从中档移除幅值追加表，B 再移除帧间切片的 M 显著性修正，C 扩展至所有切片。D 基于 B 把部分计算转给帧间划分和模式，E 在此基础上采用更少的帧内表并取消所有 M 显著性修正。A 至 E 未作为可部署模式。逐点、曲线和 QP 分别在同目录 points、curves 和 qp 内。
''')
    cs=rows(part/'first_means.csv')
    ln=['LB_HIGH，22、27、32、37，步长 1。CE3 与 B3 各两片三帧，CE32 为七片各 32 帧。固定路径整数重写，各参考直接积分，无补点；[原生点另列](results/atg_e9_20261217/part1/native.csv)。没有正式全帧数据。','','|窗口|参考|版本|Y|U|V|6:1:1|','|---|---|---|---:|---:|---:|---:|']
    for v in cs:
        if v['reference']in ['Current','E85-M']:
            ln.append('|'+v['scope']+'|'+v['reference']+'|'+v['method']+'|'+values(v)+'|')
    links('part1','03_temporal.md','E9.1–2　参考图信息与有限条件表','\n'.join(ln),
          'R0 保留可解码树作对照。S1 和 S2 将比较结果投影为离散地址。七条 C/E 各 32 帧的 S2 中档对 Current 为 −1.96992%，对 E85-M 为 −0.87354%，三帧 B 组仅 −1.00384%。中档两次 CPU 复测为 104.93%、104.54%，高负荷单点仍超出。全帧和全部 B 类尚未核验。已单列[时序和标准化风险](atg_e9/04_dependence.md)，阶段数据不能替代整体结果。')
    insert(d/'README.md','当前仅有阶段证据','[空间教师与受限模型](02_geometry.md) · [硬件及时序依赖](04_dependence.md)\n\n本阶段持续追求净编码收益。按需分离新增机制的贡献、可获得时刻、关键路径和可替代信息。尚不单设硬件验收门槛。'.replace('\\\\n','\n'),'04_dependence.md')
if __name__=='__main__':registry();documents()


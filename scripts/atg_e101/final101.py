from report101 import *
fin='Final'
stage=M/fin
stage.mkdir(parents=True,exist_ok=True)
def stable():
    p=rows(R/'serial/check.csv')
    assert len(p)==22
    ref=p[0]['stream']
    for x in p:
        assert x['samples']==p[0]['samples']and x['frames']=='2'
        if x['candidate']in ('off','Current','E2_zero'):assert x['stream']==ref
    serial=[]
    for name in dict.fromkeys(x['candidate']for x in p):
        u=[v for v in p if v['candidate']==name];assert len(u)==2 and u[0]['stream']==u[1]['stream']and int(u[0]['order'])+int(u[1]['order'])==10
        s=sum(float(t['cpu'])for t in u)
        serial.append(dict(version=name,cpu=s,ratio=100*s/serial[0]['cpu']if serial else 100.,maxrss=max(int(t['enc_rss'])for t in u)))
    dump(stage/'serial_summary.csv',serial)
    for file in ['serial/check.csv','segments/test.csv','off/proof.json','fromzip/ready.json','physical.csv','independent/scope.json','fromzip/reencode.json']:
        files(fin,R,'',[file])
    seg=rows(stage/'segments_test.csv');assert len(seg)==12
    for name in ('wpp','tile'):
        entries=[x for x in seg if x['case']==name]
        assert len(entries)==6 and len(set(x['samples'] for x in entries))==1
        for u in entries:
            log=(R/'segments'/u['tag']/name/'encoder.log').read_text()
            assert ('WaveFrontSynchro:1 WaveFrontSubstreams:2'in log)if name=='wpp'else ('Tiles: 2x1'in log)
    return serial
def bench(directory,tag):
    t=R/directory/('clock.csv'if tag else 'time.csv');src=rows(t)
    reference={x['case']:x for x in rows(R/'cases.csv')if x['scope']in PRIMARY}
    cases=set(reference);assert len(cases)==28
    names=list(dict.fromkeys(x['method']for x in src));names=['Current']+sorted(m for m in names if m!='Current')
    n=len(names)
    normalized=[]
    for x in src:
        v=tag if tag and int(x['profile'])>0 else x['method']
        c=x['case'];assert c in cases
        phase=int(x.get('cycle',x.get('round')))
        info=dict(bench=directory.replace('/','_'),tag=v,cycle=phase,slot=int(x['slot']),core=int(x.get('core',x.get('cpu_id'))),case=c,boot=x.get('boot','pre-verified'),cpu=float(x['cpu']),reported=float(x['reported']),maxrss=int(x['rss']),decoder=x['decoder'],stream=x['input'],hashes=int(x['md5']))
        assert info['cpu']>0 and info['core']==4 and info['hashes']==32
        if v in ('Current','off'):
            expect=sha_ref if v=='Current'else appsha(tag)
            bit=reference[c]['sha256']
        else:
            expect=appsha(v);a,h=methods[v];bit=sha(R/a/'streams'/h/c/'stream.bin')
        assert bit==info['stream']and info['decoder']==expect
        normalized.append(info)
    names=['Current']+sorted(v for v in set(u['tag']for u in normalized)if v!='Current')
    key={(x['case'],x['tag'],x['cycle']):x for x in normalized}
    assert n==len(names)and len(normalized)==len(key)==56*n
    for k in reference:
        for it in [0,1]:
            group=[key[k,v,it]for v in names]
            assert len({z['boot']for z in group})==1 and sorted(x['slot']for x in group)==list(range(n))
            for u in group:assert u['slot']+key[k,u['tag'],1-it]['slot']==n-1
    notes=[]
    for group in ['overall','C','E']+TITLES+['22','27','32','37']+sorted(cases):
        seq=[k for k,z in reference.items()if group in ('overall',k,z['title'],z['category'],z['qp'])]
        val0=[]
        for v in names:
            a,b=[sum(key[k,v,it]['cpu']for k in seq)for it in (0,1)]
            if v=='Current':val0=[a,b]
            raw=[100*key[k,v,it]['cpu']/key[k,'Current',it]['cpu']for k in seq for it in [0,1]]
            notes.append(dict(bench=directory.replace('/','_'),tag=v,set=group,count=len(seq),ref=sum(val0),total=a+b,ratio=100*(a+b)/sum(val0),round0=100*a/val0[0],round1=100*b/val0[1],unweighted=stat.mean(raw),minpoint=min(raw),maxpoint=max(raw)))
    print(directory,[(x['tag'],round(x['ratio'],3))for x in notes if x['set']=='overall'],flush=True)
    return normalized,notes
sha_ref=json.loads((R/'identity.json').read_text())['reference']['DecoderApp']
def benchAll():
    p=[];out=[]
    for name,dir in [('A1','A1/clock_ce'),('C1','C1/clock_ce'),('D1','D1/clock_restart'),('','matched'),('','wider'),('','confirm')]:
        a,b=bench(dir,name);p+=a;out+=b
    dump(stage/'timing.csv',p);dump(stage/'timing_summary.csv',out)
    return out
def original():
    source=R/'independent'
    a=[];cases=rows(source/'Current_points.csv')
    assert len(cases)==8
    for ref in cases:
        k=ref['case']
        for m in ('Current','C1','D1','E1','E2'):
            v=source/m/k
            u=json.loads((v/'verified.json').read_text())
            assert u['sha256']==sha(v/'stream.bin') and count((v/'stream.bin').read_bytes())==u['bits']
            assert u['md5']==3 and u['encoder_recon']==u['decoder_recon']==ref['recon']
            assert all(str(u[f])==ref[f] for f in ('psnr_y_db','psnr_u_db','psnr_v_db','samples','cfg','sequence','start','qp'))
            assert u['decoder']==(sha_ref if m=='Current' else appsha(m))
            text=(v/'encoder.log').read_text()
            assert 'WaveFrontSynchro:0'in text and 'SignPred:4'in text
            if m!='Current':assert f'revision={m} profile=1'in text
            u.update(current_bits=ref['bits'],current_rate_kbps=ref['rate_kbps'],current_psnr_y_db=ref['psnr_y_db'],current_psnr_u_db=ref['psnr_u_db'],current_psnr_v_db=ref['psnr_v_db'])
            a.append(u)
    assert len(a)==40
    idx={(z['title'],z['name'],int(z['qp'])):z for z in a}
    cv=[];agg=[]
    for m in ('C1','D1','E1','E2'):
        pair=[curve(idx,t,'Current',m)for t in ['RaceHorsesC','FourPeople']]
        assert max(p['gap']for p in pair)<1.e-8
        cv+=pair
        agg.append(dict(method=m,**{k:stat.mean(y[k]for y in pair)for k in BD}))
        print(m,[pct(x['bd_611_pct'],6)for x in pair],pct(agg[-1]['bd_611_pct'],6))
    dump(stage/'native_points.csv',a);dump(stage/'native_curves.csv',cv);dump(stage/'native_means.csv',agg)
    return cv,agg
def main():
    out=benchAll();a=stable();cv,avg=original()
    table=['|版本|片名|Y|U|V|加权|','|---|---|---:|---:|---:|---:|']
    for v in avg:
        m=v['method']
        for row in cv:
            if row['method']==m:table.append('|'+m+'|'+row['title']+'|'+val(row)+'|')
        table.append('|'+m+'|两片等权|'+val(v)+'|')
    by=['|同轮组|程序|CPU 秒|相对时间|首轮|次轮|','|---|---|---:|---:|---:|---:|']
    labels={'A1_clock_ce':'A','C1_clock_ce':'C','D1_clock_restart':'D','matched':'五档','wider':'宽表','confirm':'复核'}
    for v in out:
        if v['set']=='overall':by.append(f"|{labels[v['bench']]}|{v['tag']}|{v['total']:.3f}|{v['ratio']:.2f}%|{v['round0']:.2f}%|{v['round1']:.2f}%|")
    sums={(t['bench'],t['tag'],t['set']):t for t in out}
    det=['|范围|D1|E1|E2|','|---|---:|---:|---:|']
    for what in ['C','E']+TITLES+['22','27','32','37']:
        det.append('|'+what+'|'+'|'.join(f"{sums['confirm',t,what]['ratio']:.2f}%"for t in ['D1','E1','E2'])+'|')
    worst=['|程序|最高工作点|两轮相对时间|','|---|---|---:|']
    for n in methods:
        group='confirm'if n in ('D1','E1','E2')else 'matched'if n in ('A1','C1')else 'wider'
        t=max((x for x in out if x['tag']==n and x['bench']==group and x['set'].startswith('LB_')),key=lambda x:x['ratio'])
        worst.append(f"|{n}|{t['set'][3:].replace('_',' ')}|{t['ratio']:.2f}%|")
    serial=['|程序|两轮编码 CPU 秒|比例|','|---|---:|---:|']+[f"|{x['version']}|{x['cpu']:.3f}|{x['ratio']:.2f}%|"for x in a]
    pv=rows(stage/'physical.csv')
    assert all(x['input']==x['expected']and x['enc_samples']==x['samples']==x['current']for x in pv)
    doc=body().replace('@BITS@','、'.join(x['bits']for x in pv)).replace('@ACTUAL@','、'.join('%.3f'%float(x['enc_cpu'])for x in pv))
    for j,x in enumerate([table,by,det,worst,serial]):doc=doc.replace('@'+str(j)+'@','\n'.join(x))
    for n in ['D1','E1','E2']:
        doc=doc.replace('@'+n+'@',f"{sums['confirm',n,'overall']['ratio']:.2f}%").replace('@'+n+'N@',pct(next(x['bd_611_pct']for x in avg if x['method']==n),4))
    write(d/'04_delivery.md',doc.strip().replace('；','，')+'\n')
    index(fin,'''# E10.1 · 原生四点、计时、控制与交付

native 为原始重训练 Current 和四个独立程序。RaceHorsesC 272、FourPeople 336 起各三帧，四点无补值。status 为 native_checkpoint 的行保留应用日志秒作为追溯，外部 CPU 和峰值为空，不能与正常编码秒数混算。计时看 timing.csv，按工作点及轮次分组汇总见 timing_summary.csv。ratio 的分母是同批 Current 累计秒，unweighted 只作敏感性检查。serial 与 segments 使用两帧合成素材验证吞吐趋势与同步，不参加码率汇总。physical 是指定三帧的原始码流字节对照。off 和 fromzip 核对开关、分析器和重新构建。''')
    for p,txt in [(d/'README.md','[原生结果、复核、构建与推荐](04_delivery.md)'),(M/'README.md','[三帧、子流和计时](Final/README.md)')]:
        insert(p,'final','- '+txt)
    head='## 2026-12-18 · E10.1　未参与拟合的新位置原生四点\n\n'
    insert(D/'TS_Predictor_Results_Ledger.md','final',head+'原始重训练 Current，LB_HIGH，RaceHorsesC 272、FourPeople 336 各三帧，QP22/27/32/37，步长 1。40 点完整，未补点。\n\n'+'\n'.join(table)+'\n\n[原生点和计时](results/atg_e101_20261218/Final/README.md)。')
    insert(D/'TS_Predictor_Experiment_Log.md','final',head+'E2 主组固定路径七片 −1.34151%，两片新位置原生为 '+pct(avg[-1]['bd_611_pct'],5)+'。控制开关、子流、整机时间、未达指标和工程说明见[交付记录](atg_e101/04_delivery.md)。')
    sync()
def body():
    return r'''# E10.1　原生验证、复杂度、源码和后续建议

## 一　推荐取舍

**主推荐 E2。** 在训练外时间位置的两片三帧四点平均 @E2N@，C/E 七片 32 帧固定决策重放为 −1.34151%。两种验证层次都保留。同轮复测解码为 Current 的 @E2@。采用 350 个六位地址、一次联合分数和同族历史，常规逻辑参数 32,212 B，独立压紧文件 21,186 B，每子流新增状态 968 B。保留 D1 作为较小状态的替代，E1 作为较高压缩的参照，G1 只作压缩上界方向的实证候选。这里的 G1 是一项可运行的算法，并非对全部可达性能的数学上界。

### 新位置的真实四点

@0@

RaceHorsesC 272、FourPeople 336，各三帧，QP22、27、32、37。使用 LB_HIGH、步长 1、NumSignPred=4。40 个编解码点包括原版 Current 八点和四种候选各八点。以高精度十六进制 PSNR 核验帧均值和考察点质量，以实际输出重算计费位，帧哈希和编码、解码样本一一核对。每个候选的重建文件 SHA-256 等于同点原始 Current。没有把先前的压缩节省加到本轮。短窗的第一帧和冷启动比重较大，不能推断全帧一定有同样表现。

原生运行经历 WSL 重启。已完成的点先验明来源，未完成点续跑或用程序检查点恢复。完整接收条件仍是 3 帧结束、所有哈希正确、总码率相符、质量与原版对齐。恢复任务保留应用报告秒数供追溯，不能直接用于时耗结论，单独保留正常运行和无检查点计时。新位置在训练和开发之外，但片名本身见过，且多个候选复用相同位置。测试规模不支持置信区间性质的跨片名结论。

## 二　时间对照

只计解码器进程用户加系统 CPU 时间，单线程固定逻辑核 4，保留哈希，不写重建文件。以每批相同内容、相同帧数的 Current 总秒为分母，每个点轮换并逆序重复，按总时间之比汇总。GCC 11.4，Release，O3，未开启 LTO。未用 CC-SAO、ALF、网格复用等公共改动抵扣。计时使用原始程序的原码流以及各自完整的候选码流。所有解码校验均通过。主机有其他并发任务，共享资源和频率不同会造成波动。不能跨轮使用不同分母。

@1@

A、C、D 分别是独立的开关对照，off 是同一候选的运行时回退。D 的复测重新完整运行，未合并中断的前四点。五档批次有一次重启，保留完整的 22 个同点六程序比较组，其他组重新测量。每个组内的六个程序均同次启动。五档批次单列，不作为唯一依据。宽表批次比较 F1、F2、G1。复核批次预先选择 D1、E1、E2，重新完整覆盖七片；下表使用复核批次，其他原始记录均附在 timing.csv。没有把五档批次中表现较差的 C1 删除。

@2@

@3@

软件解码开销需要与压缩目标放在同一档评价。C1 首批 104.93%，五档批次 107.28%，不能称为稳定低于 105%。G1 按位率达到挑战档，但 107.67% 的解码比与 93,890 B 的紧凑 ROM 均超出建议预算。低 QP、复杂运动和密集常规位仍是最重场景。某一平均数越过边界不能保证每个片名、每个 QP 都达标。

### 编码、控制和并行边界

相同两帧合成输入在核 11 上按正反序各运行一次。此测试为排查超过正常噪声的编码代价变化及开关问题，不进入视频 BD-rate 汇总。真实新增计算只在最终写出中启用。其余原生任务受并行与恢复影响，保留原始逐点时间，不能用于推断微小提速。

@4@

另在 RaceHorsesC 224 起 3 帧、QP37 的同一真实输入上额外运行 Current、E2、G1。计费位依次为 @BITS@，三条完整输出均与各自冻结的码流逐字节相同，三组重建与原版相同。进程 CPU 秒分别为 @ACTUAL@，分核并发单点，未做速度排名。A1 在同一位置另行核对 77,080 位。三帧单点不可转为 BD-rate。

两帧合成样本还分开开启两个波前子流、两列 Tile。Current、C1、D1、E1、E2、G1 每项均通过两种配置的重建核对。真正的波前开关是 `WaveFrontSynchro`，本版打印的 `WPP` 取的是 P 片加权预测选项，不能用作波前开关凭证。新增历史不跨算术子流拷贝，原 CABAC 的同步机制保留。邻块通过受限邻接查询，取值受 slice、tile 和可用性控制。只证明这两种小例上同步，没有进行硬件多核并行压力、同层并发、任意切片或随机访问配置的完整验证。两帧串行样本另验证八个分析器的实际解码。

### 无新增时域依赖

检查了八个源码快照中的 Picture、Slice、Unit 和原概率状态实现，抽查的六个基准文件和原提交一致。对实验源文件和 CABAC 读写器新增代码检查了参考像素、参考索引、参考运动、划分图、标签图和重建缓冲接口，并追溯节点、TU 和子流状态的写入位置。当前块、左邻、上邻、已经传输的模式标记和扫描信息都不要求额外重建像素。共享标签图、参考区采样、运动配准和原实验中的共址划分钩子均未引入。所有新增记忆随子流重置，固定参数是只读常量。新增跨帧工作存储为 0。

恢复历史轨迹时使用 E10 的旧离线观测器，原始记录先与 E10 的哈希逐文件比对，再将节点的 400 字节截到前 112 字节，删去 144 项时域观测。所有训练和重放仅消费这个截断格式。每个候选再由真正不含这些接口的原生程序验证。静态检索、代码追溯和轨迹复核是互相补充的证据，没有进行整程序信息流形式化证明。

## 三　构建和独立复核

源码在隔离工作树 `codex/atg-e101`，原始工作区未改。项目约定自动推送文档与小型派生表。源程序、冻结模型和验证材料由本地压缩包提供。仅克隆文档分支不会包含未提交的实验源码。

|版本|SPS 标记|用途|
|---|---|---|
|A1|0x7102|无在线校准的低状态参照|
|C1|0x7406|较大六位地址模型|
|D1|0x7501|紧凑版，无同族扩展|
|E1|0x7601|六位高收益档|
|E2|0x7602|推荐均衡档|
|F1、F2|0x7701、0x7702|七位地址|
|G1|0x7801|八位高收益对照|

在各版 `HHI` 内，主宏统一位于 `source/Lib/CommonLib/TypeDef.h`，保留 `CABAC_RETRAINED_INIT=1`，默认 `JVET_BJUT_ATG_E101=1`。选模型要用对应包，不能用实验开关的数值选模型。编译为 1 时不设运行变量就启动本版。`HHI_ATG_E101=0` 关闭编码实验，`HHI_ATG_E101=1` 显式打开。主宏为 0 的独立副本只支持关闭，要求开启会被拒绝。原版和两种回退在同一验证样本上码流完全相同。配套解码器由 SPS 识别版本，无标识使用 Current，未知实验标识拒绝。编码器遇到旧 ATG 开关也会拒绝，避免误用。它不是已标准化的码流语法。

`E101-E2-HHI.zip` 解压后可独立构建。只有 `source` 的压缩包需配套其余构建文件。下列命令在完整包的 `HHI` 中执行。首先校验文件，再修改任何开关。默认构建包含普通编解码器和分析器。已解压核对全部构建输入并从零构建。独立构建与原程序的二进制指纹不同，未要求可执行文件可逐字节再现。另核对了新程序的输出码流和解码样本。示例取三帧，不启动正式测试。

```bash
sha256sum --check --quiet E101-SHA256SUMS
make -j
unset HHI_ATG_E81 HHI_ATG_E82 HHI_ATG_E83 HHI_ATG_E84
unset HHI_ATG_E85 HHI_ATG_E9 HHI_ATG_E10 HHI_ATG_E101 TS_FIXED_PREDICTOR
out=$(mktemp -d)
bin/release/EncoderApp -c cfg/encoder_lowdelay_nx2High.cfg \
  -c cfg/per-sequence/RaceHorsesC.cfg \
  -i "$HOME/videos/classC/RaceHorses_832x480_30.yuv" \
  -fs 224 -f 3 -q 37 --TemporalSubsampleRatio=1 \
  --PrintHexPSNR=1 --SEIDecodedPictureHash=1 \
  -b "$out/stream.bin" -o "$out/enc.yuv"
bin/release/DecoderApp -b "$out/stream.bin" -o "$out/dec.yuv"
cmp "$out/enc.yuv" "$out/dec.yuv"
sha256sum "$out/stream.bin" "$out/dec.yuv"
```

在 `E101-Research.zip` 解开后的 `E101` 目录使用以下命令核对清单、全部表格、ROM、数学例子与 Lean 命题。Lean 版本 4.36.0。离线复核不要求持有视频。研究工作流原始代码在 lab 中，重训和轨迹采集需要对应旧工作树、原始授权源片及观测器，不能在含个人改动的主工程中直接执行生成脚本。研究包不包含视频、码流、检查点或编译产物。

```bash
sha256sum --check --quiet SHA256SUMS
python3 -B verify.py
python3 -B rom101.py
PYTHONPATH=calculator python3 -B -m unittest test_ts_results_ledger.QPResultsTests
g++ -std=c++17 -O3 -Iinclude lab/math101.cpp -o /tmp/e101-proof
/tmp/e101-proof
lean lean/Proof.lean
```

## 四　阶段结论与建议

1. 纯非时域的代表版本 E2 在 C/E 七片短窗为 −1.34151%，新位置两片原生为 @E2N@。G1 的主集为 −1.50530%，不满足速度和存储取舍。
2. 多路观测可组织成不依赖前一层输出的联合地址，统一为有符号迁移量。误差状态通过低频发布调整同一分数。
3. 七片短窗达到 1% 至 1.5% 的不同档位，没有全帧性能保证，也不证明单片普遍达到 1%。
4. 复核中的 D1、E1、E2 分别为 @D1@、@E1@、@E2@。三档在这一轮都低于 105%，均未达到 103% 理想值或 102% 挑战值。E1 的余量不到 0.05 个百分点，不能给出稳定达标承诺。此前单轮进入某个区间不足以证明稳定达标。
5. E2 完整参数布局小于 32 KiB，每子流 968 B，最多 32 次并列读取。压缩文件、展开表、程序指令和动态内存已经分列。
6. 表地址无级联依赖，原始二元算术反馈、近期位值和残差累积仍串行，未声称提升了每周期 bin 数。
7. E2 在相同主组直接优于 E85-M，接近仍需参考标签的 U3 syntax，落后于使用完整时域信息的 U3p deep。时域技术保留为独立储备。
8. 可作为独立提案原型继续评估。需要补充规范位宽、并行可用性、实验标识分配、不同编译器和位深的一致性、实际硬件代价及更广泛内容的验证。
9. 进一步优先研究高密度系数的访问负担、跨表重复判断复用，以及按最坏吞吐量约束的非均匀地址宽度。大表的边际收益已在缩小。未将改变 RDO、量化或像素工具的反馈计入本阶段成绩。

建议正式阶段先比较 Current 与 E2，D1 作为低状态对照，若需要压缩优先再加入 E1。按相同地点与配置核对程序身份、重建、计费位、PSNR 和时间，分开报告 B、C、E。仅给建议，没有提交正式作业。

## 五　脚本需求交接单

1. 轮次与源码　test_ATG_E101，codex/atg-e101，本地 E101-E2-HHI.zip，源码清单 17b048d1。
2. 方法与顺序　原始重训练 Current、E2，候选宏 JVET_BJUT_ATG_E101=1，默认 revision=E2、profile=1，标记 0x7602。
3. 对照与通道　原始 e25ebd6，校验 Core/identity.json。没有新服务器通道要求。
4. 测试矩阵　优先 LB_HIGH、NumSignPred=4、步长 1、QP22/27/32/37，C/E 七片，B 类单列。正式范围待决定。
5. 程序与产物　make -j，核验 EncoderApp、DecoderApp、DecoderAnalyserApp。保留配置、码流、日志、逐点哈希及 CPU 秒。
6. 写表与回传　各分量独立积分、6∶1∶1 加权。保留片名等权及原始逐点资料。
7. 本轮验收　短窗交付，不提交正式队列。等待用户决定后续研究和正式测试。'''
if __name__=='__main__':main()



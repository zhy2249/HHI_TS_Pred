from book import *
from native import *
part='Final';sub=M/part;sub.mkdir(exist_ok=True,parents=True)
def measured():
    j=R/'independent';a={}
    for name in ['points.csv','points3.csv']:
        for v in rows(j/name):
            k=v['case'],v['name']
            if k in a:assert a[k]==v
            assert v['md5']==v['frames']=='3'and v['recon']==v['decoder_recon']
            assert v['encoder_recon']==v['recon']or (v['title']=='BQMall' and v['name']=='Current' and v['check']=='hash_SEI')
            assert sha(j/v['name']/v['case']/'stream.bin')==v['sha256']
            a[k]=v
    assert len(a)==24
    index={(v['title'],v['name'],int(v['qp'])):v for v in a.values()}
    for (k,m),v in a.items():
        b=a[k,'Current']
        for i in ('recon','samples','cfg','sequence','psnr_y_db','psnr_u_db','psnr_v_db'):assert b[i]==v[i]
        v.update(current_bits=b['bits'],current_rate_kbps=b['rate_kbps'],current_psnr_y_db=b['psnr_y_db'],current_psnr_u_db=b['psnr_u_db'],current_psnr_v_db=b['psnr_v_db'])
    result=[]
    for m in ['U2','U3']:
        for name in ('BQMall','Johnny'):
            v=curve(index,name,'Current',m);check(v,next(x for x in rows(j/('curves3.csv'if m=='U3'else 'curves.csv'))if x['title']==name));result.append(v)
    dump(sub/'native_points.csv',list(a.values()));dump(sub/'native_curves.csv',result)
    avg=[dict(method=m,**{k:stat.mean(float(v[k])for v in result if v['method']==m)for k in BD})for m in ['U2','U3']]
    dump(sub/'native_means.csv',avg);print('native means',avg)
    files(part,j,'native_',['scope.json','freeze3.json'])
    files(part,R/'versions/U3p','U3p_',['identity.json'])
    files(part,R/'projected','U3p_',['verified.csv','time.csv','summary.csv','plans.csv','native/verified.json'])
    assert len(rows(sub/'U3p_verified.csv'))==112
    assert all(v['current']==v['samples']and v['md5']=='32'for v in rows(sub/'U3p_verified.csv'))
    cross=rows(R/'projected/cross/receipts.csv')
    assert len(cross)==20 and all(x['current']==x['samples']and x['md5']==x['frames']for x in cross)
    dump(sub/'U3p_cross.csv',cross)
    return result,avg
def bench():
    root=R/'compare7'
    v=rows(root/'time.csv');assert len(v)==168
    all0=rows(root/'summary.csv')
    files(part,root,'paired_',['time.csv','summary.csv'])
    y={(x['case'],x['cycle'],x['method']):x for x in v};assert len(y)==168
    known={x['case']:x for x in rows(R/'cases.csv')if x['scope']in PRIMARY}
    for k in known:
        for t in ['0','1']:
            assert y[k,t,'U3']['input']==y[k,t,'U3p']['input']
            for m in ['Current','U3','U3p']:
                r=y[k,t,m]
                assert r['core']=='4'and r['md5']=='32'and int(r['slot'])+int(y[k,str(1-int(t)),m]['slot'])==2
    data=[]
    for group in ['all','C','E']+TITLES+['22','27','32','37']+list(known):
        keys=[k for k,z in known.items()if group in ('all',k,z['category'],z['title'],z['qp'])]
        for rnd in ('both','0','1'):
            a,b,c=[sum(float(y[k,u,m]['cpu'])for k in keys for u in ('0','1')if rnd in ('both',u))for m in ('Current','U3','U3p')]
            data.append(dict(group=group,cycle=rnd,n=len(keys),current=a,u3=b,projected=c,u3_ratio=100*b/a,projected_ratio=100*c/a,save=100-100*c/b))
    dump(sub/'paired_detail.csv',data)
    assert abs(float(all0[2]['ratio'])-data[0]['projected_ratio'])<1.e-6
    print(data[0]);return data
def report():
    result,avg=measured();data=bench();z=data[0]
    table=['|范围|U3|U3p|相对 U3 用时下降|','|---|---:|---:|---:|']
    for x in data:
        if x['cycle']=='both'and x['group']in ['all','C','E']+TITLES+['22','27','32','37']:
            table.append('|'+('七片'if x['group']=='all'else x['group'])+f"|{x['u3_ratio']:.2f}%|{x['projected_ratio']:.2f}%|{x['save']:.2f}%|")
    points=['|版本|位置|Y|U|V|6∶1∶1|','|---|---|---:|---:|---:|---:|']
    for m in ['U2','U3']:
        for x in result:
            if x['method']==m:points.append(f"|{m}|{x['title']} {x['start']}|"+val(x)+'|')
        points.append(f"|{m}|两片平均|"+val(next(x for x in avg if x['method']==m))+'|')
    doc=body().replace('@NATIVE@','\n'.join(points)).replace('@TIMES@','\n'.join(table)).replace('@TOTAL@',f"{z['current']:.3f}、{z['u3']:.3f}、{z['projected']:.3f}").replace('@SPEED@',f"{z['projected_ratio']:.2f}%").replace('@SAVE@',f"{z['save']:.2f}%")
    worst=max((x for x in data if x['cycle']=='both'and x['group'].startswith('LB_')),key=lambda x:x['projected_ratio'])
    doc=doc.replace('@WORST@',f"{worst['group']}，{worst['projected_ratio']:.2f}%")
    write(d/'05_delivery.md',doc.replace('；','，').strip()+'\n')
    items=['|['+p.name+']('+p.name+')|'+str(sum(1 for _ in p.open())-1)+'|'for p in sorted(sub.glob('*.csv'))]
    write(sub/'README.md','''# E10 · 独立原生点与等价实现核验

Current、U2 cap、U3 deep。LB_HIGH，QP22/27/32/37，步长 1，BQMall 416 与 Johnny 224 各 3 帧。native 表为重训练 Current 的直接原生对比。enc_sec 为应用报告的用户秒，enc_cpu 为可用时记录的进程用户加系统 CPU 秒，缺项留空。BQMall 原版 Current 通过码流内的帧哈希校验编码重建，encoder_recon 留空。其余还对照编码文件。U3p 的入口、四点和七片首尾交错计时分别保留，以 paired_detail.csv 的同轮结果为主，分母为同批 Current。

|查询表|行数|
|---|---:|
'''+ '\n'.join(items)+'\n')
    header='E10　实际编解码与等价实现'
    insert(D/'TS_Predictor_Results_Ledger.md',part,'## 2026-12-17 · '+header+'\n\nLB_HIGH，BQMall 416、Johnny 224 各 3 帧，QP22/27/32/37，原生各 8 点，原始重训练 Current 对照。24/24 通过重建核验，不补点。U3p 复用 U3 码流。\n\n'+'\n'.join(points)+'\n\n[对应点、时间和核验表](results/atg_e10_20261217/Final/README.md)。')
    insert(D/'TS_Predictor_Experiment_Log.md',part,'## 2026-12-17 · '+header+'\n\n原生三帧两片 U3 deep 的等权结果为 −1.30605%。U3p 未改判据和权重，已复核 112 个 U3 码流。[复现与建议](atg_e10/05_delivery.md) · [数据](results/atg_e10_20261217/Final/README.md)')
    insert(d/'README.md',part,'- [实际编解码、等价实现与交付指引](05_delivery.md) · [验证数据](../results/atg_e10_20261217/Final/README.md)')
    insert(M/'README.md',part,'- [实际编解码与等价实现](Final/README.md)')
    file={p.name:sha(p)for p in sorted(sub.iterdir())if p.is_file()and p.name!='catalog.json'}
    write(sub/'catalog.json',json.dumps(dict(experiment=header,config='LB_HIGH',QPs=[22,27,32,37],sequences={'BQMall':416,'Johnny':224},frames=3,reference='e25ebd6',sources=file),ensure_ascii=False,indent=1)+'\n')
    sync()
def body():
    return r'''# E10　原生验证、交付和下一步

## 一　推荐

优先保留 **U3p 的第 1 档 deep** 做后续正式测试，配套保留可读性更好的 U3 作为对照。第 2 档 budget 用于检查平均读取代价。若希望减少与重建模块的耦合，可另测第 4 档 syntax。U3p 与 U3 使用同一套模型、SPS 标记和码流。该轮没有正式全帧结果。

### 重新从视频编码

在拟合、开发和旧主集之外固定 BQMall 416 起点、Johnny 224 起点，各 3 帧，QP22、27、32、37。两片均为曾见片名。U2 的验证位置在测试前指定。U3 使用相同窗口复核，设计和选档使用的是已整理的 C/E 研发结果。没有用原生测试标签训练。第二种策略共用已经开始测试的位置，不能把两种方法视为两次互不相关的盲测。

@NATIVE@

每个分量的质量采用原生程序十六进制 PSNR 还原，检查逐帧值的平均与汇总一致，码率由实际码流重新计数。24 条码流共 72 帧次哈希均正确。每个候选的编码端与解码端重建文件相同，解码文件还与独立 Current 的解码样本逐字节哈希一致。最初使用的解析器要求实验程序专有横幅，原版没有该横幅。改为校验官方参考应用的既有指纹。BQMall 原版四点的临时编码重建未保留，由编码日志、SEI 的逐帧 MD5 与原版解码器核对，解码文件有完整 SHA-256，未补写缺失的编码端 SHA-256。BQMall 的文件含 601 帧，按 8 位 4∶2∶0 的实际帧跨度抽取，未使用配置外的尾帧。

八点编码应用所报用户秒之和为 Current 1,760.46、U2 1,701.32、U3 1,838.04，U3 约 104.41%。同点任务按同一核指定，并行任务在部分时段共享物理资源，测量次序没有平衡。不能把 U2 的较短时间视为可靠加速。额外的同核串行抽查见实验卷。

### 同码流的实现对照

U3 构造通用特征向量，U3p 对每个读取方案追溯所有依赖，只计算被地址引用的表达式和它们的前置量。76 个方案各需 8 至 65 项。每个值都保留原来的无符号 16 位转换及有符号中间量，三元组、阈值、状态和请求行不变。U3p 通过了 C/E 七片四点四档共 112 条 U3 码流、3,584 帧次的原生解码及重建检查。RaceHorsesC 224 起点、QP37 的 3 帧编码逐字节等于 U3，计费 76,824 位。另用 U3p 解码 U3 的 8 条新位置原生流和 12 条 Class B 重放流，共 80 帧次，重建逐点一致。该优化改变生成的指令和临时量，不把减少的表达式个数直接当作节约的时钟周期。

先在 RaceHorsesC 与 FourPeople 的 QP22、37 上交替四轮。U3 deep 与 U3p deep 分别为同轮 Current 的 117.97% 与 112.95%，budget 档分别为 113.83% 与 109.26%。随后补齐七片四点 deep，各两轮，在逻辑核 4 依次解码真实 Current、U3 和 U3p，点内轮换并逆序复测。后两者输入文件哈希逐点相同。三者进程 CPU 总秒分别为 @TOTAL@。U3p 为 Current 的 **@SPEED@**，相对原 U3 用时减少 @SAVE@。下表最后一列是用时下降比例，负值表示回退。

@TIMES@

U3p 的最高点为 @WORST@。同一轮内比较，不能把另一轮的绝对秒数作为分母。仅在该负载下建议采用 U3p。它仍高于此前 E9 的 108% 参考，E10 没有把该线设为验收门槛。跨编译器、频率和缓存布置的优势待复核。

## 二　源码和复现

### 选择包

- `E10-U3p-HHI.zip` 为按需计算的完整工程，`E10-U3-HHI.zip` 为通用实现。解压后根目录为 `HHI`，均含 `source`、配置、构建输入、测试依赖、许可及文件清单。独立的 `E10-U3p-source.zip` 和 `E10-U3-source.zip` 只含源码，需配套相同的构建输入。源码快照独立于 Git 文档提交。
- `E10-U2-HHI.zip` 和 `E10-A0-HHI.zip` 分别保留中间算法及首轮对照。它们的 SPS 编号不通用。U2 标识为 0x6C01 至 0x6C04，默认 2 即 cap。A0 为 0x6A01 至 0x6A12，默认 17。
- `E10-Research.zip` 给出中文报告、训练和重放研究代码、冻结表、关键 Lean 证明、查询表和独立复算入口。`lab` 目录是原始研究工作流，依赖相同工作树、已授权的源片和早期轨迹。`verify.py` 使用随包提供的计算器，无需早期工作树。压缩包不含原视频、参考软件外部权重、试验码流或构建产物。源码内置全部本工具的冻结权重，不需要运行时下载。

### 清洁构建与原生复核

在完整工程包的 `HHI` 目录运行。预期环境为 Ubuntu 22.04、GCC 11.4、CMake 3.22，直接 `make -j` 默认限制同时编译的任务数，禁用 LTO。自有源片路径可由环境变量指定。示例仅取 3 帧。

```bash
sha256sum --check --quiet E10-SHA256SUMS
make -j
unset HHI_ATG_E81 HHI_ATG_E82 HHI_ATG_E83 HHI_ATG_E84 HHI_ATG_E85 HHI_ATG_E9 HHI_ATG_E10
unset TS_FIXED_PREDICTOR
YUV_DIR="$HOME/videos/classC"
out=$(mktemp -d)
HHI_ATG_E10=1 bin/release/EncoderApp \
  -c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/RaceHorsesC.cfg \
  -i "$YUV_DIR/RaceHorses_832x480_30.yuv" -fs 224 -f 3 -q 37 \
  --TemporalSubsampleRatio=1 --PrintHexPSNR=1 --SEIDecodedPictureHash=1 \
  -b "$out/test.bin" -o "$out/enc.yuv"
bin/release/DecoderApp -b "$out/test.bin" -o "$out/dec.yuv"
cmp "$out/enc.yuv" "$out/dec.yuv"
sha256sum "$out/test.bin" "$out/dec.yuv"
```

`source/Lib/CommonLib/TypeDef.h` 集中控制 `JVET_BJUT_ATG_E10`。默认 1，单独打开即可，保持 `CABAC_RETRAINED_INIT=1` 和 TS 当前模式。不需要再开 E85 或 E9。编译非零时，编码器可用 `HHI_ATG_E10` 选择 0 至 4，解码器按 SPS 自动识别。0 输出重训练 Current，无实验扩展。编译控制设为 0 时只能选择 0。独立副本验证了宏关闭后的完整构建、两条原始流解码、三帧码流恢复、错误参数和实验码流拒绝。变更宏后应在独立副本重建并核对启动版本。

|档|名称|SPS 标识|使用建议|
|---|---|---|---|
|0|Current|无|工程回退，正式参照仍用原版|
|1|deep|0x6D01|优先测试|
|2|budget|0x6D02|读取预算对照|
|3|light|0x6D03|轻量对照|
|4|syntax|0x6D04|减少参考像素依赖|

独立复算在研究包的 `E10` 子目录执行。Python 3.10 使用标准库和随包的项目计算器。Lean 4.36.0 仅依赖 Std。下面最后一项需要旁边解开完整工程提供头文件。

```bash
sha256sum --check --quiet SHA256SUMS
python3 -B verify.py
PYTHONPATH=calculator python3 -B -m unittest test_ts_results_ledger.QPResultsTests
lean lean/Interval.lean
g++ -std=c++17 -O3 -fopenmp -Ilab -I../HHI/source/Lib/CommonLib \
  lab/proof_opt.cpp -o /tmp/e10-proof-opt
/tmp/e10-proof-opt
```

逐点指纹和主集重放依次见 A0、Study、Final 查询表。实验脚本使用 C++17、Python、NumPy、SciPy 和 LightGBM 4.6。全量复训先按拟合清单取得原始 Current 码流和观测，再执行 `features.cpp` 的固定抽样，`dictfit.py` 建立条件字典，`frontier.cpp` 和 `frontier.py` 分配读取，`replay_bound.cpp` 与 `bscore.py` 复算码流，`export_bound.py`、`deploy3.py` 及 `projected.py` 分别导出模型与按需代码。不可在含未保存改动的项目上直接执行这些工作树专用生成脚本。重新训练不作为验证已有程序的前置条件。

## 三　回答阶段问题与下一步

1. 独立技术以空间几何、参考亮度和运动配准最强，分别为 −0.704%、−1.012%、−1.093%。历史、频域、更新及系数等均有独立作用，逐项见 A0。
2. 来源的 C 和 E 排序不同。几何与亮度在 E 更有利，结构标签在 C 更有利。样本量不足以给出场景因果结论。
3. 历史和语法路径、几何和频域、参考结构和亮度都有重叠。弱单项仍可能贡献联合区分力。
4. 共同对象是对尚有多种可能的输入状态施加的条件映射。判断共享需要保留后续任务能区分的切口。
5. 单链可以取代级联预测。额外边界的独立增益很小，广义转移并非每种预算都更好。
6. 保留因果顺序、原双状态更新及成熟的整数算术核心。以跨上下文观测补足独立更新的信息不足。局部改写区间只取得约 0.002% 额外节省。
7. 统一技术仍有可观的观察和访存成本。分支条数少不自动意味着硬件速度快。
8. 有序状态和区间尾部扫描直接产生已实现的学习算法。它在有限菜单上给出可复核的解，未证明优于所有已知编码模型。
9. 七片 32 帧的挑战参考已达到，与拟合不重叠的两个时间位置三帧实测支持超过 1% 的平均节省。不能外推成正式全帧达标。
10. 相对 A0 有同口径的节省和更低的实际计算需求。对 S17-36 仍有 +0.08440% 的代价。统一的优势在于一个训练目标、单次请求、可直接分配状态读取预算和可核验的遗忘判据。
11. 有序归约和无需参考像素的结构档提供了硬件选择。仍需解决高密度点、参考图读取、并行边界和表部署。
12. 优先研究把参考图上的动态证据压成按块生成的结构表示，以及让读取预算按局部事件密度变化。可继续检验少量边界是否值得保留。更换算术核心及率失真反馈暂未显示必须立即投入的证据。

正式测试建议先用原始重训练 Current 对比 U3p deep，保留 S17-36 为现有高收益对照。C/E 与 B 各自统计，固定 LB_HIGH、QP22/27/32/37、NumSignPred=4、步长 1，使用规定帧数和原配置。每点核实版本、码流、重建和时间，再比较 Y/U/V 和加权结果。只在原始程序与候选同条件的前提下汇总。此处仅为建议，本轮未提交正式任务。

## 四　脚本需求交接单

1. 轮次与源码　test_ATG_E10_U3p，codex/atg-e10。完整工程包 E10-U3p-HHI.zip，清单 fb92b51e。Git 同步范围为文档。
2. 方法与顺序　原始重训练 Current，U3p 的 JVET_BJUT_ATG_E10=1，启动 revision=U3p profile=1。S17-36 可独立参照。
3. 对照与通道　重训练 Current e25ebd6，程序指纹核对 A0/identity.json。本轮不新增通道任务。
4. 测试矩阵　LB_HIGH，C/E 七片四点，B 短窗另列。正式范围待授权。
5. 程序与产物　EncoderApp、DecoderApp、DecoderAnalyserApp，全工程 make -j。保留配置、哈希、计费位与文件位、精确 PSNR 和时间。
6. 写表与回传　已附 Final 的原生点、投影版复核及计时表，保留各分量和 6∶1∶1。
7. 本轮验收　短窗资料交接，无需提交正式测试作业，等待下一步决定。'''
if __name__=='__main__':report()

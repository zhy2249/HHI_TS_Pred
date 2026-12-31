from solo import *
ledger=codec.ledger
docs=U/'docs/experiments'
dest=docs/'results/atg_tq5_solo'
report=docs/'atg_tq5_solo/README.md'
def table(cols,rows):
 return '\n'.join('| '+' | '.join(map(str,a))+' |'for a in [cols,['---']*len(cols),*rows])
def ins(file,marker,body):
 p=docs/file;t=p.read_text()
 if 'atg_tq5_solo/'in t:return
 assert t.count(marker)==1,(file,marker)
 synced(p,t.replace(marker,body.strip()+'\n\n'+marker))
def verify():
 ledger.self_test()
 a=csvread('signals.csv');q=csvread('solo_qps.csv');p=csvread('solo_points.csv');u=csvread('solo_curves.csv');summary=csvread('solo_results.csv')
 assert len(a)==len(p)==len(q)==24 and len(u)==6 and len(summary)==3
 assert all(r['status']=='complete'and float(r['max_vba_gap_pp'])<1e-8 for r in u)
 assert all(r['status']=='calculated' for r in q)
 assert len({(r['key'],r['method'])for r in a})==len(a)
 profile=csvread('control.csv')
 assert len(profile)==16 and all(r['header_vs_current']=='24' and r['m1_rejected']==r['cross_rejected']==r['current_compatible']=='True'for r in profile)
 for r in a:
    g=r['method'];k=r['key'];n=info(k)
    if g=='Current':en=n['stream'];raw=base/f'current/{k}/rec.yuv'
    else:
        sub=base/f'out/{g[1]}/{k}';en=sub/'test.bin';raw=sub/'checked.yuv'
        original=load(sub/'pass.json')
        assert original['output']==sha(raw)and original['stream']==sha(en)and original['md5']==3
    assert int(r['bits'])==old.count(en.read_bytes())and r['stream']==sha(en)and r['recon']==sha(raw)
    assert np.max(np.abs(metrics(k,raw).mean(0)-np.array([float(r[c])for c in 'YUV'])))<1.e-9
    assert abs(int(r['bits'])*n['fps']/3000-float(r['rate_kbps']))<1.e-9
 for rec in summary:
    xx=[z for z in u if all(rec[f]==z[f]for f in ('model','ref'))]
    assert len(xx)==2
    for idx in ledger.BD:assert abs(float(rec[idx])-st.mean(float(x[idx])for x in xx))<1.e-10
 anchors=[r for r in csvread(V/'anchor.csv')if r['n']=='3']
 assert all(sha(info(z['key'])['stream'])==z['anchor'] for z in anchors) and len(anchors)==8
 write(base/'anchor.csv',anchors)
 write(base/'catalog.csv',[dict(method=l,ref='retrained Current',config='LB_HIGH',n=3,qp='22/27/32/37',sequence='RaceHorsesC / FourPeople',start='160 / 448',data_source='signals.csv',mode='0/'+s,tag=ident,points=8,source_commit='c94f0a0',modeled='original native'if s=='0'else'Current integer rewrite on feedback path + native decode',status='complete')for l,s,ident in [('Current','0','Current'),('F3','3','D603'),('F5','5','D605')]])
 print('verified base',len(a),len(p),len(q))
def update():
 verify()
 checks=csvread('native.csv')
 assert len(checks)==4 and all(q['replay_equal']==q['prior_pixels_equal']=='True'and q['hashes']=='3' for q in checks)
 for q in checks:
    k=q['key'];e=q['method'][-1];d=base/f'native/{e}/{k}'
    assert sha(d/'enc.yuv')==sha(d/'out.yuv')==q['recon']
    assert sha(d/'loop.bin')==q['stream']==sha(base/f'out/{e}/{k}/test.bin')
 p=load('package.json')
 assert sha(U.parent/'TQ5-solo-source.zip')==p['source']
 combined=csvread('solo_results.csv');individual=csvread('solo_curves.csv')
 lines=[]
 for x in combined:
    value=lambda name:next(a['bd_611_pct']for a in individual if a['model']==x['model'] and a['ref']==x['ref']and a['sequence']==name)
    lines.append([x['model'],x['ref'],*['%+.5f%%'%float(n)for n in (value('RaceHorsesC'),value('FourPeople'),*[x[t]for t in ledger.BD])]])
 t=table(['方案','对照','RaceHorsesC','FourPeople','Y','U','V','6:1:1'],lines)
 for f in ['catalog','anchor','signals','checked','control','native','changes','solo_results','solo_points','solo_qps','solo_curves']:
    synced(dest/(f+'.csv'),(base/(f+'.csv')).read_bytes())
 synced(dest/'package.json',(base/'package.json').read_bytes())
 synced(dest/'README.md',f"""# TQ5 独立 F3 和 F5 结果

[说明与交接](../../atg_tq5_solo/README.md) · [实验登记](catalog.csv) · [基准和输入](anchor.csv) · [各点码率与 PSNR](signals.csv)

LB_HIGH、NumSignPred 4、步长 1。8 位输入，10 位重建。RaceHorsesC 的 160、FourPeople 的 448 各起 3 帧，四点 QP22、27、32、37。共 8 个重训练 Current 锚点和 16 个独立候选点。每片每分量先做 PCHIP，按 (6Y+U+V)/8 加权，两片等权。计费按工程排除前后缀 SEI。候选 SPS 相对 Current 各增加 24 bit，已经计入。无补点，无用时评测。

{t}

- [直接配对](solo_points.csv) · [分量与积分区间](solo_curves.csv) · [逐 QP 替换](solo_qps.csv) · [汇总](solo_results.csv)。QP 替换只换该点，其他三点采用对应参考。三组比较直接计算。
- [实际重写与独立解码](checked.csv) · [版本与回退](control.csv) · [QP37 原生抽查](native.csv)。change_header 参考原联合码流的 SPS，header_vs_current 参考 Current 的 SPS。两个候选的重建对各自联合版逐样本一致，非原始 Current 重建。16 点中有 4 项另作独立原生复编码，未作重复计数。
- [版本差异](changes.csv) · [源码包指纹](package.json)。原始锚点和原联合版来源在 [TQ5 数据页](../atg_tq5/README.md)。实测身份独立于上一版，无正式全帧结果。
""")
 synced(report,f"""# 只用 Current 的 CABAC 测试 F3 和 F5

[数据和来源](../results/atg_tq5_solo/README.md) · [原联合版](../atg_tq5/README.md)

关闭 E10 后，两项都保留约 0.27% 的三帧短窗收益。F3 直接相对 F5 为 −0.00168%，逐片方向相反。两项 U 分量均有回退。就本次证据，优先保留无需概率位图的 F5，F3 作为概率标记的对照。不能据此断言 F5 在其他内容、更长片段或不同配置下更好。

{t}

## 实现与验证

独立副本基于 TQ5-HHI.zip。设置 TypeDef.h 中的 JVET_BJUT_ATG_E10=0、CABAC_RETRAINED_INIT=1，JVET_BJUT_TQ5 分别取 3 和 5。独立 SPS 标识 D603 和 D605，0 配 0 为 Current。F3 在实际 CABAC 编解码时读显著性上下文更新前的原始概率行，显式零且行号至少 128 时作标记。F5 不读该行。保留相同逆变换和图像结束后的写回顺序。两版可执行文件均无 E10 模型表或推理函数，能够解码原始 Current，拒绝另一版本和原联合码流。原来的源码包不能靠宏值直接开启这两个独立版本。

本次复用上轮 F3、F5 各自已经经历参考传播的实际原生路径。原 J3-Add 只改变最终算术分配，原始 CABAC 状态仍按相同真值更新。F3 用的概率行也来自这一原始状态。逐条解出原决策，先按 J3 复原每个原始码流并检查字节，再用 Current 整数算术写出同一组决策。重建结果由独立解码器实际取得，核对逐帧 MD5、整段样本、实际码量和首帧 VCL。再用原始视频对两片两版的 QP37 原生复编，四项与重写的完整码流逐字节一致。QP22、27、32 没有重新跑独立编码搜索，因此本轮是固定已有反馈路径的快速对照，不能类推到会修改 RDO 或码率控制的配置。

本地 TQ5-solo-source.zip 保留原清单，默认 0 配 5，SHA-256 为 `{p['source']}`。在独立的 TQ5 完整工程副本覆盖 source 后，按选组分别重新构建普通编解码器。未覆盖原工程。仅按本轮要求测压缩，不比较编码和解码时间。

## 给脚本窗口的实验需求

1. 轮次与源码　TQ5-solo，文档分支 codex/atg-tq5，本页所列独立源码包。
2. 方法与顺序　E10 关闭，TQ5 依次取 0、3、5，启动标识按上文核对。
3. 对照与通道　重训练 Current，LB_HIGH，直接比较 F3、F5 及两者差异。
4. 测试矩阵　RaceHorsesC 160 与 FourPeople 448，各 3 帧，QP22、27、32、37，每方法 8 个点。仅 QP37 另作原生交叉核对。
5. 程序与产物　独立编码器和解码器、信令、整条码流、实际码量、重建校验及 PSNR。
6. 写表与回传　逐片分量、加权和逐 QP 替换。不测时间。
7. 验收范围　已完成本地短测，无服务器和正式全帧任务。
""")
 hdr='## 2026-12-20 · TQ5 独立 F3 和 F5'
 ins('README.md','- 2026-12-20 · [TQ5 熵编码信息复用和变换域重建]', '- 2026-12-20 · [TQ5 仅用 Current 的 F3 和 F5](atg_tq5_solo/README.md) · [四点结果](results/atg_tq5_solo/README.md)')
 ins('results/README.md','- [TQ5 短窗、原生闭环和计时]', '- [TQ5 独立 F3 和 F5](atg_tq5_solo/README.md)')
 ins('TS_Predictor_Experiment_Log.md','## 2026-12-20 · TQ5 熵编码信息复用与变换域重建',hdr+'\n\n[实现和交接](atg_tq5_solo/README.md) · [结果](results/atg_tq5_solo/README.md)。E10 关闭，按真实反馈路径改用 Current 重写。两片各三帧均值 F3 −0.27404%、F5 −0.27214%。两个方案在 U 上回退，彼此的差距很小。四个 QP37 原生抽查码流和重建均与重写相同。不测时间。')
 ins('TS_Predictor_Results_Ledger.md','## 2026-12-20 · TQ5 熵编码信息复用和变换域重建',hdr+'\n\n[来源与核验](results/atg_tq5_solo/README.md) · [逐点](results/atg_tq5_solo/solo_points.csv)。重训练 Current，LB_HIGH，RaceHorsesC 160、FourPeople 448 各 3 帧，四 QP 完整，无补点。16 项整数重写加独立解码，其中 QP37 的 4 项另有原生复编。未测时间。\n\n'+t)
if __name__=='__main__':update() if 'final'in sys.argv else verify()

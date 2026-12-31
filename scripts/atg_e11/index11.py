from report11 import *
token='atg_e11_20261218'
def insert(name,body):
    f=D/name;old=subprocess.check_output(['git','show',identity['prior']+':docs/experiments/'+name],cwd=W,text=True)
    check=re.sub(r'<!-- E11 begin -->.*?<!-- E11 end -->\n\n','',f.read_text(),flags=re.S)
    assert old==check,(name,'existing edits')
    marker='<!-- E104 begin -->';assert old.count(marker)==1
    write(f,old.replace(marker,'<!-- E11 begin -->\n'+body.strip()+'\n<!-- E11 end -->\n\n'+marker))
def result_index():
    href=[]
    for label,folder,prefix in [('主窗','main',''),('独立时间位置','main','cross_'),('B 类三帧和八帧','main','B_'),('筛选与机制','lab',''),('局部量化与滤波前估计','decisions',''),('全路径量化更改与旧模型重放','decisions','reuse_'),('解析公式','extra','Phys_'),('计算预算','extra','Budget_')]:
        href.append([label]+[f'[{text}]({folder}/{prefix}{key}.csv)'for text,key in [('逐点','points'),('逐片','curves'),('平均','means'),('单点替换','qp')]])
    msg='''# E11　实验复核索引

[研究报告](../../atg_e11/README.md) · [程序清单](verification/programs.csv) · [实验包摘要](verification/archives.json) · [样本清单](lab/cases.csv) · [参考身份](lab/identity.json) · [资料目录摘要](catalog.json)

所有百分数按每个片名和每对方法分别积分。QP 表在完整参考曲线中一次替换一个点。原始点表同时列出实际码率、分量 PSNR、摘要和相对 Current 的码率差。计算采用 `scripts/ts_results_ledger.py` 的 `sequence_result`。未补点。筛选表中相同语义的别名可对应不同软件实现，不应再将改名后的行作为独立样本。

'''+table(['范围','原始指标','四点 BD-rate','汇总','QP 分析'],href)
    msg+='''- `CE32` 为四条 C 类与三条 E 类各 32 帧。`CE3` 为两个开发位置。`alt3`、`alt32` 为其他已见过的历史位置。`new3` 是本轮未用于拟合和筛选的两段历史样本。`B3`、`B8` 各自单列。B 类不进七片平均。
- 固定路径资料包括[程序与模型对应](main/registry.csv)、[逐流解码](verification/decoded.csv)、[复编码抽查](verification/encodes.csv)、[跨位置](verification/cross_decoded.csv)、[B 类](verification/B_decoded.csv)、[首帧和后续差值](main/segments.csv)、[各语法族区间对数差](lab/families.csv)。最后一项包含继承区间的影响，不能解释为独立增量。
- 闭环资料包括[局部候选](decisions/closed.csv)、[共同区间交互](decisions/interaction.csv)、[量化重定价](decisions/active.csv)、[改变选择后的真实逐帧值](decisions/frame.csv)、[旧模型传递核验](decisions/reuse_decoded.csv)与[共同区间交互](decisions/active_interaction.csv)。Q3 和 H2 是独立编码输出。旧编码方法加 Q3 是在新闭环路径上的重写。`enc_log_sec` 仅为日志保留值，涉及检查点恢复的运行不宜用于公平计时。
- 量化与表示另附[匹配覆盖](decisions/coverage.csv)、[价格下包络](decisions/envelope.csv)、[有限枚举](decisions/finite.json)、[局部失真](decisions/local.csv)、[预测投影](decisions/projection.csv)和[先后观测](decisions/resolution_means.csv)。理论量不能直接当成 BD-rate。
- [逐树折叠](lab/Front_budgets.csv)、[联合定价](lab/Joint_budgets.csv)、[每轮损失](lab/objective.csv)、[空间几何拟合](extra/exposure.csv)、[频域与占用趋势](extra/slopes.csv)、[受控分层](extra/controlled.csv)以及[模型分裂统计](extra/indications.csv)用于复核选择依据。

## 计时与资源

[交付版本相对锚点的源码变化](verification/changes.csv) · [CommonLib 编译选项](verification/flags.csv)

- [短窗增量判断](time/marginal.csv) · [旧方案配对](time/historical.csv) · [计时前核验](time/identity/before.csv) · [被替代的原记录](time/identity/superseded.csv) · [重复性](time/identity/sensitivity.csv) · [额外动态大小](resources/abi.csv) · [参数与运算](resources/costs.csv) · [程序段大小](resources/sizes.csv) · [合成样本编码计时](time/encoder.csv)
- [WPP 与 Tile](verification/parallel.csv) · [关宏及拒绝错误标识](verification/fallback.json) · [各包回退](verification/runtime_off.csv) · [两帧样本清单](verification/portable.csv) · [选择变化后的配对计时](time/selection/pairs.csv)
'''
    msg+='\n'+table(['同一轮内对照','每次原始 CPU','逐点双向','按类、片和 QP','汇总'],[[label,*[f'[{q}](time/{k}/{f}.csv)'for q,f in [('记录','clock'),('点表','per_point'),('分组','groups'),('秒数和总比','totals')]]]for label,k in [('主要基准和高容量','main'),('同流等价与压力','pilot'),('优化及联合定价','next'),('解析概率压力点','scale'),('历史效率与新增开销','increment')]])
    write(M/'README.md',msg.rstrip()+'\n')
    files=sorted(p for p in M.rglob('*')if p.is_file()and p.suffix in ['.json','.csv']and p.name!='catalog.json')
    meta=dict(title='E11',scope='LB_HIGH',qps=[22,27,32,37],primary='CE32',subsample=1,sign_predictions=4,imputed=0,complete_sequences=False,baseline=identity,tools={'curves':sha(W/'scripts/ts_results_ledger.py'),'bd':sha(W/'scripts/ts_fixed_analyze.py')},sources={p.relative_to(M).as_posix():sha(p)for p in files})
    write(M/'catalog.json',json.dumps(meta,ensure_ascii=False,indent=1)+'\n')
def ledger():
    def listing(z):return table(['方法','参考','范围','片数','Y','U','V','6∶1∶1'],[[x['method'],x['reference'],x['scope']+' '+x['category'],x['sequences'],*[n(x[k])for k in BD]]for x in z])
    title='## 2026-12-18 · E11　信息表示与概率建模的协同选择\n\n'
    settings='原始重训练 Current，LB_HIGH，NumSignPred 4，步长 1，QP 22、27、32、37，四点各分量独立积分，6∶1∶1。未补点，未执行正式全帧。\n\n'
    body=title+settings+'### 固定路径 32 帧与原生解码\n\n各 E11 版本 28/28 点。C 四片与 E 三片，CE 为七片等权。F4、F5 分别与 B4、B5 共用码流。\n\n'
    body+=listing([x for x in rows(out/'means.csv') if x['method']in tags and x['reference']=='Current'])
    body+='### 既有方法的直接对照\n\n'+listing([x for x in rows(out/'means.csv') if x['method']in ['B2','V2','V3','V4','F4','F5','J64','J128','T1'] and x['reference']in ['K2','W1','M4']and x['category']=='CE'])
    body+='### 三帧开发与独立交叉位置\n\n开发组三帧两片，八点。Q1、Q2、D1、R1、Q3、H2 为原生闭环，H1+Q3 与 H2 字节一致。其他加 Q3 条目为重写并独立解码。跨位置 C/E 两片三帧八点。B 类三帧两片八点，八帧一片四点，单列。\n\n'
    body+=listing([x for p in [trials/'means.csv',trials/'reuse_means.csv']for x in rows(p)if x['category']=='CE'and (x['method']in ['Q1','Q2','R1','D1','B1','H1','Q3','H1+Q3'] or x['reference']!='Current')])
    body+=listing([x for p in [out/'cross_means.csv',out/'B_means.csv']for x in rows(p)if x['reference']=='Current' and x['category']in ('B','CE')and x['method']in tags])
    body+='[E11 点表和复核入口](results/'+token+'/README.md) · [来源摘要](results/'+token+'/catalog.json)\n'
    insert('TS_Predictor_Results_Ledger.md',body)
    insert('TS_Predictor_Experiment_Log.md',title+settings+'''从既有条件概率中区分形成系数、报价及恢复信息三个时刻。Q1、Q2、D1 复核有限的量化备选，R1 改变条件重建点。T1 用于检验高容量概率的可达收益，J 组在固定拓扑内重新分配价格。H1 用相对面积、频谱跨度和非零占用描述条件几率。H2 将其中一部分移到 DQ 状态竞争前。另用已改变的量化路径检验原有方法的新增收益。

T1 七片短窗相对 Current 为 −1.7469%，开销较高。低开销方案按直接增量单独复核，以原有效率为优先参照，每增 1% 节码至多增加 8% 解码时间。已关闭公共优化。证据、负例和复现边界详见 [报告](atg_e11/README.md) 和 [台账](results/atg_e11_20261218/README.md)。''')
    insert('README.md',title+'[理论、候选与工程交付](atg_e11/README.md) · [原生短窗和码流验证](results/'+token+'/README.md) · [增量成本](atg_e11/08_timing.md)')
    insert('results/README.md',title+'[E11 试验索引]('+token+'/README.md) · [直接增量与计时]('+token+'/time/marginal.csv) · [程序身份]('+token+'/verification/programs.csv)')
if __name__=='__main__':result_index();ledger();sync()




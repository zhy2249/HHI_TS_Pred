from report import *
base='2989101f0a23bce4b738b174fa4045300d81a2b9'
docs=W/'docs/experiments'
where=docs/'atg_e10_mixed'
output=data_dir/'nj3/q1';textfile=where/'nj3_q1_results.md'
def git(*a):return subprocess.check_output(['git','-C',W,*a]).decode()
def original(f):return git('show',base+':'+str(f.relative_to(W)))
def publish():
 assert git('rev-parse','HEAD').strip()==base and git('branch','--show-current').strip()=='codex/atg-e10-mixed'
 assert not git('diff','--cached','--name-only')
 path=root/'work/pubmarks.json'
 manifest=rd(path)if path.exists()else{}
 items={}
 def add(f,text):
  ref=str(f.relative_to(W))
  if f.exists():
   if ref in manifest:assert sha(f)==manifest[ref]
   else:assert f!=textfile and f.parent!=output and f.read_text()==original(f)
  if f.parent==output or f==textfile:
   assert not re.search(r'/(?:home|mnt|tmp)/|[a-z]:\\|password\s*=|api[_-]?key\s*=|auth[_-]?token\s*=',text,re.I),f
   assert not any(s.endswith(' ')for s in text.splitlines()),f
  items[f]=text.rstrip()+'\n'
 def insert(f,needle,msg):
  t=original(f);i=t.rfind('\n',0,t.index(needle))+1;add(f,t[:i]+msg+'\n\n'+t[i:])
 files='modes aliases spec cases points proof changes direct curves decomp qp qp_mean native decode access family_by_case totals detail resources schedule cpu timing elapsed rounds jitter key macro packages files apps'.split()
 for k in files:add(output/(k+'.csv'),(tables/(k+'.csv')).read_text())
 title,body=(release/'NJ3-Q1.md').read_text().split('\n',1)
 add(textfile,title+'\n\n[11 族主表](../results/atg_e10_mixed/nj3/q1/key.csv) · [数据说明与核对](../results/atg_e10_mixed/nj3/q1/README.md) · [宏 386 原补测](../results/atg_e10_mixed/nj3/s386/README.md)\n'+body)
 add(output/'README.md',"""# NJ3-Q1　宏 386 的 Q 族冻结拆分

[报告](../../../../atg_e10_mixed/nj3_q1_results.md) · [各族收益与时间](key.csv) · [全部开关](modes.csv)

## 结果范围

- [输入](cases.csv)为 64 个历史工作点，window 标出原始四套窗口，pools 指去重的 LB 四片 C、三片 E、七片与 RA 四片 C。汇总有交集，不作重复加权。
- [点表](points.csv)包含每模式 64 点。码量、kbps、PSNR 和 Current 参考同列，码量含实验信令，排除核验 SEI。输入指纹 source、输出 digest。[重放核验](proof.csv)中 reference 和 full 指完整文件复现，empty_payload 指追加模式标识之前的文件。
- [分量及直接对照](direct.csv)、[逐序列](curves.csv)、[语法族分解](decomp.csv)。试验对参照直接计算，负值为节省。solo 为单开，same_header 为单开对同信令 Empty，add_N 为保留 N 再加本族，last_Q 和 last_Full 分别为 Q 内及完整 386 末加，remove 为移除代价。
- [QP 逐片](qp.csv)及[QP 汇总](qp_mean.csv)的每项只替换一个 QP，其余三个点取该行参照。这些结果不能相加。四点齐全，无补点。
- [查表及存储](resources.csv)、[冻结物理表](spec.csv)、[恒等开关](aliases.csv)、[主窗访问](access.csv)、[按点访问](family_by_case.csv)、[调用总量](totals.csv)、[族内上下文线索](detail.csv)。后者以及 gain 字段是名义节省，正值有利。Q12 不消耗预测权值。
- [计时顺序](schedule.csv)、[逐次记录](cpu.csv)、[同核对照](timing.csv)、[工作点](elapsed.csv)、[按轮](rounds.csv)及[基线波动](jitter.csv)。时间比参照为 100%。delta_pp 按 Current 秒数归一。计时含预热，轮号 0 不纳入统计。
- [原生复编码](native.csv)和[解码复核](decode.csv)为流程一致性验证。[关闭与非法宏](macro.csv)、[源码变化](changes.csv)、[完整源码指纹](files.csv)、[构建程序](apps.csv)、[交付物](packages.csv)。原始视频、日志、源码、训练权值、码流和构建产物不随文档分支上传。
""")
 insert(docs/'README.md','atg_e10_mixed/nj3_results.md','- 2026-12-28 · [NJ3-Q1 冻结权值拆分 Q 的 11 族](atg_e10_mixed/nj3_q1_results.md) · [明细](results/atg_e10_mixed/nj3/q1/README.md)')
 insert(where/'README.md','nj3_results.md','2026-12-28 · [NJ3-Q1 单族收益与整模去一](nj3_q1_results.md) · [成本与逐点记录](../results/atg_e10_mixed/nj3/q1/README.md)')
 insert(docs/'results/README.md','atg_e10_mixed/nj3/README.md','- 2026-12-28 · [NJ3-Q1 语法族单开和整模末加](atg_e10_mixed/nj3/q1/README.md)')
 insert(data_dir/'README.md','nj3/README.md','2026-12-28 · [NJ3-Q1 语法族拆分](nj3/q1/README.md)')
 insert(data_dir/'nj3/README.md','s386/README.md','[Q1 冻结权值与 386 去一对照](q1/README.md)')
 insert(where/'n_experiment_numbers.md','**现行清单**','**宏 386 的 Q 族拆分**　[Q1 开关](../results/atg_e10_mixed/nj3/q1/modes.csv) · [11 族实测](nj3_q1_results.md)。沿用 Q06～Q19 中原有的 11 个语法族标签，不改动现行 N 系列编号。')
 z=idx(get('direct'),'trial','ref','scope','cfg')
 tab=[]
 for u in ['N','Q','Full',*map(qlabel,F)]:
  for c in cfgs:
   tr=[(u,'Current')]if u in ('N','Q','Full')else[(real(u),'Current'),('Full',real('Full-'+u))]
   if u=='Full':tr.append(('Full','N'))
   for x,y in tr:
    a=z[x,y,'main',c]
    tab.append([u,c,x,y,*[pc(a[j],5)for j in led.BD]])
 t='''## 2026-12-28 · NJ3-Q1 冻结宏 386 的 Q 族拆分

LB_HIGH 32 帧和 RA_HIGH 33 帧，QP22/27/32/37。主窗 BQMall、Johnny。四个历史窗口集合计 64 点×53 身份，固定决策整数重放，逐点核对原 Current 及 386。无缺点、无补点。Q12 恒等映射，未另计新流。非正式全帧。

[全部直接比较](results/atg_e10_mixed/nj3/q1/direct.csv) · [逐点](results/atg_e10_mixed/nj3/q1/points.csv) · [逐片](results/atg_e10_mixed/nj3/q1/curves.csv) · [单 QP 替换](results/atg_e10_mixed/nj3/q1/qp_mean.csv) · [核验索引](results/atg_e10_mixed/nj3/q1/README.md)

'''+grid('目标 配置 试验 参照 Y U V 6∶1∶1',tab)
 insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-28 · NJ3 宏 386',t)
 for f,v in items.items():
  put(f,v);manifest[str(f.relative_to(W))]=sha(f);put(path,manifest)
 for f in items:
  if f.suffix=='.md':
   for link in re.findall(r'\]\(([^)]+)\)',items[f]):
    if 'q1/'in link or 'nj3_q1'in link or f in (textfile,output/'README.md'):assert (f.parent/link).is_file(),(f,link)
 put(root/'work/allow',''.join(t+'\n'for t in sorted(manifest)))
 print(len(items),'documents')
if __name__=='__main__':publish()

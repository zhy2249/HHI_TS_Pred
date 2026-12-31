from report import *
base='e97672a8f6026395660b8d0bb86abc3e5ced7def'
docs=W/'docs/experiments'
where=docs/'atg_e10_mixed'
output=data_dir/'nj3/q2';textfile=where/'nj3_q2_results.md'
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
 files='modes links cases validation points proof changes direct curves qp qp_mean summary increment joint parts outside cost cost_tasks activity inputs choices banks design development dev_summary dev_tasks growth final repeat native decode schedule cpu timing elapsed iterations noise key macro packages files apps catalog'.split()
 for k in files:add(output/(k+'.csv'),(tables/(k+'.csv')).read_text())
 title,body=(release/'NJ3-Q2.md').read_text().split('\n',1)
 add(textfile,title+'\n\n[主表](../results/atg_e10_mixed/nj3/q2/key.csv) · [全部直接比较](../results/atg_e10_mixed/nj3/q2/direct.csv) · [数据说明与复核](../results/atg_e10_mixed/nj3/q2/README.md) · [Q1 对照](nj3_q1_results.md)\n'+body)
 add(output/'README.md',"""# NJ3-Q2　预测模式和 LFNST 多任务共享

[技术报告及交接](../../../../atg_e10_mixed/nj3_q2_results.md) · [主表](key.csv) · [身份登记](catalog.csv) · [Q1 原分解](../q1/README.md)

## 查询

- [宏和 SPS](modes.csv)中 0 为原始重训练 Current。386、508、517、567 分别为原模型 R、预选有符号 S、紧凑 K、非负倍率 V 的完整实现。每族内部训练四个任务。其余语法均保留宏 386 的实现。[逻辑开关](links.csv)有 224 个名称，映射到 221 个实际身份。范围列 0 为仅选中族，1 为回填，2 为仅 Q。arms 前后四个数分别是 Q06 与 Q14 的任务取表方式，0 关闭，1 原模型，其余对应[模型库](banks.csv)。
- [输入](cases.csv)为 64 个历史工作点，按 case 可关联[逐点](points.csv)、[轨迹核验](validation.csv)及[重放复现](proof.csv)。重建一致，PSNR 取已验证 Current。每点保留码量、标识、参考、kbps 和 SHA-256。
- [配置及分量](direct.csv)、[逐序列](curves.csv)、[各版对照](summary.csv)中 trial 相对 ref。负值节码，wins 为总比特严格更少的点数。main、hold、extra 和 later 四个窗口不重叠。LB7、LBC、LBE、RAC 从上述位置取样，不能重复合计。[不含主窗两片](outside.csv)另取各配置五个不同内容，重复位置先作片内平均，wins 是节码的片数。
- [独立和替换顺序](increment.csv)依次为 standalone 对 Current、delta 对原单族、after_other 在单开另一族后加本族、last 完整版本末加、alone_full 仅将本族换新、after_swap 另一族已换新再替换本族。[联合](joint.csv)直接对 Current、原两族、507 或 386。[子任务](parts.csv)按 R、S、K 列单开、末加和关闭。f=2、3 代表 Q06、Q14。[单 QP 逐片](qp.csv)及[按配置](qp_mean.csv)只替换单点，其他三个 QP 用参照，不能相加。
- [BVI 来源](inputs.csv)、[地址构造](growth.csv)、[设计](design.csv)、[开发](development.csv)、[评分](dev_summary.csv)、[按任务](dev_tasks.csv)、[冻结方案](choices.csv)、[定稿](final.csv)、[重复训练](repeat.csv)。开发费用为名义码长，测试结果采用短窗整数重放。BVI 参与训练，CTC 不参与训练。
- [逐事件汇总](activity.csv)、[按子任务读表](cost_tasks.csv)和[查表成本](cost.csv)。[同核用时](timing.csv)、[逐点](elapsed.csv)、[逐轮](iterations.csv)、[波动](noise.csv)、[运行顺序](schedule.csv)和[CPU 秒数](cpu.csv)。主计时 6 轮，补充 2 轮，轮 0 预热。Previous 为 Q1 的 386 原程序，R-F 为新程序走原 386。
- [小样](native.csv)、[解码核验](decode.csv)、[关闭及非法宏](macro.csv)、[源码变化](changes.csv)、[文件清单](files.csv)、[构建](apps.csv)、[交付指纹](packages.csv)。视频、码流、源码、模型权值、原始轨迹和二进制程序不随文档分支上传。
""")
 insert(docs/'README.md','atg_e10_mixed/nj3_q1_results.md','- 2026-12-28 · [NJ3-Q2 多任务共享及回填宏 386](atg_e10_mixed/nj3_q2_results.md) · [独立、联合与增量](results/atg_e10_mixed/nj3/q2/README.md)')
 insert(where/'README.md','nj3_q1_results.md','2026-12-28 · [NJ3-Q2 预测模式与 LFNST 共享优化](nj3_q2_results.md) · [成本与逐点记录](../results/atg_e10_mixed/nj3/q2/README.md)')
 insert(docs/'results/README.md','atg_e10_mixed/nj3/q1/README.md','- 2026-12-28 · [NJ3-Q2 有符号共享与独立对照](atg_e10_mixed/nj3/q2/README.md)')
 insert(data_dir/'README.md','nj3/q1/README.md','2026-12-28 · [NJ3-Q2 多任务预测与 386 对照](nj3/q2/README.md)')
 insert(data_dir/'nj3/README.md','q1/README.md','[Q2 预测模式与 LFNST 的共享权值](q2/README.md)')
 insert(where/'n_experiment_numbers.md','**宏 386 的 Q 族拆分**','**宏 386 中 Q06、Q14 的共享权值**　[Q2 完整和子实验](../results/atg_e10_mixed/nj3/q2/links.csv) · [主表](../results/atg_e10_mixed/nj3/q2/key.csv) · [报告](nj3_q2_results.md)。508、517、567 是完整方案，511、520、570 是两族合开。沿用现有 N 和 Q 标签。')
 z=idx(get('direct'),'trial','ref','scope','cfg')
 summary=[]
 for u in ['06','14','Pair','F']:
  for tag in ['R','S','K','V']:
   for c in cfgs:
    x=tag+'-'+u
    for y in ['Current']+(['R-'+u]if tag!='R'else[]):
     a=z[x,y,'main',c]
     summary.append([tab[x,]['id'],c,x,y,*[pc(a[j],5)for j in led.BD]])
 t='''## 2026-12-28 · NJ3-Q2 预测模式与 LFNST 多任务共享

LB_HIGH 32 帧，RA_HIGH 33 帧，QP22/27/32/37。主窗 BQMall、Johnny。四套历史窗口共 64 点×221 实际身份。独立训练集为 BVI-DVC 29 源，主表使用 CTC 固定决策整数重放。四点完整，无补点。非正式全帧。原生复编码 9 个小样单列。

[模式](results/atg_e10_mixed/nj3/q2/catalog.csv) · [逐点](results/atg_e10_mixed/nj3/q2/points.csv) · [逐片](results/atg_e10_mixed/nj3/q2/curves.csv) · [全部对照](results/atg_e10_mixed/nj3/q2/direct.csv) · [单 QP 替换](results/atg_e10_mixed/nj3/q2/qp_mean.csv) · [来源及说明](results/atg_e10_mixed/nj3/q2/README.md)

'''+grid('宏 配置 试验 参照 Y U V 6∶1∶1',summary)
 insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-28 · NJ3-Q1',t)
 for f,v in items.items():
  put(f,v);manifest[str(f.relative_to(W))]=sha(f);put(path,manifest)
 for f in items:
  if f.suffix=='.md':
   for link in re.findall(r'\]\(([^)]+)\)',items[f]):
    if 'q2/'in link or 'nj3_q2'in link or f in (textfile,output/'README.md'):assert (f.parent/link).is_file(),(f,link)
 put(root/'work/allow',''.join(t+'\n'for t in sorted(manifest)))
 print(len(items),'documents')
if __name__=='__main__':publish()

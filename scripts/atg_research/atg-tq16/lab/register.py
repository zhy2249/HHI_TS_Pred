from core import *
import shutil
d=P(os.environ['S']);f=d/'atg_tq16';v=d/'results/atg_tq16'
for name in 'inputs origin ingest pairs'.split():shutil.copy(data/(name+'.csv'),v)
for name in 'comparison comparison_mean robust stress_mean filter_mean identity graph training graph_train baseline_mean book single limit_eval decode_mean intra_mean example work operators checks'.split():shutil.copy(out/(name+'.csv'),v)
write('catalog',[dict(anchor='Current source 6d0082bf',cfg=cfg+'_HIGH',frames=frames,scope=role,points=len([i for i in ids(role)if rows[i]['cfg']==cfg]),status='archived data, offline numerical proxy only, no new native RD points',table='comparison.csv')for role in ['learn','select','eval']for cfg,frames in [('LB',32),('RA',33)]],v)
def add(p,k,t):
 s=p.read_text()
 if 'atg_tq16/'in s:return
 i=s.index(k);p.write_text(s[:i]+t+'\n\n'+s[i:])
add(d/'README.md','- 2026-12-22 · [TQ15','- 2026-12-22 · [TQ16 概率、量化格点与可恢复的 MTS 变换基](atg_tq16/README.md) · [原矩阵、联合重选与上界](results/atg_tq16/README.md)')
add(d/'results/README.md','- [TQ15','- [TQ16 显式 MTS 替代、地址竞争与候选算量](atg_tq16/README.md)')
add(d/'TS_Predictor_Experiment_Log.md','## 2026-12-22 · TQ15','''## 2026-12-22 · TQ16　概率、量化格点与可恢复的 MTS 变换基

[算法与交接](atg_tq16/README.md) · [逐点结果](results/atg_tq16/README.md)。原重训练 Current 的 113,063 个显式 MTS 赢家均可按整数矩阵恢复。按同样的离线费用重新选择，九个留出窗口上，完全替代 F 损失 0.45175% 至 0.73413%。局部替换三个地址的 RP 在同一可行方向表下节省 0.03523% 至 0.08304%，指定情形为 0.06057%，按旧最终误差复核为 0.00729%。范围来自档案缺少完整帧内方向表。保留原 MTS。未验证实际节码或 2% 整机开销。68 条 Lean 命题、40 张数学复算表，不运行编解码器、重放或计时。''')
add(d/'TS_Predictor_Results_Ledger.md','## 2026-12-22 · TQ15','''## 2026-12-22 · TQ16　显式 MTS 与联合变换基

[覆盖](results/atg_tq16/catalog.csv) · [来源](results/atg_tq16/inputs.csv) · [逐窗离线数值](results/atg_tq16/comparison.csv)。原重训练 Current，复用 LB_HIGH 21 个 32 帧和 RA_HIGH 5 个 33 帧窗口。数学重选与误差复核，无新增实际码点、分量 PSNR、Y/U/V 或 6∶1∶1 BD-rate、整机时间与补点。''')
for p in [*f.glob('*.md'),*v.glob('*.md')]:
 for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if '://' not in link:assert (p.parent/link).is_file(),link
print('verified',len(list(f.iterdir())),len(list(v.iterdir())))

from pathlib import Path as P
import re
docs=P('../../docs/experiments')
note=docs/'atg_e10/06_A0_RA1.md'
report=P('QA.md').read_text()
assert '结果' in report and '组 0' in report and '全帧' in report
assert not note.exists()
note.write_text(report)
def insert(f,k,entry):
 path=docs/f
 text=path.read_text()
 assert k in text and '06_A0_RA1.md' not in text
 if f.startswith('TS_Predictor_'):text=text.replace('最后更新于 2026-12-18。','最后更新于 2026-12-19。',1)
 path.write_text(text.replace(k,entry+'\n\n'+k,1))
insert('README.md','<!-- E10 index -->','- [E10 A0 / RA1 三组源码和随机接入复核（2026-12-19）](atg_e10/06_A0_RA1.md)')
insert('atg_e10/README.md','## 约定','- [A0 / RA1 三组源码、版本标识与短码流兼容性](06_A0_RA1.md)')
insert('TS_Predictor_Experiment_Log.md','<!-- E10 A0 -->','''## 2026-12-19 · E10 A0 / RA1 三组源码适配

组 1、3 在 SPS 有重排时改用两表内的有效参考，运动索引回到所属切片解释，CRA 独立起解与连续解码比对。保持模型、低延迟规则和组 2 不变。对照、宏和宿主构建记录见[兼容性核验](atg_e10/06_A0_RA1.md)。只做本地短测，不启动正式测试。''')
insert('TS_Predictor_Results_Ledger.md','<!-- E10 A0 -->','''## 2026-12-19 · E10 A0 / RA1 兼容性核验

宏 0～3，QP 37，NumSignPred 4。RA_HIGH 的 RaceHorsesC 裁剪各 41 帧，另从 CRA 独立解码 9 帧。LB_HIGH 的 BasketballDrive 原分辨率各 2 帧，组 1、3 另测裁剪片 9 帧。重建一致，未补点。仅做一致性检查，Y/U/V 与 6∶1∶1 BD-rate 均未测，未登记为正式率失真曲线。[逐组清单及指纹](atg_e10/06_A0_RA1.md#结果)''')
for path in (note,docs/'README.md',docs/'atg_e10/README.md',docs/'TS_Predictor_Experiment_Log.md',docs/'TS_Predictor_Results_Ledger.md'):
 s=path.read_text()
 if path!=note:assert (path.parent/re.search(r'\]\(([^)]+06_A0_RA1.md|06_A0_RA1.md)',s)[1]).resolve()==note.resolve()
 print(path,len(s))

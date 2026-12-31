from analysis_ma import *
if __name__=='__main__':
 date=ix(read('clock_summary'),'cfg','method')
 rows0=ix(read('bundles'),'cfg','run')
 t=[]
 for g,choices0 in [(1,[4,6]),(2,[4,7]),(3,[6,7])]:
  n=label(g,0)
  def act(z):return '、'.join(f"{float(date[c,z]['ratio_pct']):.2f}%"for c in ['LB','RA'])
  t.append(f"- 组 {g} 完整版的 LB、RA 解码比分别为 {act(n)}。")
  for i in choices0:
   seq=label(g,i)
   t[-1]+=f"A{i} 为 {act(seq)}。"
 t.append('- W1 的受限重训中，SP、HSPF 和全部特征各自保持原来的表预算。HSPF 的 LB、RA 解码比分别为 '+act('G2_B7')+'，完整重训为 '+act('G2_B8')+'。逻辑判断数的变化并不会等比例转化为时间变化。')
 put(lab/'time_note.md','\n'.join(t)+'\n')
 print('\n'.join(t))
 print('cfg method ratio avg parent worst 4 rounds')
 for t in sorted(date.values(),key=lambda z:(z['cfg'],z['method'])):
  if t['method']=='off' or t['rounds']=='4':
   print(t['cfg'],t['method'],*[format(float(t[k]),'.3f')if t[k] else '-'for k in ['ratio_pct','vs_A8_pct','worst_pct','low_round_pct','high_round_pct']])


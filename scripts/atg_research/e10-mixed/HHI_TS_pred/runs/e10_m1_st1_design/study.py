import os,zipfile,hashlib,csv,statistics as st,re,sys,collections
from pathlib import Path
M=Path(os.environ['M']);D=Path(os.environ['D']);S=Path(os.environ['B']);A=Path(os.environ['OLD']);C=D/'results/atg_e10_mixed';O=Path(os.environ['P'])/'e10-mixed'
sys.path.insert(0,str(M/'scripts'))
import ts_results_ledger as led
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(p,rows):
 with p.open('w',newline='',encoding='utf-8')as f:
  c=csv.DictWriter(f,list(rows[0]),lineterminator='\n');c.writeheader();c.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
modules=[
 ('H','跨语法短历史','最近四个常规事件的 Context 和位值、原始行及其差分','不读邻块、额外概率分量、参考图或长历史 Trail','短移位寄存器，上一 bin 的真值依赖','全局'),
 ('S','当前图邻块结构','左上邻块几何、接触、跳过与残差存在','无频带、当前独立路径、参考标签','邻块元数据读取和边界遍历','全局'),
 ('F','邻块频域摘要','已完成邻块频带、填充及其边界聚合量','无独立邻块形状、模式、当前系数进度','频域摘要与边访问','全局'),
 ('V','参考亮度纹理','参考亮度、纹理、同位置帧差','无运动矢量、位移采样、标签及显式 G 条件','参考像素读取','帧间'),
 ('R','参考编码结构','参考图块面积、模式和频率标签的同位置查询','无参考样点和运动场读取','跨图标签存储、写入及访问','帧间'),
 ('M','纯运动场','主参考图已有运动向量、方向、覆盖和离散程度','无参考亮度、配准残差、结构图和显式 G 条件','运动场访问与可用性判定','帧间'),
 ('X','运动配准差异','只把位移对齐后的差异统计送入预测器','不输入独立原始纹理、运动幅值或标签分数','需要运动场和参考像素，按一项完整联合工具计价','帧间'),
 ('P','当前语法路径','当前分支、合法划分、当前块几何与已确定模式','无跨事件队列、邻块指标及系数进度','当前节点信息复用','全局'),
 ('A','概率内部状态','Current 快慢状态、更新窗口、权重及其差异','无外加误差滤波、历史队列或在线校准','现有概率状态额外读出','全局'),
 ('K','当前系数过程','当前 TU 扫描、末位、显著性及已知局部幅值统计','无相邻块频谱及外部历史','扫描状态与已知系数复用','系数'),
 ('G','参考几何与质量','仅主参考距离、排列、QP 差、主次间隔、主图类型','无参考像素、运动场、参考结构图读取','参考表和切片头，子流内复用','帧间'),
 ('C0','独立偏置校准','Current 原始行与已解误差驱动 W1 的偏置分支','静态分数为零，无斜率驱动，不宣称全 W1 校准','少量动态状态、误差反馈','校准槽')]
trials=[dict(id='00',run='ST1_00_ref',module='Current',name='重训练 Current',stage='基准',reference='none',inputs='基线原有信息',exclude='无额外预测器',cost='原始基线',scope='全部',macro='absent',sps='none',identity='TS_FIXED_PREDICTOR=current',status='archived_reference')]
for i,(sym,desc,inputs,ban,cost,scope)in enumerate(modules,1):
 trials.append(dict(id=f'{i:02}',run=f'ST1_{i:02}_{sym}',module=sym,name=desc,stage='首批'if i<=7 else '补充',reference='ST1_00_ref',inputs=inputs,exclude=ban,cost=cost,scope=scope,macro=str(i),sps=f'0x{0xCF00+i:04X}',identity=f'E10-M1-ST1 id={i:02} module={sym}',status='planned'))
points=read(C/'catalog.csv')
def plan():
 assert sha(O/'source.zip')=='39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71'
 write(S/'tools.csv',trials)
 sched=[]
 for m in trials:
  for x in points:
   sched.append(dict(run=m['run'],reference=m['reference'],config=x['config']+'_HIGH',sequence=x['sequence'],start=x['start'],frames=x['frames'],stride=1,qp=x['qp'],ip=x['ip'],case=x['case'],current_sha256=x['source'],status=m['status']))
 assert len(set((r['run'],r['case'])for r in sched))==208
 write(S/'schedule.csv',sched)
def historic():
 led.self_test()
 tp=read(A/'A0_points.csv'); q=read(A/'A0_qp.csv');old=read(A/'A0_curves.csv');means=read(A/'A0_means.csv'); dec=read(A/'A0_decoded.csv')
 refs={b['case']:b for b in tp if b['scope']=='CE32' and b['name']=='Current'}
 targets={b['case']:b for b in points if b['config']=='LB'}
 assert len(targets)==8 and len(refs)==28 and all(refs[k]['sha256']==b['source'] for k,b in targets.items())
 assert all(b['config_sha']==__import__('json').loads((A/'identity.json').read_text())['cfg'] for b in targets.values())
 prior=[];curves=[];n=0
 for m in 'HSFVRMPAK':
  rows=[t for t in tp if t['scope']=='CE32' and t['name']==m]
  assert len(rows)==28
  for b in rows:
   d,=[l for l in dec if l['method']==m and l['case']==b['case']]
   assert b['status']=='replay_decoded' and d['input']==b['sha256'] and d['samples']==d['current'] and d['md5']==b['frames']=='32'
   assert refs[b['case']]['bits']==b['current_bits'] and refs[b['case']]['rate_kbps']==b['current_rate_kbps']
   for k in 'yuv':assert refs[b['case']]['psnr_'+k+'_db']==b['psnr_'+k+'_db']==b['current_psnr_'+k+'_db']
  matched=[]
  for t in sorted({b['title']for b in rows}):
   batch=[]
   for r in rows:
    if r['title']!=t:continue
    d=dict(qp=int(r['qp']),status='measured',anchor_record_status='pass',test_record_status='pass')
    for k in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'):
     d['anchor_'+k]=float(r['current_'+k]);d['test_'+k]=float(r[k])
    batch.append(d)
   batch.sort(key=lambda r:r['qp'])
   z=led.sequence_result(batch)
   b,=[b for b in old if b['scope']=='CE32'and b['title']==t and b['reference']=='Current' and b['method']==m]
   assert z['status']=='complete' and all(abs(z[k]-float(b[k]))<1e-7 for k in led.BD)
   for qp in [22,27,32,37]:
    qv=led.qp_result(batch,qp)
    x,=[v for v in q if v['scope']=='CE32'and v['method']==m and v['reference']=='Current' and v['title']==t and int(v['replaced'])==qp]
    assert all(abs(qv[k]-float(x[k]))<1e-7 for k in led.BD);n+=1
   if t in ['BQMall','Johnny']:matched.append(z)
   curves.append(b)
  assert len(matched)==2
  for cat in ['C','E','CE','BQMall+Johnny']:
   cs=[x for x in curves if x['method']==m and(cat=='CE' or x['category']==cat or (cat=='BQMall+Johnny' and x['title']in ('BQMall','Johnny')))]
   vals={k:st.mean(float(x[k])for x in cs) for k in led.BD}
   if cat!='BQMall+Johnny':
    v,=[v for v in means if v['scope']=='CE32' and v['method']==m and v['reference']=='Current'and v['category']==cat]
    assert all(abs(vals[k]-float(v[k]))<1e-7 for k in led.BD)
   prior.append(dict(experiment='E10-A0',method=m,reference='Current',scope='CE32',config='LB_HIGH',cohort=cat,sequences=len(cs),frames=32,qp_count=4,imputed=0,**vals,source='A0_curves.csv',status='historical_replay_decoded'))
 print('historical reconstruction verified',len(refs),'anchors',n,'points',len(curves),'curves',len(prior),'aggregates')
 print('\n'.join(f"{x['method']} {float(x['bd_611_pct']):.4f}" for x in prior if x['cohort']=='BQMall+Johnny'))
 write(A/'A0_standalone_review.csv',prior)
if __name__=='__main__':plan();historic()

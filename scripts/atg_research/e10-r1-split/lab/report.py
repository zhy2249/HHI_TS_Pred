from combine import *
def pc(n,dig=4):return (f'{float(n):.{dig}f}%'.replace('-','−')if n not in (None,'')else'—')
def row(q):return '| '+' | '.join(map(str,q))+' |'
def grid(names,v):
 labels=names.split()
 assert all(len(s)==len(labels)for s in v)
 return '\n'.join([row(labels),row(['---']+['---:']*(len(labels)-1)),*[row(z)for z in v]])
def handoff():
 return """## 脚本需求交接单

本次只做以下短窗的本地复核。已有结果可直接用，不提交服务器任务。

1. 轮次为 FD2-R1，文档分支 `codex/atg-e10-mixed`，采用独立交付的 FD2-HHI.zip，源码指纹见 code.csv。原分支仅同步文档与数据。
2. 以 catalog.csv 和 FD2-modes.csv 为准，`TypeDef.h` 的 `JVET_BJUT_FD2_MODE` 决定编码版本。201 对应 X3 与 0xC8C9，202 对应 X5 与 0xC8CA，24 对应 C 六项与 0xD317。核验 mode、identity、每帧 MD5。无训练步骤。
3. 以重训练 Current 原始流为基线，输入和参考指纹分别见 main_cases.csv、hold_cases.csv。模式 0 用于基线恢复，禁用额外公共优化。所有选路共享两种配置。
4. 主窗为 BQMall、Johnny，LB_HIGH 从 64 起 32 帧，RA_HIGH 分别从 256、64 起 33 帧。补窗 LB_HIGH 为 BasketballDrill、FourPeople，RA_HIGH 为 RaceHorsesC、BlowingBubbles，起点 64、96、128、256。每窗每模式 16 点，QP 22、27、32、37。优先复用已验记录。
5. 编译用 `HHI_JOBS=4 make -j`。保留 EncoderApp、DecoderApp、DecoderAnalyserApp。解码计时同点同核交替，每核至多一个进程，正式计时不写重建。验收用的输出重建另行比较。临时码流和视频不回传。
6. 逐点报计费比特、码率、Y/U/V PSNR、身份与哈希、CPU 时间。每片对指定参考直接算四点 PCHIP，再按 6∶1∶1 与片间等权汇总。主窗和补窗分别报告。回传 reports/ 下的明细和错误清单。
7. 本轮已有短测，优先运行数据包 `python3 -B recheck.py`。后续如需复测，仅在获准范围内执行，保留最小复制清单、入口、输出位置、验证状态。不做全帧或重新训练。""".replace('`',chr(96))
def tables0():
 cat2={h['id']:h for h in get('catalog')};copy=idx(get('direct'),'trial','ref','cfg');aux=idx(get('hold_direct'),'trial','ref','cfg')
 ids=['A-六项','B-六项','C-六项','X1','X2','X3','X5','X6','S1','A-完整','B-完整','C-完整']
 flow=[];rel=[]
 for x in ids:
  y=cat2[x];flow.append([x,y['mode'],*[pc(y[c+'_'+f],2 if f=='cpu'else 4)for f in ['bd','hold','cpu']for c in cfgs],y['LB_hits'],y['LB_weights_B']])
 for u,v in [('X2','C-六项'),('X3','C-六项'),('X5','C-六项'),('X5','X3'),('X6','X3'),('S1','X3')]:
  rows0=[w[u,v,c]for w in [copy,aux]for c in cfgs]
  rel.append([u,v,*[pc(q['bd_611_pct'])+' · '+q['wins']+'/8'for q in rows0]])
 co=[];parts0=[];impact=[];costs=[];components=[]
 for q in get('tasks'):
  e=cat2[q['id']]
  co.append([q['task']+' '+q['syntax'],q['id'],e['number'],q['mode'],*[pc(e[c+'_'+k],2 if k=='cpu'else 4)for k in ['bd','hold','cpu']for c in cfgs],e['LB_hits'],e['RA_hits']])
 for q in get('subgroups'):
  if q['use_X3']=='1':
   parts0.append([q['id'],q['title'],q['mode'],*[pc(q[c+'_'+k],2 if k=='cpu'else 4)for k in ['bd','hold','marginal','cpu']for c in cfgs],q['LB_tables']])
 for z in get('x5_effect'):
  impact.append([z['task'],z['id'],z['without'],*[pc(z[c+'_'+m])for m in ['single','last','hold_last']for c in cfgs]])
 for a in get('time_clean'):
  if a['id']not in ['X3','X5','C-六项','X2']:continue
  q=cat2[a['id']];c=a['cfg']
  costs.append([a['id'],c,pc(a['ratio'],2),pc(a['before'],2),pc(a['low'],2)+'～'+pc(a['high'],2),pc(a['peak'],2),a['worst'].split('_')[1]+' QP'+a['worst'].split('q')[-1],f"{float(q[c+'_loads']):.3f}",q[c+'_peak']])
 for lab,w in [('主窗',copy),('补窗',aux)]:
  for h in ['C-六项','X3','X5']:
   for c in cfgs:
    q=w[h,'Current',c];components.append([lab,h,c,*[pc(q[n])for n in metrics]])
 return (grid('版本 模式 主LB 主RA 补LB 补RA 主LB时间 主RA时间 主LB表 权值B',flow),
 grid('候选 直接参考 主LB 主RA 补LB 补RA',rel),
 grid('任务 选项 编号 模式 LB独立 RA独立 补LB 补RA LB时间 RA时间 LB表 RA表',co),
 grid('短名 细项 模式 LB独立 RA独立 补LB 补RA LB末加 RA末加 LB时间 RA时间 LB表',parts0),
 grid('任务 单开 末加参考 LB独立 RA独立 LB末加 RA末加 补LB末加 补RA末加',impact),
 grid('候选 配置 同条件三轮 原始四轮 分轮范围 最慢点比值 最慢点 均查表 峰值',costs),
 grid('窗口 方法 配置 Y U V 6∶1∶1',components))

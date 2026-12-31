import sys,csv,math,json,re,os
from pathlib import Path as P
from hashlib import sha256
from statistics import mean
D=P('../../docs/experiments')
T=D/'results/atg_e10_additive_20261219'
T.mkdir(parents=True,exist_ok=True)
Z=P('../../../source.zip')
TITLES=['BasketballDrill','BQMall','PartyScene','RaceHorsesC','FourPeople','Johnny','KristenAndSara']
name={'cur':'Current','old3':'旧组 3','g0':'宏 0','g1':'VRM-L','g2':'W1','g3':'J3-Add'}
def H(p):return sha256(P(p).read_bytes()).hexdigest()
def write(f,s):P(f).write_text(s)
def read(f):return list(csv.DictReader(P(f).open()))
def put(f,rows):
 with P(f).open('w',newline='')as fp:
  writer=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
  writer.writeheader();writer.writerows(rows)
def tab(header,data):return '\n| '+' | '.join(header)+' |\n|'+'---|'*len(header)+'\n'+''.join('| '+' | '.join(map(str,r))+' |\n' for r in data)+'\n'
def src(n):return read(P('cert',n+'.csv'))
def pc(x):return f'{float(x):+.5f}%'.replace('-','−')
def rt(x):return f'{float(x):.4f}%'
labels={'points':'逐序列、QP、码率与分量质量','curves':'直接四点积分','qp':'单点替换诊断','screen':'模型筛选记录','activity':'纯加性主表调用','resource':'可执行文件静态符号统计','controls':'宏 0、1、2 程序身份差异','lb':'LB 原生 Class B 两帧','probe':'原生编码对整数重放','ra':'RA 原生 41 帧及重建','ce_g1_g2':'组 1、2 的 56 点复查','ce_g3_old3':'新旧组 3 的 56 点复查'}
for f in labels:put(T/(f+'.csv'),src(f))
rows=src('points')
assert len(rows)==140
verification={(x['case'],x['method']):x for k in ('ce_g1_g2','ce_g3_old3')for x in src(k)}
for v in rows:
 if v['name']=='cur':continue
 check=verification[v['case'],v['name']]
 assert check['stream']==v['sha256']and check['md5']==check['frames']=='32'
 assert check['samples']==verification[v['case'],'old3']['samples']
 assert v['psnr_y_db']==v['current_psnr_y_db']and v['psnr_u_db']==v['current_psnr_u_db'] and v['psnr_v_db']==v['current_psnr_v_db']
C=src('curves')
assert len(C)==42 and len(src('qp'))==168
keys=['bd_'+k+'_pct'for k in ['y','u','v','611']]
methods=[('cur',m)for m in ['g1','g2','old3','g3']]+[('old3','g3'),('g2','g3')]
M={}
for a,b in methods:
 for cat in ['C','E','CE']:
  data=[x for x in C if x['category'] in cat and x['reference']==a and x['method']==b]
  assert len(data)==dict(C=4,E=3,CE=7)[cat]
  M[a,b,cat]=dict(reference=a,method=b,category=cat,num=len(data),wins=sum(float(x['bd_611_pct'])<0 for x in data),**{k:mean(float(x[k])for x in data) for k in keys})
put(T/'means.csv',list(M.values()))
labels['means']='分类及七片均值'
Y=lambda a,b,cat='CE':M[a,b,cat]['bd_611_pct']
head=['方案','参考','C 加权','E 加权','Y','U','V','6∶1∶1','获益片数']
B=tab(head,[[name[b],name[a],pc(Y(a,b,'C')),pc(Y(a,b,'E'))]+[pc(M[a,b,'CE'][k])for k in keys]+[str(M[a,b,'CE']['wins'])+'/7'] for a,b in methods])
st=P('design.md').read_text().rstrip()+'\n\n## 6　LB_HIGH 七片四点结果\n\n分类按片名等权，后三个分量及 6∶1∶1 直接按七片等权。\n'+B
st+=tab(['序列','旧组 3 对 Current','J3-Add 对 Current','J3-Add 对旧组 3'],[[n]+[pc(next(x['bd_611_pct']for x in C if x['title']==n and (x['reference'],x['method'])==(a,b)))for a,b in [('cur','old3'),('cur','g3'),('old3','g3')]]for n in TITLES])
st+='新模型的七片平均节码幅度超过 2% 约 0.009 个百分点。逐片均优于 Current，逐片均弱于旧组 3。结果仅支持这些研发窗口上的取舍。\n'
if 'draft'in sys.argv:
 write('tmp_doc.md',st)
 print(B)
 sys.exit()
clock=src('clock');per=src('perpoint');summary=src('time')
assert len(clock)==176
for f,n in [('clock','每次解码 CPU 秒数'),('time','分组计时'),('perpoint','每工作点正反序复核')]:
 put(T/(f+'.csv'),src(f));labels[f]=n
tt={(t['group'],t['method']):t for t in summary}
cp={(r['case'],r['method'],int(r['round'])):r for r in clock}
assert len(cp)==176
assert {r['core'] for r in clock}=={'4'}
first={r['case']:r for r in rows if r['name']=='cur'}
hashes={(r['case'],r['name']):r['sha256']for r in rows}
for r in clock:
 assert hashes[r['case'],'cur' if r['method']=='g0' else r['method']]==r['stream']
 assert r['frames']==r['md5']=='32' and float(r['cpu'])>0
for k in first:
 ordered=lambda j:[x['method']for x in sorted(clock,key=lambda x:int(x['slot'])) if x['case']==k and int(x['round'])==j]
 assert ordered(0)==ordered(1)[::-1] and len(ordered(0)) in (3,4)
def cpu(keys,m,ii=(0,1)):return sum(float(cp[k,m,i]['cpu'])for k in keys for i in ii)
def ratio(keys,v,m='cur'):return cpu(keys,v)/cpu(keys,m)*100
for (panel,nm),r in tt.items():
 ks=[v['case'] for v in per if v['group']==panel and v['method']==nm]
 assert len(set(ks))==len(ks)==int(r['points'])==(28 if panel=='all'else 4)
 assert abs(ratio(ks,nm)-float(r['percent']))<1e-7
 assert abs(max(ratio([k],nm)for k in ks)-float(r['worst']))<1e-7
def stat(panel,m):
 v=tt[panel,m]
 return [name[m],f"{float(v['seconds']):.3f}",*[rt(v[f])for f in ('percent','round0','round1','worst')]]
h=['程序','合计 CPU 秒','相对 Current','首轮','反序','最大点']
main=tab(h,[stat('all',m)for m in ('cur','old3','g3')])
stress=tab(h,[stat('pressure',m)for m in ('cur','g0','old3','g3')])
parts=[]
for label in ['C','E','22','27','32','37']+TITLES:
 ks=[k for k,v in first.items()if label in (v['category'],v['title'],v['qp'])]
 parts.append([label,len(ks),rt(ratio(ks,'old3')),rt(ratio(ks,'g3')),rt(ratio(ks,'g3','old3'))])
speed=100-ratio(first,'g3','old3')
pct=ratio(first,'g3')
margin=105-pct
st+="""
## 7　同核计时及性能边界

i7-12700KF 的 WSL2，逻辑核 4。GCC 11.4，Release、O3，LTO 关闭，公共加速关闭。原始重训练 Current 与两版组 3 使用相同的输入序列、起点、QP、帧数及各自对应码流。单线程运行解码器，逐帧 MD5 校验，不写 YUV。每点按轮换次序测量两轮，第二轮反转顺序。计时为子进程用户与系统 CPU 秒数之和，时间比按总秒数相除。以七片 28 点为主。RaceHorsesC 与 FourPeople 各 QP22、37 组成四点压力子集，另加入宏 0 复核基线。四点数据包含在主组，不重复计权。

### 七片 28 点
"""+main+"""
### 四点压力子集
"""+stress+"""
### 分类、分 QP 与片名
"""+tab(['范围','工作点','旧组 3 / Current','新组 3 / Current','新组 3 / 旧组 3'],parts)+f"""
同一分母下，新组 3 用时为 Current 的 {pct:.4f}%，与旧组 3 直接比较节省 {speed:.3f}% CPU。七片平均与 105% 的差为 {abs(margin):.4f} 个百分点，实测{'低于' if margin>=0 else '高于'}目标。第二轮单独为 105.0029%，超过 105% 约 0.0029 个百分点。两轮均值的余量很小，不能判定稳定低于 105%。该差额对系统负载和编译布局敏感。最大点出现在 {tt['all','g3']['worst_point']}，不能把七片均值当作每个工作点的保证。按原用户定义的平均开销与节码比，每获得 1% 加权节码，新增解码时间约为 {(pct-100)/abs(Y('cur','g3')):.2f}%。没有用公共工程提速抵扣开销。编码器的原生检查并发执行，未按交替协议测量编码时间。

## 8　后续选择与脚本需求交接

可按本包提交独立的正式对比。旧版保留为较高压缩率参照。后续可进一步预计算空间接触统计、裁剪对高频系数贡献较低的地址，以及对更长 RA 窗口重新标定权值。只有重训后的独立验证能够说明新条件下的幅度。

[逐点记录、指纹和计时数据](../results/atg_e10_additive_20261219/README.md)

1. 轮次与源码　E10_J3_Add，文档分支 codex/atg-e10-additive，交付文件 source.zip，SHA-256 为 {H(Z)}。
2. 方法与顺序　JVET_BJUT_ATG_E10 取 0、1、2、3，按第一节核验。旧 U3p deep 使用原 Light 包的宏 3。
3. 对照与通道　重训练 Current 为主基准，旧组 3 为技术对照。本轮仅本地。
4. 测试矩阵　见第五节。LB_HIGH C/E 四点固定路径、RA_HIGH 裁剪与原生短窗分别登记。
5. 程序与产物　EncoderApp、DecoderApp、DecoderAnalyserApp。保留程序、码流指纹、质量、用时及重建检查。
6. 写表与回传　各分量和 6∶1∶1，直接四点重算。保持主组、异位、单点和正式全帧各自独立。
7. 本轮验收　交付可独立构建的 source。暂不启动服务器队列或正式全帧。
"""
write(D/'atg_e10/08_additive.md',st)
print(main,stress,speed,pct)
F=P('release')
assert H(Z)=='166101f736459d768cde2f65c6cdc12303e211db7e584bece967824d93904941'
manifest=dict(name='J3-Add',file='source.zip',sha256=H(Z),files=323,group=3,lb='0xB401',ra='0xB421',
 previous='04d90d39b5d6b6775bc0309fc4753a6e0148f0cbf8d38a47f90e96cbd93cd7eb',fixed_model=H('frozen.sha'),
 tables={p.name:dict(rows=len(read(p)),sha256=H(p))for p in sorted(T.glob('*.csv'))},
 common={p:H(F/p)for p in ['CMakeLists.txt','Makefile','source/Lib/CommonLib/TypeDef.h','source/Lib/CommonLib/Contexts.cpp','cfg/encoder_randomaccess_nx2High.cfg','cfg/encoder_lowdelay_nx2High.cfg','cfg/per-sequence/BasketballDrive.cfg','cfg/per-sequence/RaceHorsesC.cfg']},
 programs={})
for tag in ('cur','old3','g0','g1','g2','g3'):
 folder=P('/home/zhy/HHI/HHI_TS_pred/build/retrained-cabac-20261211-verified/reference-bin')if tag=='cur'else P('release'if tag=='g3'else tag,'bin/release')
 manifest['programs'][tag]={p:H(folder/p)for p in ('EncoderApp','DecoderApp','DecoderAnalyserApp') if (folder/p).is_file()}
for a in clock:
 assert a['decoder']==manifest['programs'][a['method']]['DecoderApp']
for v in verification.values():
 assert v['exe']==manifest['programs'][v['method']]['DecoderApp']
# Identify the actual control binaries used for coding the unchanged groups.
for nm in ('ra','lb'):
 records=src(nm)
 for z in records:
  if z['group']!='3':
   control=next(x for x in src('controls') if x['group']=='g'+z['group'] and x['application']=='EncoderApp')
   z['encoder']=control['control_sha256']
 put(T/(nm+'.csv'),records)
 manifest['tables'][nm+'.csv']['sha256']=H(T/(nm+'.csv'))
write(T/'catalog.json',json.dumps(manifest,indent=2)+'\n')
idx='atg_e10_additive_20261219'
s="""# J3-Add　数据核验

[完整报告、构建与限制](../../atg_e10/08_additive.md)

cur 为原始重训练 Current，old3 为 E10 Light U3p deep，g0 为回退，g1、g2 为未更换的 VRM-L、W1，g3 为交付版纯加性模型。主组 LB_HIGH 四点按各片独立 PCHIP 积分，原始计费位排除 MD5 校验 SEI。新组 3 为固定决策重放加独立原生解码验证，不能等同全量原生编码。cur 直接复用已验证的原始编码。组 1、2 和旧组 3 采用冻结历史码流并复核原生解码。编号为 qp 的表是单独替换一个点的曲线诊断，不能相加。

screen 包含开发、筛选和最终冻结方案，部分行共用模型。仅 frozen / dense 对应本次发布。开发用主组，不视为独立盲测。未经最终核验的行是整数重放证据。activity 给出冻结版的表数、位数与读取次数，条件数按地址需要的六位计，未扣除硬件或编译器可能复用的比较。resource 按本机构建的具名符号计，无法覆盖所有内联指令与控制。controls 说明控制编码参考程序和重建后程序的指纹差异。ra、lb 中的 encoder 是实际原生编码程序，decoder 是复查程序。分量质量与每点原始码率列在 points。

clock 按进程 CPU 秒计，正反序各一轮。pressure 的四点是 all 的子集，另有宏 0。不要重复计权。[文件、源码、配置和程序 SHA-256](catalog.json)。
"""
write(T/'README.md',s+tab(['文件','含义','记录数'],[(f'[{k}.csv]({k}.csv)',v,manifest['tables'][k+'.csv']['rows'])for k,v in labels.items()]))
def add(fn,mark,entry):
 p=D/fn;z=p.read_text()
 if '08_additive.md'in z or idx in z:return
 assert mark in z,fn
 write(p,z.replace(mark,entry+'\n\n'+mark,1))
item='[组 3 纯加性预测与验证](atg_e10/08_additive.md) · [逐点与计时](results/'+idx+'/README.md)'
add('README.md','- 2026-12-19 · [E10 Light','- 2026-12-19 · '+item)
add('atg_e10/README.md','- [E10 Light','- [J3-Add　组 3 纯加性预测与验证](08_additive.md) · [逐点数据](../results/'+idx+'/README.md)')
add('results/README.md','- [E10 Light','- [J3-Add　组 3 纯加性模型、逐点与计时]('+idx+'/README.md)')
header='## 2026-12-19 · J3-Add 纯加性组 3'
key='## 2026-12-19 · E10 Light 三组交付'
add('TS_Predictor_Experiment_Log.md',key,header+'\n\n'+item+'。仅更换组 3，保留旧版。重训后用独立得分表和单次末端裁剪，统一 RA 和 LB 配套身份核验。未启动正式测试。')
add('TS_Predictor_Results_Ledger.md',key,header+'\n\nLB_HIGH，NumSignPred 4，步长 1，C/E 七片 32 帧，各 QP 22、27、32、37，固定路径整数重放加原生解码，均为 28 点。未补点，未做正式全帧。RA 及 Class B 核验仅作一致性检查。\n'+B+'[明细与指纹](results/'+idx+'/README.md)')

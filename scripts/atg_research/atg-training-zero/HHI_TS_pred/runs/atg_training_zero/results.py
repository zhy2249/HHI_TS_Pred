from recert import *
from pathlib import Path
root=W/'docs/experiments';doc=root/'cabac_model_zero';data=root/'results/cabac_model_zero'
date='2026-12-20'
def table(head,body):
 return '\n'.join('| '+' | '.join(str(x)for x in line)+' |'for line in [head,['---']*len(head),*body])
def pct(n,p=4):
 return f'{float(n):+.{p}f}%'
def frac(n):
 return f'{float(n):.2f}%'
def copy(name):
 f=R/name;s=f.read_text()
 assert '/home/'not in s and 'file://'not in s and '\r'not in s
 synced(data/name,s)
def insert(file,needle,text):
 path=root/file
 s=path.read_text()
 if 'cabac_model_zero/' in s:return
 assert s.count(needle)==1,needle
 synced(path,s.replace(needle,text.strip()+'\n\n'+needle))
summ=csvread('summary.csv')
selected=[r for r in summ if r['cfg']=='both' and r['arm']!='Z']
def sample_table(rows):
 return table(['组','数据','配置','Y','U','V','6:1:1','对同组 M1 直接 6:1:1','恢复率'],[[r['group'],r['arm'].replace('seed','M1'),r['cfg'].replace('both','合计'),*[pct(r[k])for k in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct','vs_m1_pct')],frac(r['recovery'])]for r in rows])
def prepare():
 m=load('delivery.json');w=load('weights.json')
 assert all(sha(W.parent/k)==v for k,v in [('CabacModelTraining-Z1-HHI.zip',m['HHI']),('CabacModelTraining-Z1-patch.zip',m['patch']),(w['name'],w['sha256'])])
 traces=[]
 for i in range(1,4):
    for k,z in stored.items():
        f=task(i,k);obs=load(f.with_suffix('.json'));assert obs['input']==z['digest']
        traces.append(dict(part=z['part'],**obs))
 write(R/'traces.csv',traces)
 dd=load('decision.json')
 for k,f in [('scope','scope.txt'),('plan','plan.csv'),('development','development.csv')]:assert sha(f)==dd[k]
 assert len(summ)==45 and len(csvread('points.csv'))==len(csvread('paths.csv'))==240
 assert len(csvread('regression.csv'))==3 and len(csvread('native.csv'))==12
 assert len(csvread('reproduction.csv'))==6 and len(csvread('models.csv'))==9
 assert all(float(x['rate_delta'])<0 for x in csvread('points.csv')if x['arm'] in ('A','B','AB'))
 tags=call('inspect')
 catalog=[]
 for a in ('seed','Z','A','B','AB'):
    for g in (1,2,3):
        key=f'{a}-{g}'
        id,tag=re.search(fr'group={g} .*?identity=0x(\w+) weights=(\w+)',tags).groups()if a=='seed'else(frozen[key]['identity'],frozen[key]['tag'])
        catalog.append(dict(key=key,arm=a,group=g,kind={'seed':'frozen E10-M1','Z':'static zero','AB':'pooled from zero'}.get(a,'independent from zero'),tag16=id,tag64=tag,model_sha256=sha(seed)if a=='seed'else frozen[key]['sha256'],ref='retrained Current 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93',source='streams/'+key+'/{case}/pass.json',pairing='plan.csv test',points=16,coverage='LB32+RA33 fixed decisions, native decode',status='complete'))
 write(R/'catalog.csv',catalog)
 stages=[]
 for a in ('A','B','AB'):
    for g in (1,2,3):
        log=(R/f'chains/{a}/{g}.log').read_text()
        for s,on,pre,post,b,c in re.findall(r'stage=(\w+) accepted=(.) shifts=(\S+) -> (\S+) bytes=(\S+) -> (\S+)',log):
            stages.append(dict(arm=a,group=g,stage=s,accepted=on,shifts_before=pre,shifts_after=post,bytes_before=b,bytes_after=c))
 assert len(stages)==18 and all(q['accepted']=='1'for q in stages)
 write(R/'stages.csv',stages)
 for f in ('catalog','plan','traces','development','summary','curves','qp','points','paths','coverage','coverage_summary','chains','stages','native','regression','models','reproduction'):copy(f+'.csv')
 synced(doc/'usage.md',(T/'README.md').read_bytes())
 for k in ('decision.json','scope.txt'):copy(k)
 title='CabacModelTraining Z1　固定查找表从零训练'
 report=f"""# {title}数据

[研究报告](../../cabac_model_zero/README.md) · [训练器使用说明](../../cabac_model_zero/usage.md) · [原始 M1 数据](../atg_e10_mixed/README.md)

## 四点结果

采用同一个重训练 Current 基准。BQMall 与 Johnny 各 4 个 QP。LB_HIGH 使用 32 帧，RA_HIGH 使用 33 帧。按片名分别计算 Y/U/V 及 (6Y+U+V)/8，配置内片名等权，合计为两配置等权。M1 是本组冻结表，Z 是静态零分表，A、B 为两个训练集，AB 为其并集。恢复率为候选与原表各自相对 Current 的 BD-rate 之比。保留负值表示方向反转。主结果含实际 SPS 和防竞争开销，按工程定义排除前后缀 SEI。

{sample_table(summ)}

240 项均为固定决策整数重写和原生解码复核，无补点。没有正式全帧、服务器结果或解码耗时结论。另有 A、B 两版原生编解码短样，未用于上表。

## 文件与口径

- [身份和数据来源](catalog.csv) · [原始输入和区间](plan.csv) · [逐组采集校验值](traces.csv) · [此前同条件的参考配置和源图像指纹](../atg_e10_mixed/catalog.csv)。表中 case 是本地实验键。traces 表 hash 为轨迹哈希，input 为 Current 码流哈希，app 为采集器哈希。
- [原始分割与开发约定](scope.txt) · [开发选择记录](decision.json) · [开发集载荷](development.csv)。开发集每点按 100 × (1−模型载荷/Current 载荷) 求节省，平均后比本组冻结 M1。列 pct 是其百分比。不并入正式四点。
- [逐 QP 实际码率与 YUV PSNR](points.csv) · [四点曲线](curves.csv) · [分类均值](summary.csv) · [逐 QP 替换诊断](qp.csv)。逐 QP 诊断只替换这一点，其他三点使用锚点，不能累加。实际单点码率变化在 points 的 rate_delta 列。total_bytes 为磁盘总字节，test_bits 是按工程排除 SEI 的计费比特。vs_m1_pct 通过候选与 M1 的四点曲线直接计算。fixed_header、equal_id_pct、fixed_recovery 为假设候选省去额外 64 bit 指纹的敏感度分析。worst_title 为所含单片单配置恢复率最小值。
- [实际载荷交叉核对](paths.csv) · [原生短样](native.csv)。两列 raw_replay_B 与 raw_writer_B 分别为训练器重放与真实整数写入的 CABAC 载荷字节数。native 的 seek 为从第二个 SPS 开始的通过帧数。独立模型文件哈希与串接后合并文件的区别见 [模型和程序](models.csv)。
- [从零训练串接复算](chains.csv) · [投影与整数更新](stages.csv) · [调换清单与初值复跑](reproduction.csv) · [旧版微调和采集权值复核](regression.csv)。CPU 和经过时间单位为秒，RSS 为 KiB。chains 的 out 为该步累计导出文件哈希，最后一步包含三组新权值。stages 是加权训练统计。
- [地址覆盖明细](coverage.csv) · [分片汇总](coverage_summary.csv)。按表号和六位地址统计每次访问，训练出现次数未加权。汇总比例按访问总数相除。tv 是各 QP 的测试访问分布与整个训练集的总变差距离，mean_address_tv 对四个 QP 求均值。
"""
 synced(data/'README.md',report)
 insert('README.md','- 2026-12-20 · [CabacModelTraining 训练程序',f'- 2026-12-20 · [{title}](cabac_model_zero/README.md) · [独立训练与合并对照](results/cabac_model_zero/README.md)')
 insert('results/README.md','- [CabacModelTraining 三组',f'- [{title}](cabac_model_zero/README.md)')
 insert('TS_Predictor_Results_Ledger.md','## 2026-12-20 · CabacModelTraining 第一版',f"""## 2026-12-20 · {title}

[配置分列与全量数值](results/cabac_model_zero/README.md) · [逐点](results/cabac_model_zero/points.csv) · [来源](results/cabac_model_zero/catalog.csv)。BQMall 与 Johnny，LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37，等权。直接相对重训练 Current 计算。三组各五种权值，240 项固定路径重写后原生解码，60 条曲线全齐，无补点。下表列冻结 M1、独立训练 A、B 与合并训练 AB。静态零分对照另见明细。未测全帧。

{sample_table(selected)}""")
 insert('TS_Predictor_Experiment_Log.md','## 2026-12-20 · CabacModelTraining 第一版',f"""## 2026-12-20 · {title}

[训练、结论与交接](cabac_model_zero/README.md) · [逐点与校验](results/cabac_model_zero/README.md)。固定 791 张表，从各路径静态零分开始。两套分片名训练集的六项综合恢复率为 85.64%～90.79%，只有一项超过 90%。合并训练为 98.98%、96.52%、94.85%。原表继续作为默认版本。三组从零训练在改变旧权值和清单顺序后均能重现。没有启动全帧实验。""")
if __name__=='__main__':prepare()

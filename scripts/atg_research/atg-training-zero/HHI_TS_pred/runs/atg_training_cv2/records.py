from reviewcv import *
root=W/'docs/experiments'
dest=root/'results/cabac_model_cv2'
doc=root/'cabac_model_cv2'
def add(file,key,block):
 p=root/file;s=p.read_text()
 if 'cabac_model_cv2/' in s:return
 assert s.count(key)==1
 synced(p,s.replace(key,block.strip()+'\n\n'+key))
def get(sums,cfg,g,part='union'):
 return next(r for r in sums if r['config']==cfg and r['group']==str(g)and r['slice']==part)
def avgtext(rows):
 return table(['配置','测试集合','方法','片数','Y','U','V','6:1:1','M1 的 6:1:1','恢复率'],[[r['config'],{'I':'II 训 I 测','II':'I 训 II 测','union':'并集','C':'C 类','E':'E 类'}[r['slice']],r['algorithm'],r['n_titles'],*[display(r['held_'+v])for v in terms],display(r['M1_bd_611_pct']),pr(r['recovery_pct'])]for r in rows])
def overview(sums):
 return table(['配置','方法','I 训 II 测','II 训 I 测','留出并集','冻结 M1','恢复率','训练内'],[[c,tags[g],display(get(sums,c,g,'II')['held_bd_611_pct']),display(get(sums,c,g,'I')['held_bd_611_pct']),display(v['held_bd_611_pct']),display(v['M1_bd_611_pct']),pr(v['recovery_pct']),display(v['inside_bd_611_pct'])] for c in ['LB','RA']for g in tags for v in [get(sums,c,g)]])
def bytitle(rows):
 out=[]
 for c in ('LB','RA'):
    for f in ('II','I'):
        titles=[t for t in groups[f]if any(x['sequence']==t and x['config']==c for x in rows)]
        for title in titles:
            r=[x for x in rows if x['sequence']==title and x['config']==c]
            assert len(r)==3 and [x['group']for x in r]==['1','2','3']
            out.append([c,opposite[f]+' → '+f,title,*[display(x['bd_611_pct'])for x in r],*[display(x['gap_pp'],3).strip('%')for x in r]])
 return table(['配置','训练 → 测试','片名','组 1','组 2','组 3','差 1','差 2','差 3'],out)
def snapshot(sums,comp):
 header=['配置','统计范围','样本所属折','训练折','片名','片数','组1 留出 BD-rate (%)','组2 留出 BD-rate (%)','组3 留出 BD-rate (%)','组1 M1 (%)','组2 M1 (%)','组3 M1 (%)','组1 训练内 (%)','组2 训练内 (%)','组3 训练内 (%)','组1 恢复率 (%)','组2 恢复率 (%)','组3 恢复率 (%)']
 lines=[]
 for cfg in ['LB','RA']:
    for s in ('union','II','I','C','E'):
        q=[get(sums,cfg,g,s)for g in tags]
        who={'union':'并集','II':'第一组训练，第二组测试','I':'第二组训练，第一组测试','C':'C 类','E':'E 类'}[s]
        lines.append([cfg,who,s if s in groups else '各片按所属折',opposite.get(s,'交叉'),'合计',q[0]['n_titles'],*[round(float(x[field]),6)for field in ('held_bd_611_pct','M1_bd_611_pct','inside_bd_611_pct','recovery_pct')for x in q]])
    for f in ('II','I'):
        for title in groups[f]:
            q=[z for z in comp if z['sequence']==title and z['config']==cfg]
            if not q:continue
            lines.append([cfg,'交叉测试',f,opposite[f],title,1,*[round(float(x[field]),6)for field in ('bd_611_pct','M1','inside','recovery_pct')for x in q]])
 out=io.StringIO();csv.writer(out,lineterminator='\n').writerows([header]+lines)
 assert len(lines)==22 and all(len(x)==len(header)for x in lines)
 synced(F/'out_of_fold.csv',out.getvalue().encode('utf-8-sig'))
def make_records():
 comp=csvread(F/'comparison.csv');sums=csvread(F/'summary.csv')
 assert len(comp)==36 and len(sums)==30
 native=csvread(F/'native.csv')
 cand=[r for r in native if r['fit']!='ref']
 assert len(native)==12 and len(cand)==8 and sum(int(r['md5'])for r in cand)==136 and sum(int(r['cra'])for r in cand)==18
 assert all(r['replay']=='pass'and r['other_model']=='rejected'and r['fit']==opposite[membership[r['sequence']]]for r in cand)
 assert len(csvread(F/'checks.csv'))==432
 snapshot(sums,comp)
 for fname in ['plan','fits','traces','versions','builds','anchors','checks','summary','points','curves','qp','qp_summary','catalog','held_points','union','comparison','native','out_of_fold']:
    fn=fname+'.csv';src=F/fn
    assert '/home/'not in src.read_text()
    synced(dest/fn,src.read_bytes())
 for file in ('lock.json','frozen.json','kit.json'):
    src=F/file
    assert '/home/'not in src.read_text()
    synced(dest/file,src.read_bytes())
 main=[r for r in sums if r['slice']=='union']
 synced(dest/'README.md',f"""# CabacModelTraining Z1 两折交叉测试数据

[报告与复现](../../cabac_model_cv2/README.md) · [中文汇总 CSV](out_of_fold.csv) · [并集逐片及分量](union.csv) · [并集逐点](held_points.csv) · [逐片三项对照](comparison.csv)

每个片名的全部 QP、配置及帧区间属于同一折。I 为 BasketballDrill、PartyScene、FourPeople、KristenAndSara，II 为 BQMall、RaceHorsesC、Johnny。下表按测试折标记，除 M1 列外，BD-rate 均为留出结果相对重训练 Current 的四点直接比较。LB 7 片，RA 5 片，按片名等权。RA 的 E 类只有 Johnny。没有跨配置合并。恢复率为同一范围内留出 BD-rate 均值对 M1 均值的比值。含实际指纹、起始码和防竞争开销，按项目计价排除前后缀 SEI。

{avgtext(sums)}

## 逐片

组 1、2、3 为 VRM-L、W1、J3-Add 的留出 6:1:1 BD-rate。右三列为相对 Current 的留出值减训练内值，单位为百分点。

{bytitle(comp)}

## 文件与复核

- [分组、窗口和 Current](plan.csv) · [两折定义和训练参数](lock.json) · [冻结记录](frozen.json) · [方法与来源](catalog.csv) · [训练轨迹摘要](traces.csv) · [六项训练记录](fits.csv) · [回编版本](builds.csv) · [参数校验](versions.csv) · [权值包](kit.json)。不上传媒体或原始轨迹。
- [48 条独立参考解码](anchors.csv) · [432 项版本、码流与重建核验](checks.csv) · [逐点率失真元组](points.csv) · [108 条分量曲线](curves.csv) · [汇总](summary.csv)。held 为用另一折训练的权值测试，inside 为在拟合窗口上重测，M1 为原表。合并只取 held 的 144 个测点。原始计费单位为 bit，磁盘总量为字节。对照字段 direct_vs_M1_pct、direct_vs_inside_pct 为直接四点比较。inside_gap_pp 为同一参考下的差，单位为百分点。equal_id 是去掉重训模型额外指纹的假设口径。
- [逐 QP 替换](qp.csv) · [逐 QP 汇总](qp_summary.csv)。QP22、27、32、37 各自仅替换目标点，另三点用 Current。不可相加。mean_rate_delta_pct 为该 QP 的单点码率变化均值。脚本 scripts/ts_results_ledger.py 的积分和工作簿公式互校通过，未补点。
- [原生编解码检查](native.csv)。128×128 裁剪仅核对编码路径和重建，未计入上表。完整分辨率主测为固定决策实际整数写出加原生解码。没有正式全帧数据。
""")
 add('README.md','- 2026-12-20 · [CabacModelTraining Z1　固定查找表从零训练]', '- 2026-12-20 · [CabacModelTraining Z1 两折交叉验证](cabac_model_cv2/README.md) · [留出并集](results/cabac_model_cv2/README.md)')
 add('results/README.md','- [CabacModelTraining Z1　固定查找表从零训练]', '- [CabacModelTraining Z1 两折交叉验证数据](cabac_model_cv2/README.md)')
 add('TS_Predictor_Results_Ledger.md','## 2026-12-20 · CabacModelTraining Z1　固定查找表从零训练',f"""## 2026-12-20 · CabacModelTraining Z1 两折交叉验证

[数据索引](results/cabac_model_cv2/README.md) · [留出逐片](results/cabac_model_cv2/union.csv) · [逐点及来源](results/cabac_model_cv2/held_points.csv)。重训练 Current。LB_HIGH 七片 32 帧，RA_HIGH 四条 C 加 Johnny 共五片 33 帧。四 QP，固定决策整数重写、原生解码，留出 144 点，完整无补点。各配置片名等权，未测全帧。

{avgtext(main)}""")
 print('validated',len(comp),'curves in union')
if __name__=='__main__':make_records()

from hub import *
from collections import defaultdict
from native import checkapp
import math, re,functools
d=D/'atg_e10'
d.mkdir(parents=True,exist_ok=True);M.mkdir(parents=True,exist_ok=True)
def pct(x,n=4):return f'{float(x):+.{n}f}%'.replace('-','−')
def val(x):return '|'.join(pct(x[k],5) for k in BD)
def check(row,expected):
    for f in BD:assert abs(float(row[f])-float(expected[f]))<1.e-8,(f,row,expected)
def combine(tag,part,native=True):
    sub=M/part;root=R/tag
    parts=['']if tag in ('history','controls')else ['ce','dev','extra']
    book={}
    for col in ['points','means','curves','qp','segments']:
        book[col]=[x for p in parts for x in rows(root/p/(col+'.csv'))]
    if native:
        done=rows(root/'decoded.csv')
        assert len({(r['case'],r.get('method','E4.1'))for r in done})==len(done)
        y={(r['case'],r.get('method','E4.1')):r for r in done}
        for p in book['points']:
            if p['name']=='Current':continue
            key=p['case'],p['name'];r=y.get(key)
            if p['scope']=='CE32':assert r,key
            if r:
                assert r.get('input',r.get('stream'))==p['sha256']and r['md5']==p['frames']
                if tag!='history':assert r['current']==r['samples'] and appsha(tag)==r['decoder']
                p['status']='replay_decoded'
        dump(sub/(tag+'_decoded.csv'),done)
    for key,rr in book.items():dump(sub/(tag+'_'+key+'.csv'),rr)
    for scope in {x['scope']for x in book['points']}:
        a=[x for x in book['points']if x['scope']==scope]
        t={(x['title'],x['name'],int(x['qp'])):x for x in a};assert len(t)==len(a)
        for row in a:
            ref=t[row['title'],'Current',int(row['qp'])]
            assert row['current_bits']==ref['bits'] and all(row['psnr_'+c+'_db']==ref['psnr_'+c+'_db'] for c in 'yuv')
            assert abs(float(row['rate_kbps'])/float(ref['rate_kbps'])-int(row['bits'])/int(ref['bits']))<1.e-10
        seg=[x for x in book['segments']if x['scope']==scope]
        for x in seg:
            assert int(x['first_delta'])+int(x['later_delta'])==int(x['overall_delta'])
        for v in book['curves']+book['qp']:
            if v['scope']==scope:
                r=curve(t,v['title'],v['reference'],v['method'],int(v['replaced'])if 'replaced'in v else None)
                check(v,r);assert r['gap']<1.e-8
        for v in book['means']:
            if v['scope']==scope:
                z=[x for x in book['curves']if x['scope']==scope and x['method']==v['method']and v['category']in (x['category'],'CE')]
                assert len(z)==int(v['sequences'])and sum(float(y['bd_611_pct'])<0 for y in z)==int(v['wins'])
                check(v,{f:stat.mean(float(x[f])for x in z) for f in BD})
    print(tag,len(book['points']),len(book['curves']),len(book['qp']),'curves recomputed')
    return book
@functools.lru_cache(None)
def appsha(tag):
    return sha(R/'versions'/tag/'DecoderApp')
def pricing(tag,part):
    agg=defaultdict(lambda:[0,0,0,0.])
    for sc,k,n,p in sources(PRIMARY):
        for row in rows(R/tag/'priced'/k/'families.csv'):
            i=row['method'],int(row['syntax']),int(row['frame'])==0
            a=agg[i];a[0]+=int(row['events']);a[1]+=int(row['changes']);a[2]+=int(row['conditions']);a[3]+=float(row['price'])
    out=[dict(method=k[0],family=k[1],first=int(k[2]),events=v[0],changes=v[1],tests=v[2],price_bits=v[3])for k,v in sorted(agg.items())]
    dump(M/part/(tag+'_families.csv'),out)
def files(part,src,prefix,names):
    for name in names:
        f=src/name
        target=M/part/(prefix+name.replace('/','_'))
        if f.is_file():shutil.copyfile(f,target)
        else:raise ValueError(str(f))
def insert(path,head,text):
    s=path.read_text();line='<!-- E10 '+head+' -->'
    if line in s:
        s=s[:s.index(line)]+textblock(head,text)+s[s.index(line,s.index(line)+len(line))+len(line):]
    else:
        i=s.index('\n## ')+1
        s=s[:i]+textblock(head,text)+'\n\n'+s[i:]
    write(path,s)
def textblock(head,text):
    line='<!-- E10 '+head+' -->';return line+'\n'+text.strip()+'\n'+line
def record(part,heading,filename,book,detail):
    result=filename.split('_')[0]
    line='## 2026-12-17 · '+heading
    for path in [D/'README.md',D/'results/README.md']:
        insert(path,'index','## ATG E10 · 统一视频熵编码\n\n'+('[研究索引](atg_e10/README.md) · [逐点和曲线](results/atg_e10_20261217/README.md)' if path.parent==D else '[E10 逐点、分量、曲线与计时](atg_e10_20261217/README.md)'))
    body=line+'\n\nLB_HIGH，重训练 Current，步长 1，QP22/27/32/37。CE32 为 4 条 C、3 条 E，每点 32 帧。分量分别积分后按 6∶1∶1 加权，片名等权。'+detail[0]+'\n\n|方法|Y|U|V|6∶1∶1|完整片名|\n|---|---:|---:|---:|---:|---:|\n'
    for a in book:
        if a['scope']=='CE32'and a['category']=='CE':body+='|'+a['method']+'|'+val(a)+'|'+a['sequences']+'|\n'
    body+=f'\n[逐片逐 QP、分组结果及来源](results/atg_e10_20261217/{part}/README.md)。'
    insert(D/'TS_Predictor_Results_Ledger.md',part,body)
    insert(D/'TS_Predictor_Experiment_Log.md',part,line+'\n\n'+detail[1]+f'\n\n[研究记录](atg_e10/{filename}) · [完整数据](results/atg_e10_20261217/{part}/README.md)')
    if not (d/'README.md').exists():write(d/'README.md','# E10　视频熵编码统一数学结构与架构\n\n以原始重训练 Current 为共同参考。结果限所列短窗，正式全帧未启动。\n\n## 约定\n\n记录保留独立技术、同条件对照和不利结果，C/E 七片等权。\n')
    if not (M/'README.md').exists():write(M/'README.md','# E10　实验数据查询\n\n[研究文档](../../atg_e10/README.md)\n\n## 计算\n\n直接比较同一位置的四个 QP。详见各批目录及其 catalog.json。\n')
    insert(d/'README.md',part,f'- [{heading}]({filename}) · [数据](../results/atg_e10_20261217/{part}/README.md)')
    insert(M/'README.md',part,f'- [{heading}]({part}/README.md)')
    for path in [D/'TS_Predictor_Results_Ledger.md',D/'TS_Predictor_Experiment_Log.md']:
        write(path,path.read_text().replace('最后更新于 2026-12-14。','最后更新于 2026-12-17。',1))
    catalog={q.name:sha(q)for q in sorted((M/part).glob('*'))if q.name!='catalog.json'}
    write(M/part/'catalog.json',json.dumps(dict(experiment=heading,reference='retrained e25ebd6',cfg='LB_HIGH',QPs=[22,27,32,37],weights=[6,1,1],interpolation='scripts/ts_results_ledger.py sequence_result',sources=catalog),ensure_ascii=False,indent=1)+'\n');sync()
def querydocs(part,tags,extra):
    sub=M/part;entries=[f'|[{p.name}]({p.name})|{sum(1 for _ in p.open())-1}|'for p in sorted(sub.glob('*.csv'))]
    write(sub/'README.md',f'''# {part} · 数据与验算

固定原始重训练 Current。{tags}。未补点。`points` 给计费位数、文件位数、总码率、Y/U/V PSNR、同点 Current、起始帧、QP 和码流 SHA-256。`curves` 为逐片四点结果，`means` 为分类和等片名汇总。`qp` 表示将四点中仅指定 QP 换为候选后的诊断，不能相加或作单点 BD-rate。`segments` 是相对 Current 的实际位差，首帧已经包含头部差。`families` 是区间对数价格差，正值表示节省，不能当作精确文件位数。索引 `catalog.json` 记录派生表、标识和指纹。

CE32 每片 32 帧。CE3 是 RaceHorsesC 224 和 FourPeople 512 各 3 帧。alt3 是同片 160 和 448 各 3 帧。alt32 只有 RaceHorsesC 128 的 32 帧。后两组仅看换位置表现。E9 曾观察这些位置。`integer_replay` 仅整数逆过程，`replay_decoded` 又经原生解码。`native_current` 是原始测量。全部结果都不是全帧。{extra}

|查询表|数据行|
|---|---:|
'''+ '\n'.join(entries)+'\n')


"""Freeze local copies of existing bitstreams. Never write into a prior worktree."""
from pathlib import Path
import csv,sys,json,hashlib,shutil,re
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(f):
    with f.open(newline='') as fp:return list(csv.DictReader(fp))
def make(pkg,r3,r1,dest,prior):
    names={0:'Current',1:'E4.1',3:'E8.2',5:'E8.3-F',6:'E8.3-L'}
    dest.mkdir(parents=True,exist_ok=True)
    rows=[]
    def add(key,group,title,start,f,qp,md5,members,rec=''):
        assert len(md5)==f
        row=dict(case=key,scope=group,title=title,start=start,frames=f,qp=qp,ref=md5,rec=rec)
        for m,where,stamp in members:
            assert sha(where)==stamp
            z=dest/key/f'v{m}.bin'
            z.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(where,z)
            row[str(m)]=sha(z)
            assert row[str(m)]==stamp
        rows.append(row)
    hist=read(prior/'history_points.csv')
    short=read(prior/'native_points.csv')
    checks={v['case']:v['yuv_sha'] for v in read(prior/'analyser.csv')}
    for case in json.loads((pkg/'cases.json').read_text()):
        key=case['case']
        title=key.split('_')[1]; n=int(case['frames'])
        start=int(key.split('_s')[1].split('_')[0]);q=int(key.split('_q')[1])
        ref=short if n==3 else hist
        for m in names:
            item=next(v for v in ref if (v['title'],int(v['qp']),int(v['profile']))==(title,q,m))
            assert item['sha256']==case[str(m)]
        add(key,case['scope'],title,start,n,q,case['ref'],[(m,pkg/key/f'v{m}.bin',case[str(m)]) for m in names],checks[key])
    for title,start,qs in [('RaceHorsesC',32,[32,37]),('FourPeople',96,[22,32])]:
        for q in qs:
            key=f'LB_{title}_s{start}_f32_q{q}'
            md=json.loads((r3/'data'/key/'ready.json').read_text())['md5']
            add(key,'extra',title,start,32,q,md,[(int(v['profile']),r3/v['source'],v['sha256']) for v in hist if v['title']==title and int(v['qp'])==q])
    for st,key in [('ra','randomaccess_BQMall_s400_f3_q37'),('smoke','lowdelay_BasketballPass_s96_f2_q37')]:
        inp=read(prior/(st+'.csv'))
        members=[]
        for v in inp:
            if st=='ra':
                m=list(names.keys())[list(names.values()).index(v['method'])]
                old,folder=v['source'].split('/',1)
                root=(r1 if old=='E81' else r3)/folder
                stamp=v['sha256']
            else:
                root=r3/v['source'];m=int(v['mode']);stamp=v['stream']
            members.append((m,root/'stream.bin',stamp))
        md=json.loads((r3/'data'/key/'ready.json').read_text())['md5']
        add(key,st,v['sequence'],int(v['start']),len(md),37,md,members,v['rec'])
    assert len(rows)==18 and len({i['case'] for i in rows})==18
    (dest/'cases.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(len(rows),'cases',sum(a['frames'] for a in rows),'frames per method',sha(dest/'cases.json'))
if __name__=='__main__':make(*map(Path,sys.argv[1:]))

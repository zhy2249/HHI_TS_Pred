from verifyset import *
from zipfile import ZipFile
from observer import compile_src
from tables import info
from collections import Counter
def sized(name):
 repo=R/name;d=R/'layout'/name;d.mkdir(exist_ok=True,parents=True)
 src=d/'layout.cpp';obj=src.with_suffix('.o')
 put(src,'''#include "CommonLib/Contexts.h"
extern "C" {
char measuredState[sizeof(e10::State)];
#if JVET_BJUT_ATG_E10 != 2
char measuredPair[sizeof(e10::TemporalPair)];
#endif
}
''')
 compile_src(repo,src,'CommonLib',obj)
 decoded=app(name)/'DecoderApp'
 text=subprocess.check_output(['nm','-S','--size-sort','-C',decoded,obj],text=True)
 def amount(word):
    hits=[int(a.split(' ')[1],16)for a in text.splitlines() if re.search(word,a)]
    if not hits:return 0
    assert len(hits)==1,(name,word,hits)
    return hits[0]
 v=dict(program=name,state_B=amount(r' measuredState$'),pair_B=amount(r' measuredPair$'),family_B=amount(r'e10::families$'),
    int8_B=amount(r'::weights$')+amount(r'::fullScore$'),packed_B=amount(r'::joint$')+amount(r'e10::coeff$'),
    odds_B=amount(r'::oddsRatio$'),temporal_code=amount(r'e10::State::temporal\('),joint_code=amount(r'e10::State::additive\('))
 v['elf_bytes']=decoded.stat().st_size;v['decoder_sha']=sha(decoded)
 return v
def layouts():
 table=[]
 for m in [1,2,3]:
    a,b=[sized(p+str(m))for p in ['old','prod']]
    for k in ['state_B','pair_B','family_B','int8_B','packed_B','odds_B']:assert a[k]==b[k],(a,b)
    print(a,b,flush=True);table.extend([a,b])
 save(R/'results/layout.csv',table)
def archive():
 m=load('freeze.json');assert sha(R/'fixed.zip')==m['new'] and sha(R/'original.zip')==m['parent']==sha(B/'e10-models/source.zip')
 a=ZipFile(R/'original.zip');b=ZipFile(R/'fixed.zip');assert a.namelist()==b.namelist() and len(b.namelist())==344 and not b.testzip()
 names=set(x['file']for x in rows(R/'files.csv'))
 assert len(names)==8 and names==set(i for i in a.namelist()if a.read(i)!=b.read(i))
 h='source/Lib/CommonLib/TypeDef.h';f='source/Lib/CommonLib/E10Models.inl'
 check=lambda z:z.read(f).split(b'#elif JVET_BJUT_ATG_E10 == 2')[1].split(b'#elif JVET_BJUT_ATG_E10 == 3')[0]
 assert check(a)==check(b)
 reports=[]
 for j in range(4):
    for tag,arc in [('old',a),('prod',b)]:
        d=R/(tag+str(j))
        for i in arc.infolist():
            if i.is_dir():continue
            text=arc.read(i.filename)
            if i.filename==h:
                text=text.replace(b'#define JVET_BJUT_ATG_E10 3',b'#define JVET_BJUT_ATG_E10 '+str(j).encode())
            assert text==(d/i.filename).read_bytes(),(i.filename,tag,j)
        actual=sorted(str(x.relative_to(d))for x in (d/'source').rglob('*')if x.is_file())
        assert actual==sorted(i.filename for i in arc.infolist()if not i.is_dir()),(d,set(actual)-set(arc.namelist()))
        reports.append(dict(name=d.name,files=len(actual),package=sha(P(arc.filename)),macro=j,encoder=sha(app(d.name)/'EncoderApp'),decoder=sha(app(d.name)/'DecoderApp')))
 for name in ('old3','prod3'):
    flags=(R/name/('build/vscode-r'if name=='prod3'else'build')/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').read_text()
    common=next(l for l in flags.splitlines()if l.startswith('CXX_FLAGS ='))
    if name=='old3':prev=common
    else:assert prev==common
 for i in names:
    data=b.read(i)
    assert not any(u in data for u in [b'e10RaSampling',b'pair.reordered',b'refs.reordered',b'0xA211',b'0xB421',b'MX_DUMP',b'mixlab'])
 print('source PASS',m)
 save(R/'results/builds.csv',reports)
def acceptance():
 sol=[];refusals=[]
 for label in ['RA','LB']:
    data={d.name:load(d/'ok.json') for d in (R/'pilot'/label).iterdir() if (d/'ok.json').exists()}
    assert len(data)==8 and len({i['sample']for i in data.values()})==1
    for i in [0,2]:assert data['prod'+str(i)]['stream']==data['old'+str(i)]['stream']
    if label=='RA':
        for i in range(4):
            old=L/'tests'/f'g{i}_ra' if i in (0,1)else A/'tests'/('g2_ra'if i==2 else 'release_ra')
            assert (old/'sha256.txt').read_text().split()[0]==data['old'+str(i)]['stream']
    for name,d in sorted(data.items()):
        x=dict(**d);x['seek']=d.get('seek',0);sol.append(x)
        if name=='prod3':
            p=R/'pilot'/label/name
            checkdec(name,p/'v.bin',d['sample'],d['n'],p/'analysis.log',p/'ana.yuv',d['identity'],True)
    for name,target in [('prod1','old1'),('prod3','old3'),('old1','prod1'),('old3','prod3'),('prod2','prod1'),('prod1','prod3'),('prod3','prod2'),('prod0','prod1')]:
        p=R/'pilot'/label/target
        r=subprocess.run([app(name)/'DecoderApp','-b',p/'v.bin'],env=env(),cwd=p,capture_output=True)
        x=(r.stdout+r.stderr).decode(errors='replace')
        assert r.returncode and ('E10 model mismatch'in x or 'experimental SPS flag 7 requires'in x),x[-320:]
        refusals.append(dict(cfg=label,decoder=name,stream=target,exit=r.returncode,rejected=1))
 save('results/native.csv',sol);save('results/rejection.csv',refusals)
 print('native short PASS',len(sol),len(refusals))
def fullcheck():
 result=[]
 for tag,method in [('fullLB','prod3'),('fullRA','prod1')]:
    k,z=next((k,z)for k,z in cases.items()if z['role']=='test'and z['title']=='BQMall'and z['q']==37 and z['cfg']==tag[4:])
    p=R/'pilot'/tag/method;a=load(p/'ok.json')
    v=load(R/'verify'/method/k/'complete.json')
    assert a['stream']==v['stream']==sha(p/'v.bin')and a['sample']==v['rec']==sha(p/'rec.yuv')==sha(p/'enc.yuv'),(tag,k,a,v)
    f=parse_frames((p/'encode.log').read_text())
    ref=parse_frames(z['log'].read_text())
    assert len(f)==len(ref)==z['n'] and [x['md5']for x in f]==[x['md5']for x in ref]
    assert all([x[c]for x in f]==[x[c]for x in ref]for c in 'yuv')
    a.update(case=k,replay_equal=True);result.append(a)
 save('results/full_native.csv',result)
 print('full short PASS')
if __name__=='__main__':
 for arg in sys.argv[1:]:globals()[arg]()

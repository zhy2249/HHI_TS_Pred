"""Run after unzipping. Python 3.10+, standard library. No access to codec or media needed."""
from pathlib import Path
from statistics import median
import csv, hashlib, math
base=Path(__file__).resolve().parent
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def rows(file):return list(csv.DictReader((base/file).read_text(encoding='utf8').splitlines()))
def result(name):return rows('results/'+name+'.csv')
def close(x,y):assert math.isclose(float(x),float(y),abs_tol=1.e-6,rel_tol=1.e-10),(x,y)
def total(z,f):return sum(float(a[f])for a in z)
def first(z,**kw):
  a,=[r for r in z if all(str(v)==r[k]for k,v in kw.items())]
  return a
for line in (base/'SHA256SUMS').read_text().splitlines():
    h,src=line.split('  ',1)
    assert sha(base/src)==h,src
assert sha(base/'TQ3.md')=='ff0c23385e85b5d32459a781881f32a10f3bb934429edbb407dd18316ed34feb'
assert all(r['status']=='incomplete' and not r['bd_611_pct']for r in result('sequence_status'))
assert len(result('inter_native'))==4
assert all(v['same']=='False'for v in result('rejected'))
ts=0;u=0;count=0;gain=[];net=[];nms=0
for item in result('inter_native'):
 k=item['case'];s='detail/'+k+'/';ref=int(item['reference'])
 assert item['enc_rec']==item['dec_rec']and item['frames_match']=='3'
 records=[r for r in result('frames')if r['case']==k]
 for side,col,prefix in [('Current','reference','ref_'),('R2','actual','')]:
    q=[z for z in records if z['method']==side];assert len(q)==3
    close(total(q,'bits'),item[col])
    for c in 'yuv':close(total(q,c)/len(q),item[prefix+c])
 close(100*(int(item['actual'])/ref-1),item['rate_pct'])
 lead=first(result('balance'),case=k,poc='total')
 sections=[]
 for m in ['current','candidate']:
    a=rows(s+m+'.csv')
    key=lambda r:(r['poc'],r['ctu'],r['side'])
    for r in a:close(float(r['frac'])/32768+float(r['dist'])/float(r['plain']),float(r['stored'])/32768)
    x={key(r):r for r in a};assert len(x)==len(a);sections.append(x)
 old,new=sections
 assert old.keys()==new.keys()and all(old[v]['plain']==new[v]['plain']for v in old)
 dr=sum((int(new[v]['frac'])-int(old[v]['frac']))/32768 for v in old)
 dd=sum((int(new[v]['dist'])-int(old[v]['dist']))/float(old[v]['plain'])for v in old)
 close(dr,lead['dEst']);close(dd,lead['dDeq']);close(dr+dd,lead['dBest'])
 close(int(item['actual'])-ref,lead['dActual'])
 z=rows(s+'shadow.csv')
 D={};dups=0
 for ix in range(0,len(z),5):
    grp=z[ix:ix+5];assert [int(v['mode'])for v in grp]==list(range(5))
    g=grp[0]
    if g['intra']!='0':continue
    key=g['id']
    assert all(v['id']==key and v['lambda']==g['lambda']for v in grp)
    D.setdefault(key,set()).add((g['bif'],)+tuple(int(v[m])for m in ['D','raw']for v in grp))
    dups+=1
 prices={v['id']:float(v['lambda'])for v in z}
 y=[[(q[0+5]-q[1])/prices[j]for q in S]for j,S in D.items()]
 val=-sum(sum(e)/len(e)for e in y);gain.append(val)
 a=first(result('impact'),case=k,rule='half',part='inter')
 close(val,-float(a['deltaReq']));close(-sum(max(e)for e in y)*100/ref,a['low'])
 close(len(D),a['blocks']);close(dups,a['visits']);count+=len(D)
 part={}
 for v in rows(s+'pool.csv'):
    j=v['id'];part.setdefault(j,[]).append([float(v['bits'])+int(v[b])/float(v['lambda'])for b in ['d0','dR2']])
 extra=0
 for group in part.values():
    B=min(group,key=lambda v:v[0])[1];C=min(v[1] for v in group)
    extra+=B-C;nms+=int(B-C>1.e-9)
 close(extra,first(result('rerank'),case=k)['rank'])
 for side,name in [('Current','cur'),('R2','new')]:
    visits=[float(v['cpu'])for v in result('runtime')if v['case']==k and v['method']==side and int(v['repeat'])>=0]
    assert len(visits)==4
    close(median(visits),first(result('timepoints'),case=k)[name])
    if side=='Current':u+=median(visits)
    else:ts+=median(visits)
 print(k,'equivalent bits',round(val,4),'dR',int(item['actual'])-ref,'dY',round(float(item['diff_y']),6))
for z in result('cross'):
 with (base/'detail'/z['case']/'dual.csv').open()as f:
    v=list(csv.reader(f))
 assert len(v)==int(z['blocks'])
 close(sum(int(r[7])-int(r[6])for r in v),z['delta'])
assert count==967 and nms==21 and len(gain)==4 and min(gain)>0
assert len(result('selection'))==25
winner=max(result('selection'),key=lambda r:float(r['min']))
assert (winner['intra'],winner['inter'])==('off','half')
print('PASS | 967 blocks, 21 reranks | CPU %.4f%% | no BD-rate calculated'%(100*ts/u))

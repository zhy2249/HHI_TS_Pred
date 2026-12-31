"""Exploratory E4.2 profile. Hold all reference syntax and reconstruction fixed.
Screen and score it separately from E4.1. The 16 candidate lanes are all encoder-local.
"""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
import argparse
import json
import os
import subprocess
from native_path import build
from evaluate import RUN,ROOT,DEFAULT,capture,check,save,sha,rewrite,observations
from report import curves,ts
from jcost import rows

def reemit(root,dest,src,reference,four,n,force=False):
    out=dest/'expected'
    out.mkdir(exist_ok=True,parents=True)
    subprocess.run([root/'tail',reference,four,str(n),out]+(['all'] if force else []),check=True)
    stream,sps,extra,bits=rewrite(src.read_bytes(),reference,out,n,5)
    path=dest/'test.bin'
    path.write_bytes(stream)
    obs=rows(out/'lane.csv')
    check(len(obs)==n and len(extra)==n,'slice count')
    for i,z in enumerate(obs):
        mask=int(z['mask'])
        costs=[int(z['mask'+str(i)]) for i in range(16)]
        check(mask==(i%16 if force else costs.index(min(costs))),'selector decision')
        check(int(z['wire5'])==costs[mask] and
              extra[i]==8*(int(z['wire5'])-int(z['wire0'])),'actual EPB delta')
        check(int(z['min_payload'])<=min(int(z['rbsp0']),int(z['rbsp4'])),'payload envelope')
        check(int(z['rbsp5'])*8==8*((int(z['k5'])+9)//8),'size')
    return path,obs,sps,extra,bits

def decoder(root,src,dest,n):
    recorded=dest/'capture'
    capture(root/'DecoderTrace',src,recorded,n)
    body=(recorded/'decode.log').read_text()
    check('ATG E4.2 SPS depth=5' in body,'SPS not signalled')
    for i in range(n):
        for ext in ['rbsp','ev']:
            key=f'{i}.{ext}'
            check(sha(recorded/key)==sha(dest/'expected'/key),'event, range, tag or payload mismatch '+key)

def cross(root,program,ref,dest,n):
    result=subprocess.check_output([program,ref,dest/'expected','5',str(n),'1'],text=True).split()
    check(int(result[0])==n and int(result[4])==5,'native writer')

def verify_one(a,rec,program,force):
    name=rec['case']
    root=a.run/'e42'
    ref=(a.run/rec['test_source']).parent
    reuse=rec['reuse']=='True'
    orig=a.run/'windows'/name if reuse else ref/'current'
    log=(a.inbox if reuse else a.run)/rec['anchor_source']
    src=log.parent/('Current.bin' if reuse else 'stream.bin')
    n=int(rec['frames'])
    check(sha(src)==rec['anchor_sha'] and sha(ref/'test.bin')==rec['stream_sha'] and n==32,'reference')
    dest=(root/('forced' if force else 'streams')/name)
    dest.mkdir(exist_ok=True,parents=True)
    stamp=dest/'result.json'
    identity=dict(input=sha(src),test4=sha(ref/'test.bin'),encoder=sha(root/'tail'),
                  native=sha(program),decoder=sha(root/'DecoderTrace'),forced=force)
    if stamp.is_file() and stamp.stat().st_size:
        receipt=json.loads(stamp.read_text())
        if identity==receipt['source'] and receipt['stream']==sha(dest/'test.bin') and receipt['flow']==sha(dest/'data.csv'):
            return receipt
        raise ValueError('identity changed '+name)
    path,table,sps,diffs,bits=reemit(root,dest,src,orig,ref/'captured',n,force)
    pic,_,quality=observations(log,n)
    check(bits[0]==sum(int(t[2]) for t in pic),'counted bits')
    decoder(root,path,dest,n)
    if not force:cross(root,program,orig,dest,n)
    four=rows(ref/'detail.csv')
    prices=rows(ref/'J.csv') if not reuse else None
    for i,(line,x) in enumerate(zip(table,four)):
        check(int(x['k0'])==int(line['k0']) and int(x['kt'])==int(line['k4']),'reference shift')
        b0,b4=int(x['bits0']),int(x['bitst'])
        b5=b0+sps[i]+diffs[i]
        check(int(x['sps'])+8*(int(line['wire4'])-int(line['wire0']))==b4-b0,'E4.1 cost')
        line.update(bits0=b0,bits4=b4,bits5=b5,sps=sps[i],
                    lambda_pic=prices[i]['lambda_pic'] if prices else '')
    save(dest/'data.csv',table)
    check(sum(int(x['bits5']) for x in table)==bits[1],'candidate rate')
    receipt=dict(source=identity,stream=sha(path),flow=sha(dest/'data.csv'),bits=bits,verified=True)
    stamp.write_text(json.dumps(receipt,indent=2)+'\n')
    print(name,'forced' if force else 'selected',bits,'%.6f%%'%(100*(bits[1]/bits[0]-1)),flush=True)
    return receipt

def direct(run,native):
    # A full HHI encode using actual syntax generation and HHI's own post-search selector.
    root=run/'e42'
    ref=native/'d0'
    trial=native/'d5'
    n=4
    for tag in (ref,trial):
        check((tag/'decode.log').read_text().count('(OK)')==n,'real decoder')
    check(sha(ref/'decode.yuv')==sha(trial/'decode.yuv'),'YUV')
    def audit(path):return [s for s in (path/'audit.log').read_text().splitlines() if s.startswith(('E4RD ','E4END '))]
    check(audit(ref)==audit(trial) and len(audit(ref))>n,'search trace')
    target=root/'nativeCheck'
    src=ref/'stream.bin'
    capture(root/'DecoderTrace',src,target/'current',n)
    four=target/'four'
    four.mkdir(exist_ok=True)
    subprocess.run([run/'emit',target/'current',str(n),'4',four],check=True)
    bs,t,s,v,b=reemit(root,target,src,target/'current',four,n)
    check(sha(bs)==sha(trial/'stream.bin'),'E4.2 native bytes')
    masks=[int(z.split()[2]) for z in (trial/'audit.log').read_text().splitlines() if z.startswith('E42TAG ')]
    check(masks==[int(z['mask']) for z in t],'native selector')
    decoder(root,bs,target,n)
    ps,br,y=observations(ref/'encode.log',n)
    pt,tr,u=observations(trial/'encode.log',n)
    check(y==u and [sum(int(x[2]) for x in group) for group in (ps,pt)]==b,'native summary')
    result=dict(case=native.name,frames=n,bits=b,rate=[br,tr],selectors=masks,
                decoded_sha=sha(ref/'decode.yuv'),current_sha=sha(src),test_sha=sha(bs),tree_and_cut_lines=len(audit(ref)))
    (target/'paired.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)

def aggregate(a,sample):
    folder=a.run/'e42/streams'
    points=[];flow=[];choices=Counter()
    for x in sample:
        name=x['case']
        path=folder/name
        if not (path/'result.json').exists():continue
        receipt=json.loads((path/'result.json').read_text())
        check(receipt['verified'] and receipt['flow']==sha(path/'data.csv') and sha(path/'test.bin')==receipt['stream'],'record')
        tab=rows(path/'data.csv')
        c0,c4,c5=[sum(int(z[k]) for z in tab) for k in ('bits0','bits4','bits5')]
        check([c0,c5]==receipt['bits'] and int(x['bit_diff'])==c4-c0,'rates')
        row=dict(x)
        row.update(qp=int(row['qp']),depth=5,anchor_rate_kbps=float(row['anchor_rate_kbps']),
                   test_rate_kbps=c5*int(x['fps'])/int(x['frames'])/1000,
                   bit_diff=c5-c0,rate_pct=100*(c5/c0-1),filet=8*(path/'test.bin').stat().st_size,
                   test_source=str((path/'result.json').relative_to(a.run)),stream_sha=receipt['stream'],
                   detail_sha=receipt['flow'],native_pair=False)
        check(row['filet']-int(row['file0'])==c5-c0,'complete file')
        for k in ts.METRICS[1:]:
            for p in ('anchor_','test_'):row[p+k]=float(row[p+k])
        points.append(row)
        hist=Counter(int(t['mask']) for t in tab);choices.update(hist)
        def j(col):
            if not tab[0]['lambda_pic']:return ''
            return sum(float(t['lambda_pic'])*(int(t[col])-int(t['bits0'])) for t in tab)
        changes=[int(t['bits5'])-int(t['bits4']) for t in tab]
        flow.append(dict(case=name,sequence=x['sequence'],window=x['cohort'][-1],qp=x['qp'],bits0=c0,bits4=c4,bits5=c5,
                     better=sum(u<0 for u in changes),equal=changes.count(0),worse=sum(u>0 for u in changes),
                     costlier_than_current=sum(int(u['bits5'])>int(u['bits0']) for u in tab),
                     activation=sum(int(t['sps']) for t in tab),marker_delta_bits=8*sum(int(t['tag_delta']) for t in tab),
                     max_marker_delta_bytes=max(int(t['tag_delta']) for t in tab),
                     min_width=min(int(t['width']) for t in tab),
                     min_rbsp_bit_saving=sum(8*(int(t['rbsp4'])-int(t['min_payload'])) for t in tab),
                     J4=j('bits4'),J5=j('bits5'),**{f'mask{i}':hist[i] for i in range(16)}))
    dest=a.run/'e42/reports'
    dest.mkdir(parents=True,exist_ok=True)
    if not points:return
    for file,z in [('points',points),('flow',flow)]:save(dest/f'{file}.csv',z)
    seq,qp,avg=curves(points)
    for file,data in [('curves',seq),('single_qp',qp),('average',avg)]:
        if data:save(dest/f'{file}.csv',data)
    print(len(points),'streams',sum(choices.values()),'frames',dict(sorted(choices.items())))
    if len(points)==56:
        check(len(seq)==28 and all(v['status']=='complete' for v in seq),'complete')
        results=[]
        for basis in ['HHI','all_bytes']:
            for group in ['C','E','CE',*sorted({v['sequence'] for v in points})]:
                for side in ['A','B','AB']:
                    z=[v for v in seq if v['rate_basis']==basis and v['cohort'][-1] in side and
                       (v['sequence']==group or (group in ('C','E','CE') and
                      ('E' if v['sequence'] in ('FourPeople','Johnny','KristenAndSara') else 'C') in group))]
                    results.append(dict(rate_basis=basis,subset=group,windows=side,curves=len(z),
                                        **{k:mean(t[k] for t in z) for k in ts.BD}))
        save(dest/'means.csv',results)
        print([z for z in results if z['subset']=='CE' and z['rate_basis']=='HHI'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--inbox',type=Path,default=DEFAULT)
    p.add_argument('--report',type=Path)
    p.add_argument('--direct',type=Path)
    p.add_argument('--force-all',action='store_true')
    p.add_argument('--key',nargs='+')
    p.add_argument('--no-build',action='store_true')
    a=p.parse_args()
    if a.direct:direct(a.run,a.direct)
    if a.report:
        prog=ROOT/'build/atg_e42-on/bin/ObservedPath' if a.no_build else build('tail')
        sample=rows(a.report/'CE_points.csv')
        selected=[x for x in sample if not a.key or x['case'] in a.key]
        check(selected and (not a.key or len(selected)==len(a.key)),'keys')
        if a.force_all:verify_one(a,selected[0],prog,True)
        for rec in selected:verify_one(a,rec,prog,False)
        aggregate(a,sample)

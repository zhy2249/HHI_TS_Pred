"""RitualDance, a single held title. Use actual HHI bit counting, per-segment receipts and direct integration."""
from combine import *
from common_report import *
from streams import prefix
from actual3 import versions as v3
from actual8 import versions as v8
from actual9b import versions as v9
from actual10 import versions as v10
part=outD/'part6'
def verify_data():
    load()
    methods={'Current':(src,'','',0),'E85-M':(m,'rows','actual_freshB/E85-M_validation.csv',0xe855),'S1-3':(r/'versions/S1','s1_med','actual_freshB/S1-med_validation.csv',0xe913)}
    for prof,b in enumerate(['high','med','lite'],5):methods['S2-'+str(prof)]=(r/'versions/S2','s2_'+b,'actual_freshB/S2-'+b+'_validation.csv',0xe910+prof)
    for v,collection in [(3,[(x,'',q)for x,q in v3]),(8,v8),(9,v9),(10,v10)]:
        for nm,loc,prof in collection:
            methods[f'S{v}-{prof}']=(r/f'versions/S{v}',nm,f'btest{v}/{nm}_verified.csv',0xe910+prof)
    samples=[v for v in inventory()if v[0]=='freshB']
    assert len(samples)==4 and len(methods)==20
    panels={};pieces=[];checks=[];catalog=[];cohort='B8'
    for tag,k,n,folder in sorted(samples):
        assert n==8 and k.startswith('lowdelay_RitualDance_s256_f8_q') and tag=='freshB'
        ref=r/'fresh'/k
        proof=json.loads((ref/'ok.json').read_text())
        assert proof['sha']==sha(ref/'stream.bin')==sha(folder/'input.bin')
        assert proof['rec']==sha(ref/'rec.yuv')==sha(ref/'verify.yuv')
        assert proof['log']==sha(folder/'encode.log')==sha(ref/'encode.log')
        assert proof['job']['encoder']==sha(src/'EncoderApp')and proof['job']['decoder']==sha(src/'DecoderApp')
        assert proof['md5']==json.loads((folder/'ready.json').read_text())['md5'] and len(proof['md5'])==n
        title,q,fps,ps=price9.data(tag,k,n,folder)
        assert title=='RitualDance'and fps==60 and q in (22,27,32,37)
        blob=(folder/'input.bin').read_bytes()
        bits=count(blob)
        catalog.append(dict(case=k,frames=n,qp=q,encoder=proof['job']['encoder'],decoder=proof['job']['decoder'],cfg=proof['job']['cfg'],sequence=proof['job']['seq'],source_bytes=proof['job']['size'],stream=proof['sha'],log=proof['log'],raw_sha=proof['rec'],md5='|'.join(proof['md5'])))
        for name,(binpath,kind,transcript,mark)in methods.items():
            if name=='Current':out=blob
            else:
                full=r/kind/k
                out=signal(rewrite(blob,folder,full,n)[0],mark)
                assert out==(full/'stream.bin').read_bytes(),(name,k)
                z,=[x for x in rows(r/transcript) if x['case']==k]
                assert z['input']==bytedigest(out)and z['output']==proof['rec'] and int(z['checked'])==8 and z['decoder']==sha(binpath/'DecoderApp'),(k,name)
                if name!='E85-M':assert int(z['profile'])==mark-0xe910
                assert z.get('cur_sha',proof['rec'])==proof['rec']
                assert z.get('reference',proof['job']['decoder'])==proof['job']['decoder']
                z.update(cur_sha=proof['rec'],reference=proof['job']['decoder'])
                checks.append(dict(method=name,**z))
            used=count(out)
            if name=='E85-M':m_bits=used
            panels[title,name,q]=dict(scope=cohort,category='B',title=title,case=k,name=name,start=256,frames=n,qp=q,bits=used,file_bits=8*len(out),rate_kbps=used*fps/n/1000,
                                       psnr_y_db=ps[0],psnr_u_db=ps[1],psnr_v_db=ps[2],current_bits=bits,current_rate_kbps=bits*fps/n/1000,current_psnr_y_db=ps[0],current_psnr_u_db=ps[1],current_psnr_v_db=ps[2],
                                       pct_current=100*(used/bits-1),sha256=bytedigest(out),status='native_original'if name=='Current'else 'integer_exact_decoded',source=k+'/'+(kind or 'Current'))
            head=count(prefix(out,1))
            pieces.append(dict(case=k,qp=q,name=name,idr_bits=head,inter_bits=used-head,total=used))
        for name in methods:
            z=panels[title,name,q]
            z.update(baseline_M=m_bits,pct_m=100*(z['bits']/m_bits-1))
    y=[];subs=[];scores=[]
    for before in ['Current','E85-M','S3-8','S8-12','S9-14','S10-18']:
        for name in methods:
            if before==name:continue
            res=curve(panels,'RitualDance',before,name);assert res['gap']<1.e-8
            y.append(res)
            for q in [22,27,32,37]:subs.append(dict(curve(panels,'RitualDance',before,name,q),replaced=q))
            scores.append(dict(scope=cohort,reference=before,method=name,sequences=1,**{c:res[c]for c in BD}))
            if before=='Current':print(name,values(res),flush=True)
    assert len(y)==114 and len(panels)==80 and len(checks)==76
    for z in pieces:
        for col in ['idr_bits','inter_bits','total']:
            current,=[x[col]for x in pieces if x['qp']==z['qp'] and x['name']=='Current']
            z['pct_'+col]=100*(z[col]/current-1)
    for col,tab in [('points',list(panels.values())),('curves',y),('means',scores),('qp',subs),('pieces',pieces),('catalog',catalog),('decoded',checks)]:
        save(r/'reportB8'/('ritual_'+col+'.csv'),tab)
    print('verified',recheck(r/'reportB8','ritual'))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':verify_data()

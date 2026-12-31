from ledger5 import *
def register():
 checks=[]
 for c in csvread('closed.csv'):
    k=c['key'];m=fb.info(k)
    h=load(V/f'no_mark/{k}/ok.json')
    for t in ('F3','F5'):
        a=V/('loop'if t=='F3'else'no_mark')/k
        md=sha(a/'dec.yuv');assert md==sha(a/'enc.yuv')
        assert md==(c['recon']if t=='F3'else h['reconstruction'])
        assert sha(a/'loop.bin')==(c['stream']if t=='F3'else h['stream'])
        e=(a/('enc.log'if t=='F3'else'encode.log')).read_text()
        f=(a/'decode.log').read_text()
        assert f.count('(OK)')==3 and len(re.findall('^POC',e,re.M))==3
        assert 'identity=0xD5'+t[1]+'3'in e and 'identity=0xD5'+t[1]+'3'in f
        wall=re.search(r'Total Time:\s+([0-9.]+) sec\. \[user\]\s+([0-9.]+) sec',e)
        checks.append(dict(key=k,profile=t,encoder_hash=sha(root(3,int(t[1]))/'bin/release/EncoderApp'),decoder_hash=sha(root(3,int(t[1]))/'bin/release/DecoderApp'),encoder_reported_cpu=wall[1],elapsed=wall[2],matched_md5=3,stream=sha(a/'loop.bin'),output=md,fields='native / 3 frames'))
 write(V/'feedback_checks.csv',checks)
def profile_results():
 for phase in ['short_','ablation_']:
    for r in csvread(phase+'results.csv'):
        print(phase,r['model'],r['ref'],*[float('%.5f'%float(r[k]))for k in ledger.BD])
 a=csvread('ablation_frames.csv');stats=[]
 for role in ('J3-Add+F3','J3-Add+F5','J3-Add+F1','J3-Add+F2'):
    for pivot in ['J3-Add']+(['J3-Add+F5']if role=='J3-Add+F3'else[]):
        for p in ('first','later','all'):
            pair=lambda k,z,t:next(b for b in a if b['key']==k and b['method']==z and b['poc']==str(t))
            def diff(k,j,name):return float(pair(k,role,j)[name])-float(pair(k,pivot,j)[name])
            vs=[(k,j) for k in fb.cases()for j in range(3)if p=='all'or (p=='first')==(j==0)]
            vals={c:st.mean(diff(k,j,c)for k,j in vs)for c in ['VCL_bits','Y','U','V']}
            t=dict(method=role,ref=pivot,scope=p,n=len(vs),**vals);stats.append(t)
            print(role,pivot,p,'%.6f'%t['Y'])
 write(V/'propagation.csv',stats)
if __name__=='__main__':
 register();profile_results()

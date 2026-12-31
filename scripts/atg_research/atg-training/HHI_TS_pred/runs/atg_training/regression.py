from finaldata import *
import tempfile,resource
trainer=H/'bin/release/CabacModelTraining'
def invoke(cmd,needle=None):
 p=subprocess.run(cmd,capture_output=True,text=True,cwd=R)
 if needle is None:assert p.returncode==0,(cmd,p.stderr[-400:])
 else:assert p.returncode!=0 and needle in (p.stderr+p.stdout),(cmd,p.returncode,needle,p.stderr[-300:])
 return p.stdout
def base(test):
 return re.findall(r'group=(\d) tables=\d+ identity=0x([A-F0-9]{4}) weights=([A-F0-9]+)',test)
def collectest(g,d,rows):
 seed=program(g);child=program(g,True)
 group=R/'examples'/('g'+str(g));manifest=group/'manifest.tsv'
 train=[trainer,'fit','--group',str(g),'--manifest',manifest]
 for kind,name,tag in [(seed,'seed','init'),(child,'trained','trained')]:
    other=child if kind==seed else seed
    for cfg in ['RA','LB']:
        src=R/'verify'/tag/f'g{g}'/cfg/'v.bin'
        invoke([other/'DecoderApp','-b',src],'E10 model mismatch')
        invoke([kind/'CabacModelCollect','-b',src,'-o',d/'invalid.cmt'],'requires a retrained Current stream')
        assert not(d/'invalid.cmt').exists() and not(d/'invalid.cmt.part').exists()
        rows.append(dict(group=g,config=cfg,stream=name,wrong_model_rejected=1,modified_input_rejected=1))
 initial=d/'seed.inl'
 invoke([trainer,'export','--out',initial]);assert initial.read_bytes()==(R/'plain.inl').read_bytes()
 invoke([trainer,'export','--out',initial],'provide a new')
 zero=d/'zero.inl';output=invoke([*train,'--passes','0','--out',zero,'--require-valid'])
 assert 'changed_cells=0'in output and zero.read_bytes()==initial.read_bytes()
 o=d/'trial.inl'
 out=invoke([*train,'--out',o])
 assert 'split=test' not in out and sha(o)==sha(R/f'fitted/g{g}.inl')
 p0,p1=base(out)[:3],base(out)[3:];assert len(p0)==3 and len(p1)==3
 for i in range(1,4):assert (p0[i-1]==p1[i-1])==(i!=g)
 v=d/'rejected.inl'
 invoke([*train,'--out',v,'--require-valid'],'validation payload increased')
 assert not v.exists()
 caps=R/'fitted'/f'sparse{g}.inl'
 if not caps.exists():
    txt=invoke([*train,'--passes','1','--max-updates','32','--out',caps])
    n=int(re.search('changed_cells=(\\d+)',txt)[1]);assert 0<n<=32
 for args,msg in [(['--passes','-2'],'invalid unsigned'),(['--max-updates','0'],'positive'),(['--ridge','nan'],'invalid ridge'),(['--passes','1','--passes','3'],'duplicate'),(['--group','1'],'duplicate')]:
    invoke([*train,'--out',v,*args],msg);assert not v.exists()
 bad=d/'broken.inl';synced(bad,initial.read_bytes().replace(b'namespace e10weights',b'namespace other'))
 invoke([trainer,'inspect','--initial',bad],'canonical')
 alt=d/'inputs.tsv'
 for t,msg in [('valid\tone\t1\t','missing train samples'),('train\tbad\tinf\t','invalid weight'),('train\tbad\t0\t','invalid weight')]:
    synced(alt,t+str(group/'LB_crop.cmt')+'\n')
    invoke([trainer,'fit','--group',str(g),'--manifest',alt,'--out',v],msg)
 f0=bytearray((group/'LB_crop.cmt').read_bytes())
 for pos,msg in [(8,'different feature'),(-1,'bad checksum')]:
    f=f0.copy();f[pos]^=1
    synced(d/'bad.cmt',f)
    synced(alt,'train\tsample\t1\tbad.cmt\n')
    invoke([trainer,'evaluate','--group',str(g),'--manifest',alt],msg)
 print(g,'PASS',p0[g-1],p1[g-1],flush=True)
if __name__=='__main__':
 rows=[]
 for i in [1,2,3]:
    with tempfile.TemporaryDirectory(dir=R)as t:collectest(i,P(t),rows)
 writecsv(R/'rejection.csv',rows)

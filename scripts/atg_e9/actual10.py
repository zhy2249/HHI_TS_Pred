from actual8 import *
import actual8
from make10 import modes
versions=[('s10_'+nm,'tap10_'+nm,v) for v,nm in modes.items()]
exe=r/'versions/S10'
def scopes(tag):
    assert tag in ('bound10','btest10')
    return actual8.scopes('bound8'if tag=='bound10'else'btest8')
def verify():
    info=json.loads((r/'freeze10.json').read_text())
    for k,h in info['hashes'].items():assert sha(w/k)==h,k
    f=exe/'HHI/E9-SHA256SUMS'
    assert sha(f)=='296722b5f1713cf015d19c5814c85a6288d00918f8a02aae491668b65c08cae9'
    for line in f.read_text().splitlines():
        h,k=line.split('  ',1);assert sha(exe/'HHI'/k)==h
def prepare(tag):
    verify();load()
    for sc in scopes(tag):
        items=[(s,k,n,p)for s,k,n,p in inventory()if s==sc];assert items
        if sc in ['market','unseen32','freshB']:
            for tool,prefix,check in [('price10','fee10','forecast'),('price10b','tap10','rangeOnly')]:
                if not all((r/(prefix+'_'+check)/k/f'{i}.rbsp').is_file()and (r/(prefix+'_'+check)/k/f'{i}.rbsp').stat().st_size>0 for _,k,n,p in items for i in range(n)):
                    subprocess.run([r/tool,r,sc,prefix],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
                    subprocess.run(['sync','-f',r],check=True)
        for _,k,n,p in items:
            for name,loc,v in versions:
                dest=r/name/k;dest.mkdir(exist_ok=True,parents=True)
                for i in range(n):
                    x=r/loc/k/f'{i}.rbsp';y=dest/x.name
                    if not y.exists():os.link(x,y)
                    assert sha(x)==sha(y)and x.stat().st_size
    controls=[('s3_synth','s3_synth',0xe918),('s8_fused_hi','s8_fused_hi',0xe91c),('s9_pressure','s9_pressure',0xe91e),('s9_adaptive','s9_adaptive',0xe920)]
    price9.rates9(controls+[(nm,nm,0xe910+v)for nm,loc,v in versions],r/tag,scopes(tag),True,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
def gates():
    s=(t/'gates9.py').read_text().replace('versions/S9','versions/S10').replace('({},25)','({},29)').replace('range(18)','range(22)').replace("('18','99'","('22','99'").replace('compiled=14 revision=S9','compiled=18 revision=S10').replace("'s9_node64'))","'s9_node64','s10_pair','s10_range','s10_pairLite','s10_metadata'))").replace("'S9'","'S10'")
    s=s.replace('            for app,k,env,ok in options:',"            if mode>=29:options.append((r/'versions/S9/DecoderApp','S9',{},False))\n            for app,k,env,ok in options:")
    s=s.replace("gates9.csv","gates10.csv")
    (t/'gates10.py').write_text(s)
    subprocess.run([sys.executable,t/'gates10.py'],check=True)
    z=rows(r/'gates10.csv')
    assert len(z)==194,len(z)
    subprocess.run(['sync','-f',r],check=True)
def generate10():
    s=(t/'check9b.py').read_text().replace('actual9b','actual10').replace('verify9()','verify()').replace("app_info('S9')","app_info('S10')").replace("tag=='bound9'","tag=='bound10'").replace('decode9check','decode10check')
    (t/'check10.py').write_text(s)
    s=(t/'test_native8.py').read_text().replace('actual8','actual10').replace('smoke8','smoke10').replace('bound8','bound10').replace('compiled=10 revision=S8','compiled=18 revision=S10')
    (t/'spot10.py').write_text(s)
    s=(t/'check9b.sh').read_text()
    for k,v in [('versions/S9/','versions/S10/'),('bound9','bound10'),('gates9.csv','gates10.csv'),('gate9 ','gate10 '),('actual9b.py','actual10.py'),('s9_node64','s10_metadata'),('verify9 ','verify10 '),("'14 s9_pressure' '16 s9_adaptive'","'18 s10_pair' '20 s10_pairLite'"),('smoke9','smoke10'),('spot9.py','spot10.py')]:s=s.replace(k,v)
    (t/'test10.sh').write_text('\n'.join(line for line in s.splitlines()if 'compat9'not in line)+'\n')
    s=(t/'time9.py').read_text().replace('pilot9','pilot10').replace('long9','long10').replace('ritual9','ritual10')
    s=s.replace("'S3-8':('s3_synth',r/'versions/S3',8),","").replace("'S9-16':('s9_adaptive',r/'versions/S9',16)","'S10-18':('s10_pair',r/'versions/S10',18),'S10-20':('s10_pairLite',r/'versions/S10',20)")
    (t/'time10.py').write_text(s)
    (t/'bench10.sh').write_text((t/'bench9.sh').read_text().replace('time9.py','time10.py'))
if __name__=='__main__':
    arg=sys.argv[1];tag=sys.argv[2]if len(sys.argv)>2 else 'bound10'
    assert tag in ('bound10','btest10')
    if arg=='prepare':generate10();prepare(tag)
    elif arg=='gates':gates()
    elif arg=='decode':
        import check10
        check10.decode10check(tag)
    else:raise ValueError(arg)
    print('complete',arg,tag,flush=True)

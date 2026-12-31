from deploy11 import *
import factory11 as lab
modes=[('V2','flags'),('V3','select'),('V4','scaled')]
def work(tag,name):
    if (R/tag/'decoded.csv').exists():return
    if not (R/'versions'/tag/'identity.json').exists():
        seed=R/'versions/B2/HHI'
        place=R/'lane/HHI';lab.W=place
        if not (place/'E11-SHA256SUMS').is_file():shutil.copytree(seed,place,dirs_exist_ok=True)
        lab.lower(tag,'Budget',name,'byte')
        if tag in ['V2','V3']:
            _,_,banks=lab.getinput('Budget',name)
            extra={k-384 for b in banks for _,_,key,v in b for k,t in key if k>=384}
            assert all((x%24<12 if x<48 else (x-48)%16<9)for x in extra)
            # Keep the exact representation read in this route. No coefficient access for the CU flags.
            src=(T/'E11Graph.h').read_text()
            src=src[:src.index(' if(u.skip||')]+src[src.index('\n}\ninline void observe'):]
            src=src.replace(' const auto &a=u.block(ch);',' (void)ch;')
            src=src.replace('for(int j=0;j<16;j++)','for(int j=0;j<9;j++)')
            lab.put(lab.dest/'E11Graph.h',src)
        with (R/('build-'+tag+'.log')).open('w')as f:
            subprocess.run(['make','-j'],cwd=place,env=dict(clean(),HHI_JOBS='4'),stdout=f,stderr=f,check=True)
        inventory(tag,place)
    path=R/tag/'streams'
    if not path.exists():path.symlink_to(R/'Budget/streams',target_is_directory=True)
    write(R/tag/'order.txt',name+' 0\n')
    validate(tag,True,workers=2);validate(tag,False,workers=2)
if __name__=='__main__':
    while not (R/'Budget/extra/means.csv').exists():time.sleep(4)
    for tag,name in modes:work(tag,name)


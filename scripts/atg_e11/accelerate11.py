from deploy11 import *
import shutil
def drive(old,tag):
    if (R/tag/'decoded.csv').is_file():return
    base=R/'versions'/old/'HHI'
    stamp=json.loads((base.parent/'identity.json').read_text())
    assert stamp['pack']==sha(base/'E11-SHA256SUMS')
    serial=R/'circuit/HHI'
    if not(serial/'E11-SHA256SUMS').is_file():
        shutil.copytree(base,serial,dirs_exist_ok=True)
    h='source/Lib/CommonLib/E11/source11.h'
    c='source/Lib/CommonLib/E11Engine.cpp'
    for line in (base/'E11-SHA256SUMS').read_text().splitlines():
        z,n=line.split('  ',1)
        assert z==sha(base/n)and(n in (h,c)or z==sha(serial/n)),n
    x=(base/h).read_text()
    exp={int(k):v for k,v in re.findall(r'a\[(\d+)\]=([^;]+);',x)}
    assert len(exp)==48
    head=x[:x.index('    using Extra')]
    sig="""    template<unsigned I> inline uint16_t read(unsigned g,unsigned tick) const {
       static_assert(I<48);
       [[maybe_unused]] auto fit=[](unsigned x){return uint16_t(std::min(65535u,x));};
       [[maybe_unused]] auto lg=[](unsigned x){return x?unsigned(32-__builtin_clz(x)):0u;};
"""
    body=sig+''.join(f'       if constexpr (I=={k}) return uint16_t({v});\n'for k,v in sorted(exp.items()))+'       return 0;\n    }\n};\n}\n'
    if (serial/h).read_text()!=head+body:write(serial/h,head+body)
    src=(base/c).read_text()
    revised,n=re.subn(r'ledger\.read\(a.c,g,p.tick\)\[(\d+)\]',r'ledger.read<\1>(g,p.tick)',src.replace('revision[]="'+old+'"','revision[]="'+tag+'"'))
    assert n>0 and 'ledger.read('not in revised
    if (serial/c).read_text()!=revised:write(serial/c,revised)
    v=json.loads((R/old/'version.json').read_text());v.update(tag=tag,scalar_reads=n,old=old)
    write(R/tag/'version.json',json.dumps(v,indent=2))
    for f in ['shape.csv','order.txt']:shutil.copyfile(R/old/f,R/tag/f)
    if not (R/tag/'streams').exists():(R/tag/'streams').symlink_to(R/'Orbit/streams',target_is_directory=True)
    if not(R/'versions'/tag/'identity.json').exists():
        with (R/('build-'+tag+'.log')).open('w')as q:
            subprocess.run(['make','-j'],cwd=serial,env=dict(clean(),HHI_JOBS='5'),stdout=q,stderr=q,check=True)
        inventory(tag,serial)
    validate(tag,True,workers=2);validate(tag,False,workers=2)
if __name__=='__main__':
    while not(R/'timing/main/totals.csv').exists():time.sleep(5)
    for a,b in [('B4','F4'),('B5','F5')]:drive(a,b)


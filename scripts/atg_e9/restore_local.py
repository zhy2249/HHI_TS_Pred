"""Local-only copy of the project's verified bounded reservation fix for this 4.2.0 recovery tool."""
from foundation import *
import shutil,ast
archive=main/'runs/atg_e4_20261214/session'
local=r/'recovery'
fix=main.parent/'HHI_TS_decoder_r20/scripts/ts_checkpoint_heap.py'
stock='e83a7580e6949248ff4831b3a4eca66c12599aa9968baa54dd58e0d17f35ea36'
def build():
    assert os.sysconf('SC_PAGE_SIZE')==4096
    assert sha(archive/'prefix/bin/mtcp_restart')==stock==sha(archive/'src/bin/mtcp_restart')
    assert '4.2.0' in subprocess.check_output([archive/'prefix/bin/dmtcp_restart','--version'],text=True)
    assigns=[x for x in ast.walk(ast.parse(fix.read_text())) if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name)and x.targets[0].id=='change']
    assert len(assigns)==1 and isinstance(assigns[0].value,ast.BinOp)
    body=ast.literal_eval(assigns[0].value.right)
    assert 'const uint64_t chunk = 256ULL * 1024 * 1024' in body and 'current_brk = new_brk' in body and 'mtcp_abort();' in body
    local.mkdir(exist_ok=True)
    code=local/'src'
    distro=local/'prefix'
    for obj in ['src','prefix']:
        if not (local/obj).exists():shutil.copytree(archive/obj,local/obj,symlinks=True,ignore=shutil.ignore_patterns('.git'))
    source=code/'src/mtcp/mtcp_restart.c'
    template=(archive/'src/src/mtcp/mtcp_restart.c').read_text()
    old='    new_brk = (uint64_t) mtcp_sys_brk(rinfo->ckptHdr.savedBrk);'
    assert template.count(old)==1
    source.write_text(template.replace(old,old+body))
    with (local/'build.log').open('wb')as log:
        subprocess.run(['make','-C',str(code/'src/mtcp'),'targetdir='+str(code),'build'],stdout=log,stderr=log,check=True)
    new=code/'bin/mtcp_restart';assert sha(new)!=stock
    shutil.copy2(new,distro/'bin/mtcp_restart')
    assert sha(archive/'prefix/bin/mtcp_restart')==stock
    differences=[f.relative_to(distro).as_posix()for f in distro.rglob('*')if f.is_file()and sha(f)!=sha(archive/'prefix'/f.relative_to(distro))]
    assert differences==['bin/mtcp_restart'],differences
    (local/'proof.json').write_text(json.dumps(dict(fix=sha(fix),stock=stock,change=sha(source),new=sha(new),differences=differences),indent=2))
    print('isolated loader verified',sha(new))
if __name__=='__main__':build()

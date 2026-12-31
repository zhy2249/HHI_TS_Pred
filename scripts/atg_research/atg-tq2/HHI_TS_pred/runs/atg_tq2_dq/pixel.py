from build_probe import *
def patch2(s,n):
    if n=='DecCu':
        return patch(s,n).replace('sample.h','score.h').replace('fold::test','shift::test')
    key='  DTRACE_COEFF_BUF(D_TCOEFF, tempCoeff, tu, tu.cu->predMode, compID);'
    assert s.count(key)==1
    return '#include "score.h"\n'+s.replace(key,'  if(shift::option)shift::apply(tu,compID,tempCoeff,cQP,shift::option);\n'+key)
def build2():
    objs=[]
    for nm,lib in [('TrQuant','CommonLib'),('DecCu','DecoderLib')]:
        d,=[x for x in db(b/'compile_commands.json')if x['file'].endswith('/'+nm+'.cpp')and '/'+lib+'.dir/'in x['command']]
        file=S/lib/(nm+'.cpp');out=R/('pix'+nm+'.cpp');out.write_text(patch2(file.read_text(),nm))
        cmd=shlex.split(d['command']);cmd=cmd[:cmd.index('-o')]+['-I'+str(S/lib),'-I'+str(R),'-o',str(out.with_suffix('.o')),'-c',str(out)]
        subprocess.run(cmd,cwd=b,check=True);objs.append(str(out.with_suffix('.o')))
    cwd=b/'source/App/DecoderApp';cmd=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(R/'Pixels');cmd[cmd.index('-o'):cmd.index('-o')]=objs
    subprocess.run(cmd,cwd=cwd,check=True)
if __name__=='__main__':build2()

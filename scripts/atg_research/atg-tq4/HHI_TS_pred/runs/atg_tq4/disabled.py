from observe import *
from price_run import args,keys
import numpy as np
def off(label):
 h=R/label/'HHI/source/Lib'
 def revise(name,s):return '#define JVET_BJUT_TQ4_'+label+' 0\n'+s
 # Link all modified object files against the unmodified reference build.
 # With macro off, types in the dependent headers must match the original ABI.
 for kind,comps in [('Encoder',['DepQuant','Picture','EncCu','EncLib','CABACWriter','VLCWriter']),('Decoder',['DepQuant','Picture','CABACReader','VLCReader'])]:
    # Build using original command database, selecting the candidate includes first.
    cwd=build/'source/App'/(kind+'App')
    db=jsonfile(build/'compile_commands.json');objs=[]
    for n in comps:
       m='Common'if n in ['Picture','DepQuant']else kind
       out=R/('Off'+label+'_'+n+'.o')
       if not out.exists():
          d,=[x for x in db if x['file'].endswith('/'+n+'.cpp')and '/'+m+'Lib.dir/' in x['command']]
          x=shlex.split(d['command']);x=x[:x.index('-o')]
          x=[c.replace(str(S),str(h))for c in x]+['-I'+str(h),'-DJVET_BJUT_TQ4_'+label+'=0','-o',str(out),'-c',str(h/(m+'Lib')/(n+'.cpp'))]
          subprocess.run(x,cwd=build,check=True)
       objs.append(str(out))
    c=shlex.split((cwd/('CMakeFiles/'+kind+'App.dir/link.txt')).read_text())
    c[c.index('-o')+1]=str(R/('Off'+label+kind));c[c.index('-o'):c.index('-o')]=objs
    subprocess.run(c,cwd=cwd,check=True)
def tiny():
 d=R/'tiny';d.mkdir(exist_ok=True)
 y,x=np.indices((128,128));pic=((x*5+y*3+(x*y)%31)%256).astype('u1')
 (d/'sample.yuv').write_bytes(pic.tobytes()+pic[::2,::2].tobytes()+pic[1::2,1::2].tobytes())
 v=[]
 for tag in ['Current','P1','U1']:
    sub=d/tag;sub.mkdir(exist_ok=True)
    app=lambda n:(P3.parents[1]/'bin/release'/(n+'App') if tag=='Current'else R/('Off'+tag+n))
    cmd=args(keys[1],app('Encoder'),sub)
    for opt,val in [('-i',str(d/'sample.yuv')),('-fs','0'),('-f','1')]:cmd[cmd.index(opt)+1]=val
    cmd+=['-wdt','128','-hgt','128','--TemporalFilter=0']
    with (sub/'encode.log').open('wb')as f:subprocess.run(cmd,cwd=sub,stdout=f,stderr=subprocess.STDOUT,check=True)
    with (sub/'decode.log').open('wb')as f:subprocess.run([app('Decoder'),'-b',sub/'stream.bin','-o','d.yuv','--OutputBitDepth=10'],cwd=sub,stdout=f,stderr=subprocess.STDOUT,check=True)
    assert sha(sub/'d.yuv')==sha(sub/'enc.yuv')
    v.append(dict(method=tag,encoder=sha(app('Encoder')),decoder=sha(app('Decoder')),stream=sha(sub/'stream.bin'),rec=sha(sub/'d.yuv')))
 for t in ['stream','rec']:assert len(set(z[t]for z in v))==1
 save(R/'tiny.csv',v);print('tiny bit exact')
if __name__=='__main__':
 if 'build'in sys.argv:
    for z in ['U1','P1']:off(z)
 tiny()

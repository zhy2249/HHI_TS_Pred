from package import *
import shlex
b=P0/'build/vscode-r'
db=json.loads((b/'compile_commands.json').read_text())
for name,module in [('EncLib','Encoder'),('TrQuant','Common'),('VLCWriter','Encoder'),('VLCReader','Decoder')]:
 d,=[z for z in db if z['file'].endswith('/'+name+'.cpp')and '/'+module+'Lib.dir/'in z['command']]
 c=shlex.split(d['command']);cmd=c[:c.index('-o')]+['-DJVET_BJUT_TQ2_Z1=0','-fsyntax-only',d['file']]
 subprocess.run(cmd,cwd=b,check=True)
 print(name,'macro 0 OK')

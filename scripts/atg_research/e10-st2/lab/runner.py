from core import *
name=sys.argv[1]
with (root/'logs'/name).open('a')as f:
 cmd=[sys.executable,'-B','-u',*sys.argv[2:]]
 log(name,cmd)
 code=subprocess.call(cmd,stdout=f,stderr=subprocess.STDOUT)
 if code:print((root/'logs'/name).read_text()[-770:])
 sys.exit(code)

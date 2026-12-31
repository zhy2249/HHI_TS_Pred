from pathlib import Path
import json, re, shlex, subprocess as sp,sys
def get(base,out):
    text=Path('source/Lib/CommonLib/Contexts.h').read_text()
    col=[]
    for name, length in re.findall(r'  static const CtxSet\s+(\w+)(\[\d*\])?;',text):
        count=(int(length[1:-1] or 3) if length else 1)
        for j in range(count):
            n=name+(f'[{j}]' if length else '')
            col.append('  unit("'+n+'",ContextSetCfg::'+n+');')
    source=out/'ctx.cpp'
    source.write_text('#include "Contexts.h"\n#include <cstdio>\nvoid unit(const char* n,CtxSet t){printf("%u %u %s\\n",t.Offset,t.Size,n);}\nint main(){\n'+
                      '\n'.join(col)+'\nreturn 0;}\n')
    cmd=next(e['command'] for e in json.loads((base/'compile_commands.json').read_text()) if e['file'].endswith('/Contexts.cpp') and 'CMakeFiles/CommonLib.dir' in e['command'])
    args=shlex.split(cmd)
    sp.run(args[:args.index('-o')]+[source,base/'lib/libCommonLib.a','-o',out/'ctx'],check=True)
    return sp.check_output([out/'ctx'],text=True)

if __name__=='__main__':
    b=Path(sys.argv[1]);d=Path(sys.argv[2])
    s=get(b,d)
    (d/'ctx.txt').write_text(s)

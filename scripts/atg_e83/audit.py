"""Debug build for comparing the causal pre-bin views. Never overwrites project source or release binaries."""
import sys,subprocess,shlex,json
from pathlib import Path
build,out=map(lambda x:Path(x).resolve(),sys.argv[1:3])
db=json.loads((build/'compile_commands.json').read_text())
out.mkdir(parents=True,exist_ok=True)
for role in sys.argv[3:]:
    root=Path("source/Lib").resolve()/(role+"Lib")
    objects=[]
    for name in ["Bin"+role]+(["CABACWriter"] if 'writer' in out.name and role=="Encoder" else []):
        cpp=root/(name+'.cpp')
        cmd=shlex.split(next(x['command'] for x in db if x['file']==str(cpp) and f'/{role}Lib.dir/' in x['command']))
        body=cpp.read_text()
        if name.startswith('Bin'):
           needle='  if (path.mode) path.push(ctxId, base, bin);'
           assert body.count(needle)==1
           body=body.replace(needle,"""  if (path.mode >= 2)
  {
    static FILE* dst = std::fopen(std::getenv("E81_VIEW"),"wb");
    uint16_t row[] = { uint16_t(ctxId), uint16_t(base), uint16_t(bin), uint16_t(used), uint16_t(path.epN), uint16_t(path.epWord) };
    std::fwrite(row,1,sizeof(row),dst);
    std::fwrite(&path.a,1,sizeof(path.a),dst);
    std::fwrite(&path.evidence,1,sizeof(path.evidence),dst);
  }
"""+needle)
        src=out/cpp.name
        src.write_text(body)
        obj=src.with_suffix('.o')
        subprocess.run(cmd[:cmd.index('-o')]+['-I'+str(root),'-c',str(src),'-o',str(obj)],check=True)
        objects.append(str(obj))
    a=role+'App'
    app=build/'source/App'/a
    args=shlex.split((app/('CMakeFiles/'+a+'.dir/link.txt')).read_text())
    args[args.index('-o')+1]=str(out/a)
    args[1:1]=objects
    subprocess.run(args,cwd=app,check=True)

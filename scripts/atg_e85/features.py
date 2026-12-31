from pathlib import Path
import sys
here=Path(__file__).resolve().parent
def fields():
    return [l.split(maxsplit=2) for l in (here/'fields.txt').read_text().splitlines() if l and l[0]!='#']
if __name__=='__main__':
 f=fields()
 assert len({a for a,_,_ in f})==len(f)
 dst=Path(sys.argv[1])
 dst.write_text(''.join(f'  put("{a}",{n},unsigned({expr}));\n' for a,n,expr in f))

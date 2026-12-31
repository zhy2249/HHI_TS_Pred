from native104 import *
def run():
    import zip104
    v='L1 J1 K2 M4 M2 M1 L3 L4 M3'.split()
    sys.argv=['zip104.py',*dict.fromkeys(v)]
    os.nice(10)
    zip104.sources_only()
    for tag in sys.argv[1:]:
        src=R/'versions'/tag/'HHI'
        for suf in ('HHI','source'):
            with zip104.zipfile.ZipFile(R/'delivery'/('E104-'+tag+'-'+suf+'.zip'))as arc:
                expected={('HHI/' if suf=='HHI'else '')+str(p.relative_to(src)):p for p in (src if suf=='HHI'else src/'source').rglob('*') if p.is_file()}
                assert set(expected)==set(arc.namelist())
                for name,path in expected.items():assert arc.read(name)==path.read_bytes()
    write(R/'delivery/checks.json',json.dumps({p.name:sha(p)for p in (R/'delivery').glob('E104-*-*.zip')},indent=1));sync()
    if not(R/'fromzip/ready.json').exists():
        import clean104
        clean104.go()
if __name__=='__main__':run()

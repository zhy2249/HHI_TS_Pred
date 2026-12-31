from statfix import *
s=(R/'deliver.py').read_text().replace("f=R/('native-plan.json'if label=='P1'else'uplan.json')","f=R/(label+'-final.json')").replace("assert not fresh.exists()\n                z.extractall(fresh)",'''assert fresh.exists()
                changes=[]
                for name in z.namelist():
                    b=z.read(name)
                    if (fresh/name).read_bytes()!=b:
                        changes.append(name)
                        assert name in ['HHI/'+s for s in plan['analyser_files']],name
                        (fresh/name).write_bytes(b)
                print("changed",changes,flush=True)''')
exec(s)

"""Compile one study translation unit and relink a private copy of an existing CMake release."""
from pathlib import Path
import re
import shlex
import shutil
import subprocess


def compiler_for(build, unit):
    library = unit.parent.name
    cwd = build/'source/Lib'/library
    flags = (cwd/f'CMakeFiles/{library}.dir/flags.make').read_text()
    cmd = ['/usr/bin/c++','-iquote',str(unit.parent)]
    for key in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        cmd += shlex.split(re.search(rf'^{key} = (.*)$', flags, re.M)[1])
    return cwd, cmd


def relink(build, raw, original, generated, targets):
    cwd, compiler = compiler_for(build, original)
    obj = raw/(original.name+'.o')
    subprocess.run([*compiler,'-o',obj,'-c',generated],cwd=cwd,check=True)
    name = 'lib'+original.parent.name+'.a'
    archive = raw/name
    shutil.copyfile(build/'lib'/name,archive)
    subprocess.run(['ar','rcs',archive,obj],check=True)
    for target in targets:
        app = build/'source/App'/target
        cmd = shlex.split((app/f'CMakeFiles/{target}.dir/link.txt').read_text())
        cmd[cmd.index('-o')+1] = str(raw/target)
        arg = '../../../lib/'+name
        if arg not in cmd:
            raise ValueError(f'{target} does not link {name}')
        cmd = [str(archive) if v == arg else v for v in cmd]
        subprocess.run(cmd,cwd=app,check=True)

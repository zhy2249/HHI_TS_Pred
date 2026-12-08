"""Relink selected study translation units into a private copy of an existing CMake release."""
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
    relink_units(build,raw,[(original,generated)],targets)


def relink_units(build, raw, units, targets):
    replacements = {}
    for original,generated in units:
        cwd, compiler = compiler_for(build, original)
        obj = raw/(original.name+'.o')
        subprocess.run([*compiler,'-o',obj,'-c',generated],cwd=cwd,check=True)
        name = 'lib'+original.parent.name+'.a'
        arg = '../../../lib/'+name
        if arg not in replacements:
            replacements[arg] = raw/name
            shutil.copyfile(build/'lib'/name,replacements[arg])
        subprocess.run(['ar','rcs',replacements[arg],obj],check=True)
    for target in targets:
        app = build/'source/App'/target
        cmd = shlex.split((app/f'CMakeFiles/{target}.dir/link.txt').read_text())
        cmd[cmd.index('-o')+1] = str(raw/target)
        if not replacements.keys() <= set(cmd):
            raise ValueError(f'{target} does not link every modified library')
        cmd = [str(replacements.get(v,v)) for v in cmd]
        subprocess.run(cmd,cwd=app,check=True)

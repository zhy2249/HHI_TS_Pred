"""Validate sealed observers against their exact Git sources, including after later syntax work."""
from hashlib import sha256
from pathlib import Path
import subprocess

from ts_r20_window import ROOT,sha


def original_inputs(files,revision,paths):
    allowed={ROOT/p:p for p in paths}
    for filename,digest in files.items():
        path=Path(filename)
        if path in allowed:
            data=subprocess.check_output(['git','show',revision+':'+allowed[path]],cwd=ROOT)
            if sha256(data).hexdigest()!=digest:raise ValueError('unexpected archived source '+filename)
        elif sha(path)!=digest:raise ValueError('changed observer input '+filename)

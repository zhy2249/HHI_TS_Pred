"""Pack only the submission tools, frozen CTC configs and verified variant binaries."""
import os
import tarfile
import tempfile
from pathlib import Path

import settings
from panel import APPS, CFG_FILES, MODES, PANEL_REVISION, SOURCE, digest, read_json, verify_programs


def package(output):
    inputs = [(settings.HERE / f, f) for f in (
        "README.md", "settings.py", "panel.py", "submit.py", "pss.py", "submit_all.sh",
        "status.sh", "check_all.sh", *(f"submit_group_{i}.sh" for i in range(1, 5)),
        *(f"submit_{name}.sh" for name in MODES))]
    root = settings.PROGRAMS.resolve()
    shared = read_json(root / "build.json")
    for f in CFG_FILES:
        if digest(root / "ctc" / f) != shared["cfg_sha256"][f]:
            raise ValueError(f"damaged CTC configuration: {f}")
    if read_json(root / "ctc/manifest.json") != shared["cfg_sha256"]:
        raise ValueError("CTC manifest differs from build")
    files = ["build.json", "ctc/manifest.json", *(f"ctc/{f}" for f in CFG_FILES)]
    for name in MODES:
        verify_programs(root, name)
        files.extend(f"{name}/{f}" for f in (*APPS, "manifest.json"))
    inputs.extend((root / f, "programs/" + f) for f in files)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        new = Path(tmp) / output.name
        with tarfile.open(new, mode="w:gz", compresslevel=1, dereference=True) as archive:
            for path, member in inputs:
                archive.add(path, "bugfix20/" + member, recursive=False)
        os.replace(new, output)
    print(f"{output}\nSHA256 {digest(output)}", flush=True)


if __name__ == "__main__":
    package(settings.HERE / "dist" / f"bugfix20-{PANEL_REVISION}-{SOURCE[:8]}-server.tar.gz")

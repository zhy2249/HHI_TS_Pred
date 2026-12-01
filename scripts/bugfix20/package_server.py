"""Export the program tree and the named run directory for the HHI server."""
import shutil
import tempfile
from pathlib import Path

import settings
from panel import APPS, CFG_FILES, MODES, digest, lock, read_json, verify_programs
from pss import SITE_FILES, check_template_cfg, require_template

PROJECT = Path("zhy_HHI/HHI")
ENTRY = "run_bugfix20_LB_CE.sh"


def checksums(directory):
    lines = ["# bugfix20 server directory v1\n"]
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"unexpected link in delivery directory: {path}")
        # A local status check can create bytecode beside the delivery scripts.
        if path.parent.name == "__pycache__" and path.suffix == ".pyc":
            continue
        if path.is_file() and path != directory / "SHA256SUMS":
            lines.append(f"{digest(path)}  {path.relative_to(directory).as_posix()}\n")
    return "".join(lines)


def copy_file(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    if destination.suffix == ".sh":
        destination.chmod(0o755)


def copy_release(stage):
    project = stage / PROJECT
    scripts = project / "scripts"
    helpers = (
        "README.md", "settings.py", "panel.py", "submit.py", "pss.py", "build.py", "build_all.sh",
        "package_server.py", "pack_server.sh", "submit_all.sh", *(f"build_group_{i}.sh" for i in range(1, 5)),
        "status.sh", "check_all.sh", *(f"submit_group_{i}.sh" for i in range(1, 5)),
        *(f"submit_{name}.sh" for name in MODES))
    root = settings.PROGRAMS.resolve()
    missing = [name for name in MODES if not (root / name / "manifest.json").is_file()]
    if missing:
        raise ValueError(f"build_all.sh must finish before export; missing methods: {', '.join(missing)}")

    copy_file(settings.HERE.parent / ENTRY, scripts / ENTRY)
    for name in helpers:
        copy_file(settings.HERE / name, scripts / "bugfix20" / name)

    programs = project / "bin" / settings.EXPERIMENT_NAME
    files = ["build.json", "ctc/manifest.json", *(f"ctc/{f}" for f in CFG_FILES)]
    for name in MODES:
        files.extend(f"{name}/{f}" for f in (*APPS, "manifest.json"))
    for rel in files:
        copy_file(root / rel, programs / rel)

    shared = read_json(programs / "build.json")
    for f in CFG_FILES:
        if digest(programs / "ctc" / f) != shared["cfg_sha256"][f]:
            raise ValueError(f"damaged CTC configuration: {f}")
    if read_json(programs / "ctc/manifest.json") != shared["cfg_sha256"]:
        raise ValueError("CTC manifest differs from build")
    for name in MODES:
        verify_programs(programs, name)
    site = scripts / "test_europe_5x"
    site.mkdir()
    if any((settings.TEMPLATE / f).is_file() for f in SITE_FILES):
        require_template(settings.TEMPLATE)
        check_template_cfg(settings.TEMPLATE, programs / "ctc")
        for rel in SITE_FILES:
            copy_file(settings.TEMPLATE / rel, site / rel)
        (site / "Simulator").chmod(0o755)
        for rel in CFG_FILES:
            copy_file(programs / "ctc" / rel, site / "LBeu2/cfg" / rel)
    (stage / "zhy" / settings.EXPERIMENT_NAME).mkdir(parents=True)
    (stage / "SHA256SUMS").write_text(checksums(stage), encoding="utf-8")


def package(output):
    previous = output.with_name("." + output.name + ".previous")
    with lock(output.parent / ".pack_server.lock"):
        for existing in (output, previous):
            if existing.is_symlink():
                raise ValueError(f"expected a delivery directory, found a link: {existing}")
            if existing.exists():
                manifest = existing / "SHA256SUMS"
                run_root = existing / "zhy" / settings.EXPERIMENT_NAME
                if ((run_root.is_dir() and any(run_root.iterdir())) or not manifest.is_file()
                        or checksums(existing) != manifest.read_text(encoding="utf-8")):
                    raise ValueError(f"existing delivery contains local changes; move it aside before exporting: {existing}")
        if previous.exists() and not output.exists():
            previous.rename(output)  # A previous run stopped between the two renames.
        with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
            stage = Path(tmp) / output.name
            stage.mkdir()
            copy_release(stage)
            # Remove backups via the scratch directory so recovery never sees a half-deleted tree.
            if previous.exists():
                previous.rename(Path(tmp) / "superseded")
            if output.exists():
                output.rename(previous)
            try:
                stage.rename(output)
            except BaseException:
                if previous.exists():
                    previous.rename(output)
                raise
            if previous.exists():
                previous.rename(Path(tmp) / "retired")
    print(f"Server directory: {output}\nEntry: {PROJECT / 'scripts' / ENTRY}", flush=True)
    if not (output / PROJECT / "scripts/test_europe_5x/Simulator").is_file():
        print("Place the site's test_europe_5x template in zhy_HHI/HHI/scripts/ before submitting.")


if __name__ == "__main__":
    package(settings.HERE / "dist" / settings.EXPERIMENT_NAME)

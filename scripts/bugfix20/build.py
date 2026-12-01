"""Build separately identifiable binaries from a pinned, private copy of the codec."""
import hashlib
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import settings
from panel import (APPS, CFG_FILES, MODES, PANEL_REVISION, SOURCE, clean_env, digest, lock, macro,
                   probe, read_json, verify_programs, write_json)

CONFIG = ("-DCMAKE_BUILD_TYPE=Release", "-DNX2_TOPLEVEL_OUTPUT_DIRS=ON")
HEADER = "source/Lib/CommonLib/TypeDef.h"


def git(*args):
    return subprocess.check_output(["git", "-C", str(settings.REPOSITORY), *args])


def variant_header(original, name):
    key, value = macro(name)
    pattern = rf"^(#define[ \t]+{key}[ \t]+)0([ \t]*)$"
    changed, count = re.subn(pattern, rf"\g<1>{value}\2", original, flags=re.M)
    if count != 1:
        raise ValueError(f"{name}: expected exactly one zero default for {key}")
    return changed


def build(names):
    names = tuple(names)
    for name in names:
        if name not in MODES:
            raise ValueError(f"{name} is outside panel {PANEL_REVISION}")
    print(f"bugfix20 {PANEL_REVISION} build: {', '.join(names)}", flush=True)
    if settings.BUILD_JOBS < 1:
        raise ValueError("BUILD_JOBS must be positive")
    env = clean_env()
    # Configure a comparable Release build, even from a shell with custom flags.
    for k in ("CFLAGS", "CXXFLAGS", "CPPFLAGS", "LDFLAGS", "CMAKE_GENERATOR", "CMAKE_TOOLCHAIN_FILE"):
        env.pop(k, None)
    versions = {}
    for var, name in (("CC", "cc"), ("CXX", "c++")):
        exe = shutil.which(env.get(var, name))
        if not exe:
            raise ValueError(f"missing compiler {var}")
        env[var] = exe
        versions[var] = [str(Path(exe).resolve()), subprocess.check_output([exe, "--version"]).decode().splitlines()[0]]
    versions["cmake"] = subprocess.check_output(["cmake", "--version"]).decode().splitlines()[0]
    versions["platform"] = [platform.system(), platform.machine(), platform.libc_ver()]
    flags = list(CONFIG)
    if shutil.which("ccache"):
        flags += ["-DCMAKE_C_COMPILER_LAUNCHER=ccache", "-DCMAKE_CXX_COMPILER_LAUNCHER=ccache"]
    fingerprint = hashlib.sha256(repr((SOURCE, versions, flags)).encode()).hexdigest()
    cache = settings.BUILD_CACHE.resolve() / fingerprint[:16]
    root = settings.PROGRAMS.resolve()
    root.mkdir(parents=True, exist_ok=True)
    with lock(root / ".build.lock"), lock(cache / ".lock"):
        src = cache / "src"
        if not src.exists():
            with tempfile.TemporaryDirectory(dir=cache) as tmp:
                stage = Path(tmp) / "src"
                stage.mkdir()
                archive = Path(tmp) / "source.tar"
                git("archive", "-o", str(archive), SOURCE, "CMakeLists.txt", "source", "thirdparty",
                    "cmake", "models", "scripts/*.cpp", "scripts/*.h")
                subprocess.run(["tar", "-xf", str(archive), "-C", str(stage)], check=True)
                stage.rename(src)
        template = git("show", f"{SOURCE}:{HEADER}").decode()
        if not (root / "ctc").exists():
            with tempfile.TemporaryDirectory(dir=root) as tmp:
                cfg = Path(tmp) / "ctc"
                for rel in CFG_FILES:
                    path = cfg / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(git("show", f"{SOURCE}:cfg/{rel}"))
                write_json(cfg / "manifest.json", {f: digest(cfg / f) for f in CFG_FILES})
                cfg.rename(root / "ctc")
        cfg_hashes = {f: hashlib.sha256(git("show", f"{SOURCE}:cfg/{f}")).hexdigest() for f in CFG_FILES}
        if read_json(root / "ctc/manifest.json") != cfg_hashes or any(
                digest(root / "ctc" / f) != v for f, v in cfg_hashes.items()):
            raise ValueError("packaged CTC files differ from the pinned source")
        common = dict(source=SOURCE, build_id=fingerprint, flags=flags, cfg_sha256=cfg_hashes)
        if (root / "build.json").exists() and read_json(root / "build.json") != common:
            raise ValueError(f"{root}: a different toolchain/configuration is present; choose a new PROGRAMS")
        write_json(root / "build.json", common)
        build_dir = cache / "cmake"
        for name in names:
            dest = root / name
            if dest.exists():
                record = verify_programs(root, name)
                if record["build_id"] != fingerprint or record["cfg_sha256"] != cfg_hashes:
                    raise ValueError(f"{dest}: build fingerprint differs; use a new PROGRAMS directory")
                print(f"{name}: verified, skipping", flush=True)
                continue
            header = variant_header(template, name)
            (src / HEADER).write_text(header)
            print(f"{name}: Release -j{settings.BUILD_JOBS}, log {cache / (name + '.log')}", flush=True)
            with (cache / (name + ".log")).open("w") as log:
                subprocess.run(["cmake", "-S", str(src), "-B", str(build_dir), *flags],
                               stdout=log, stderr=subprocess.STDOUT, env=env, check=True)
                subprocess.run(["cmake", "--build", str(build_dir), "--parallel", str(settings.BUILD_JOBS),
                                "--target", *APPS], stdout=log, stderr=subprocess.STDOUT, env=env, check=True)
            with tempfile.TemporaryDirectory(dir=root) as tmp:
                stage = Path(tmp) / name
                stage.mkdir()
                for app in APPS:
                    shutil.copy2(src / "bin/release" / app, stage / app)
                    if app != "parcat":
                        probe(stage / app, MODES[name])
                key, value = macro(name)
                write_json(stage / "manifest.json", dict(source=SOURCE, method=name, mode=MODES[name],
                           macro={key: value}, header_sha256=hashlib.sha256(header.encode()).hexdigest(),
                           flags=flags, toolchain=versions, build_id=fingerprint, cfg_sha256=cfg_hashes,
                           sha256={app: digest(stage / app) for app in APPS}))
                stage.rename(dest)
            print(f"{name}: verified and published", flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        sys.exit("build_all.sh takes no arguments")
    build(MODES)

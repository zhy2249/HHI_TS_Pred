"""Build each method from the files on the server, in a private CMake tree."""
import hashlib
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import settings
from panel import (APPS, CFG_FILES, MODES, PANEL_REVISION, REFERENCE_TREE, SOURCE, clean_env,
                   digest, lock, macro, probe, read_json, verify_programs, write_json)

CONFIG = ("-DCMAKE_BUILD_TYPE=Release", "-DNX2_TOPLEVEL_OUTPUT_DIRS=ON")
HEADER = "source/Lib/CommonLib/TypeDef.h"
GENERATED = {"source/Lib/CommonLib/version.h", "source/Lib/CommonAnalyserLib/version.h"}


def cfg_bytes(path):
    # PSS treats LF and CRLF as the same configuration. Publish one byte representation.
    return path.read_bytes().replace(b"\r\n", b"\n")


def tree_files(directory, ancestors=(), exclude=()):
    target = directory.resolve()
    if target in ancestors:
        raise ValueError(f"recursive directory link in build inputs: {directory}")
    for path in directory.iterdir():
        if path.name in {".git", "__pycache__", "CMakeFiles", "CMakeCache.txt"} or path in exclude:
            continue
        if path.is_dir():
            yield from tree_files(path, (*ancestors, target), exclude)
        elif path.is_file():
            yield path


class LocalSource:
    def __init__(self, root):
        self.root = root.resolve()
        cmake = (self.root / "CMakeLists.txt").read_bytes()
        project = cmake.decode("utf-8")
        self.apps_only = bool(re.search(r"^\s*option\s*\(\s*NX2_BUILD_TS_TESTS\s", project, re.I | re.M))
        self.files = {"CMakeLists.txt": hashlib.sha256(cmake).hexdigest()}
        for rel in CFG_FILES:
            self.files["cfg/" + rel] = hashlib.sha256(cfg_bytes(self.root / "cfg" / rel)).hexdigest()
        paths = []
        for name in ("source", "cmake", "thirdparty", "models"):
            directory = self.root / name
            if name == "models" and not directory.exists():
                continue
            paths.extend(tree_files(directory))
        if not self.apps_only:
            # Older project files can reference EXCLUDE_FROM_ALL test sources even when
            # only codec apps are built. Keep using the supplied CMake project as written.
            for rel in re.findall(r"EXCLUDE_FROM_ALL\s+(scripts/[^\s)]+\.cpp)", project):
                if not (self.root / rel).is_file():
                    raise ValueError(f"missing {self.root / rel} required by this CMakeLists.txt; "
                                     "copy the updated project CMakeLists.txt for an apps-only build")
            scripts = self.root / "scripts"
            if scripts.is_dir():
                helpers = tree_files(scripts, exclude={scripts / "bugfix20", scripts / "test_europe_5x"})
                paths.extend(p for p in helpers if p.suffix in {".cpp", ".h"})
        for path in paths:
            rel = path.relative_to(self.root).as_posix()
            if rel not in GENERATED:
                self.files[rel] = digest(path)
        if HEADER not in self.files:
            raise ValueError(f"missing TS predictor header: {self.root / HEADER}")
        checksum = hashlib.sha256()
        for rel, value in sorted(self.files.items()):
            checksum.update(rel.encode() + b"\0" + bytes.fromhex(value))
        self.sha256 = checksum.hexdigest()
        self.identity = SOURCE if self.sha256 == REFERENCE_TREE else "sha256:" + self.sha256

    def snapshot(self, destination):
        for rel, expected in self.files.items():
            copied = destination / rel
            copied.parent.mkdir(parents=True, exist_ok=True)
            if rel.startswith("cfg/"):
                copied.write_bytes(cfg_bytes(self.root / rel))
            else:
                shutil.copyfile(self.root / rel, copied)
            if digest(copied) != expected:
                raise ValueError(f"source changed during copy: {self.root / rel}; rerun the entry")
        shutil.copyfile(destination / HEADER, destination / ".bugfix20-base-TypeDef.h")


def variant_header(original, name):
    key, value = macro(name)
    pattern = (r"^([ \t]*#[ \t]*define[ \t]+(JVET_BJUT_TS_(?:FIXED_(?:PREDICTOR|NOPRED|GRADIENT|DIRECTIONAL)|"
               r"CONDITIONAL_MODE|R\d+_MODE|RATE_MODE|R10_CACHE|R7_SHADOW|RATE_SHADOW|"
               r"R15_ANALYSIS|R15_STATS|PRED_ANALYSIS))[ \t]+)\d+(?=[ \t]*(?://|/\*|\r?$))")
    seen = []

    def replace(match):
        field = match[2]
        seen.append(field)
        if field == "JVET_BJUT_TS_FIXED_PREDICTOR":
            return match[1] + "1"
        selected = field == key or (field == "JVET_BJUT_TS_RATE_MODE" and key == "JVET_BJUT_TS_R7_MODE")
        return match[1] + str(value if selected else 0)

    header = re.sub(pattern, replace, original, flags=re.M)
    for required in (key, "JVET_BJUT_TS_FIXED_PREDICTOR"):
        if seen.count(required) != 1:
            raise ValueError(f"{name}: expected one numeric default for {required} in {HEADER}")
    return header


def build(names, source=None):
    names = tuple(names)
    for name in names:
        if name not in MODES:
            raise ValueError(f"{name} is outside panel {PANEL_REVISION}")
    print(f"bugfix20 {PANEL_REVISION} build: {', '.join(names)}", flush=True)
    if settings.BUILD_JOBS < 1:
        raise ValueError("BUILD_JOBS must be positive")
    if source is None:
        source = LocalSource(settings.REPOSITORY)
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
    if source.apps_only:
        flags.append("-DNX2_BUILD_TS_TESTS=OFF")
    if shutil.which("ccache"):
        flags += ["-DCMAKE_C_COMPILER_LAUNCHER=ccache", "-DCMAKE_CXX_COMPILER_LAUNCHER=ccache"]
    fingerprint = hashlib.sha256(repr((source.identity, versions, flags)).encode()).hexdigest()
    cache = settings.BUILD_CACHE.resolve() / ("local-" + fingerprint[:16])
    root = settings.PROGRAMS.resolve()
    root.mkdir(parents=True, exist_ok=True)
    with lock(root / ".build.lock"), lock(cache / ".lock"):
        cfg_hashes = {f: source.files["cfg/" + f] for f in CFG_FILES}
        common = dict(source=source.identity, build_id=fingerprint, flags=flags, cfg_sha256=cfg_hashes)
        if (root / "build.json").exists():
            previous = read_json(root / "build.json")
            if (any(previous.get(k) != v for k, v in common.items())
                    or previous.get("source_tree_sha256", source.sha256) != source.sha256):
                raise ValueError(f"{root}: different source/toolchain/configuration; use a new experiment directory")
        src = cache / "src"
        if not src.exists():
            with tempfile.TemporaryDirectory(dir=cache) as tmp:
                stage = Path(tmp) / "src"
                stage.mkdir()
                source.snapshot(stage)
                stage.rename(src)
        base_header = src / ".bugfix20-base-TypeDef.h"
        if digest(base_header) != source.files[HEADER]:
            raise ValueError(f"damaged base header in build cache: {base_header}")
        template = base_header.read_text(encoding="utf-8")
        if not (root / "ctc").exists():
            with tempfile.TemporaryDirectory(dir=root) as tmp:
                cfg = Path(tmp) / "ctc"
                for rel in CFG_FILES:
                    path = cfg / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src / "cfg" / rel, path)
                write_json(cfg / "manifest.json", cfg_hashes)
                cfg.rename(root / "ctc")
        if read_json(root / "ctc/manifest.json") != cfg_hashes or any(
                digest(root / "ctc" / f) != v for f, v in cfg_hashes.items()):
            raise ValueError("packaged CTC files differ from the local source snapshot")
        write_json(root / "build.json", dict(common, source_tree_sha256=source.sha256))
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
            (src / HEADER).write_text(header, encoding="utf-8")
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
                write_json(stage / "manifest.json", dict(source=source.identity, source_tree_sha256=source.sha256,
                           method=name, mode=MODES[name],
                           macro={key: value}, header_sha256=hashlib.sha256(header.encode()).hexdigest(),
                           flags=flags, toolchain=versions, build_id=fingerprint, cfg_sha256=cfg_hashes,
                           sha256={app: digest(stage / app) for app in APPS}))
                stage.rename(dest)
            print(f"{name}: verified and published", flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        sys.exit("build_all.sh takes no arguments")
    build(MODES)

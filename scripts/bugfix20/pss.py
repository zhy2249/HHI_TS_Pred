"""Prepare the site's native LB job scripts inside a fresh experiment directory."""
import hashlib
import os
import re
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path

from panel import (APPS, BASE_CFG, CFG_FILES, POINTS, SEQUENCES, clean_env, digest,
                   result_points, tag, write_json)

SITE_FILES = ("Simulator", "pss_reset.sh", "pss_clear.sh", "xbench.cfg", "Update2.txt",
              "LBeu2/ConfigLB.ini", "blankChart/AJ2017_2.csv")
ASSIGN = re.compile(r'^(\s*[\w]+\s*=\s*)(?:"([^"]*)"|\[([^\]]*)\]|([^#]*?))(\s*(?:#.*)?)$')
SECTION = re.compile(r"^\s*(#\s*)?\[(\w+)\]\s*(?:#.*)?$")
GLOBAL = {"Main", "Update", "Global", "Cmds"}


def require_template(site):
    missing = [rel for rel in SITE_FILES if not (site / rel).is_file() or not (site / rel).stat().st_size]
    if missing:
        raise ValueError(f"incomplete PSS template at {site}: {', '.join(missing)}")


def runtime_configs(site, programs, legacy_hashes, previous=None):
    """Use the lane's configuration. Old prebuilt bundles can fill template placeholders."""
    configs = {}
    for rel in CFG_FILES:
        if previous and rel == BASE_CFG and previous[rel] is None:
            continue  # A pending job already points to the shared lane file.
        path = site / "LBeu2/cfg" / rel
        if path.is_file() and path.stat().st_size:
            data = path.read_bytes()
        elif legacy_hashes and (programs / "ctc" / rel).is_file():
            path = programs / "ctc" / rel
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != legacy_hashes[rel]:
                raise ValueError(f"damaged legacy runtime configuration: {path}")
        else:
            continue
        # Preserve byte-identical old plans. For new jobs PSS accepts both line endings.
        if previous and hashlib.sha256(data).hexdigest() == previous[rel]:
            configs[rel] = data
        else:
            configs[rel] = data.replace(b"\r\n", b"\n")
    return configs


def native_path(path):
    p = str(path.resolve())
    if not re.fullmatch(r"[\w./+\-]+", p):
        raise ValueError(f"PSS emits unquoted shell paths; choose a shared path without spaces/shell characters: {p}")
    return p


def value(match):
    return next(v for v in match.groups()[1:4] if v is not None).strip()


def global_fields(text):
    """PSS permits either [value], quoted or bare values, with trailing comments."""
    items = {}
    section = None
    for line in text.splitlines():
        h = SECTION.match(line)
        if h and not h[1]:
            section = h[2]
        m = ASSIGN.match(line)
        if m and section in GLOBAL:
            k = (section, m[1].split("=")[0].strip())
            if k in items:
                raise ValueError(f"duplicate setting {k}")
            items[k] = value(m)
    return items


def edit(text, changes):
    seen = set()
    section = None
    out = []
    for line in text.splitlines():
        h = SECTION.match(line)
        if h and not h[1]:
            section = h[2]
        m = ASSIGN.match(line)
        if m:
            k = (section, m[1].split("=")[0].strip())
            if k in changes:
                seen.add(k)
                v = changes[k]
                left, right = ('"', '"') if m[2] is not None else ("[", "]") if m[3] is not None else ("", "")
                line = m[1] + left + v + right + m[5]
        out.append(line)
    if changes.keys() - seen:
        raise ValueError(f"settings absent from server template: {changes.keys() - seen}")
    return "\n".join(out) + "\n"


def split_ini(text):
    # CE sections can be commented out in a template currently running Class B.
    lines = text.splitlines()
    sections = {}
    start = len(lines)
    name, commented = None, False
    for i, line in enumerate(lines):
        h = SECTION.match(line)
        if h:
            name, commented = h[2], bool(h[1])
            if name not in GLOBAL:
                start = min(start, i)
            if name in SEQUENCES:
                if name in sections:
                    raise ValueError(f"duplicate sequence section {name}")
                sections[name] = {}
            continue
        if name not in SEQUENCES:
            continue
        raw = line.strip()
        if commented:
            if not raw.startswith("#"):
                continue
            raw = raw[1:].lstrip()
        m = ASSIGN.match(raw)
        if m:
            key = m[1].split("=")[0].strip()
            if key in sections[name] or key not in ("cfg", "mem", "framecount"):
                raise ValueError(f"{name}: unsupported or duplicate sequence override {key}")
            sections[name][key] = value(m)
    tail = []
    for name, frames in SEQUENCES.items():
        v = sections.get(name, {})
        if (v.get("cfg") != f"-c cfg/{BASE_CFG}" or int(v.get("framecount", 0)) != frames
                or int(v.get("mem", 0)) <= 0):
            raise ValueError(f"{name}: incomplete/conflicting LB half-frame section in LBeu2/ConfigLB.ini")
        tail += [f"[{name}]", f'cfg="{v["cfg"]}"', f"framecount={frames}", f'mem={v["mem"]}', ""]
    return "\n".join(lines[:start]), "\n".join(tail)


def render(site, programs, name, inputs):
    header, sequences = split_ini((site / "LBeu2/ConfigLB.ini").read_text())
    override = (site / "Update2.txt").read_text()
    data = global_fields(override)
    source = Path(inputs or data["Main", "sourcedir"])
    if not source.is_absolute() or not source.is_dir():
        raise ValueError(f"shared YUV input directory unavailable: {source}")
    source = Path(native_path(source))
    common = {("Main", "sourcedir"): str(source) + "/", ("Main", "ctc2017"): "../AJ2017_2.csv",
              ("Main", "encoderRuns"): "1", ("Main", "decoderRuns"): "10",
              ("Global", "qps"): "22 27 32 37", ("Global", "QPIncrementFrame"): "-1 -1 -1 -1",
              ("Main", "enableFrameRdOutput"): "false", ("Main", "enableParcatDecOutput"): "false"}
    for app in APPS:
        key = {"EncoderApp": "encoder", "DecoderApp": "decoder", "parcat": "parcat"}[app]
        original = data["Cmds", key]
        parts = original.split(None, 1)
        if not parts or (key != "parcat" and len(parts) != 2):
            raise ValueError(f"invalid PSS command for {key}")
        common["Cmds", key] = " ".join([native_path(programs / name / app)] + parts[1:])
    # Keep the native command tail, fix just the binary paths in BOTH layers.
    ini = edit(header, {**common, ("Update", "Update"): "../Update2.txt"}) + sequences + "\n"
    override = edit(override, common)
    if any(m[2] not in ("Main", "Cmds", "Global") for line in override.splitlines()
           for m in [SECTION.match(line)] if m and not m[1]):
        raise ValueError("unexpected override section")
    xbench = (site / "xbench.cfg").read_text()
    xbench, count = re.subn(r"(?ms)^\[BenchList\][^\n]*\n.*?(?=^\[\w+\])",
                            f"[BenchList]\n{tag(name)}=[LBeu2]\n\n", xbench, count=1)
    if not count:
        raise ValueError("missing BenchList in xbench.cfg")
    return ini, override, xbench, source


def inputs_for(configs, source, site):
    result = {}
    for seq, frames in SEQUENCES.items():
        rel = f"per-sequence/{seq}.cfg"
        if not configs.get(rel):
            raise ValueError(f"PSS needs sequence metadata to generate jobs: missing or empty {site / 'LBeu2/cfg' / rel}")
        lines = configs[rel].decode().splitlines()
        kv = {a.strip(): b.partition("#")[0].strip() for line in lines if ":" in line and not line.lstrip().startswith("#")
              for a, b in [line.split(":", 1)]}
        if (kv["FramesToBeEncoded"] != str(frames * 2) or kv["FrameSkip"] != "0"
                or kv["InputBitDepth"] != "8" or kv["InputChromaFormat"] != "420"):
            raise ValueError(f"unexpected CE input format or full frame count for {seq}")
        p = source / kv["InputFile"]
        if p.parent != source or not p.is_file() or not os.access(p, os.R_OK):
            raise ValueError(f"missing input {p}")
        size = p.stat().st_size
        if size < frames * int(kv["SourceWidth"]) * int(kv["SourceHeight"]) * 3 // 2:
            raise ValueError(f"input shorter than {frames} frames: {p}")
        result[seq] = dict(path=str(p), resolved=str(p.resolve()), bytes=size, mtime_ns=p.stat().st_mtime_ns)
    return result


def validate_jobs(run, name, inputs, program_dir):
    """Validate the effective commands AFTER Simulator has applied every override."""
    lane = run / "LBeu2"
    jobs = {}
    point = None
    for line in (lane / "jobs.txt").read_text().splitlines():
        h = re.fullmatch(r"\[(\w+)_00000\]", line.strip())
        if line.strip().startswith("["):
            if not h or h[1] in jobs:
                raise ValueError(f"unexpected or duplicate native job {line}")
            point = h[1]
            jobs[point] = {}
        m = ASSIGN.match(line)
        if m and point:
            field = m[1].split("=")[0].strip()
            if field in jobs[point]:
                raise ValueError(f"{point}: duplicate native field {field}")
            jobs[point][field] = value(m)
    if set(jobs) != POINTS:
        raise ValueError(f"{name}: generated {len(jobs)} jobs, expected exactly 28 CE points")
    plan = {}
    for point in jobs:
        seq, qp = point.rsplit("_Q", 1)
        stem = f"{seq}_{qp}"
        enc = [native_path(program_dir / "EncoderApp"), "-c", f"cfg/{BASE_CFG}", "-c", f"cfg/per-sequence/{seq}.cfg",
               "-i", inputs[seq]["path"], "-f", str(SEQUENCES[seq]), "-q", qp, "-b", stem + ".bin",
               "-o", "/dev/null", "--PrintHexPSNR=1", "--SEIDecodedPictureHash=1", ">", stem + ".log"]
        dec = [native_path(program_dir / "DecoderApp"), "-b", stem + ".bin", ">>", stem + ".log"]
        if shlex.split(jobs[point]["Enccmd"]) != enc or shlex.split(jobs[point]["Deccmd"]) != dec:
            raise ValueError(f"{name}/{point}: effective encoder/decoder command differs from frozen CE protocol")
        file = run / "slurm_script" / f"xbench.cfg.{tag(name)}.{point}.sh"
        content = file.read_text()
        jobname = re.findall(r"^#SBATCH\s+--job-name=(\S+)\s*$", content, re.M)
        if (len(jobname) != 1 or not jobname[0].startswith(f"{tag(name)}.{point}[")
                or not jobname[0].endswith("@" + str(run / "xbench.cfg"))):
            raise ValueError(f"{file}: unrecognised native job name")
        shell_lines = [line.strip() for line in content.splitlines()
                       if line.strip() and not line.lstrip().startswith("#")]
        runners = [shlex.split(line, comments=True) for line in shell_lines if line.startswith("srun ")]
        if (len(runners) != 1 or "--chdir=LBeu2" not in runners[0]
                or runners[0][-3:] != [str(run / "Simulator"), "-p", "$TASK_PARAM"]
                or any(re.search(r"\bTS_\w+=", line) for line in shell_lines)):
            raise ValueError(f"{file}: unexpected single-lane PSS launch or TS environment override")
        plan[point] = dict(file=str(file.relative_to(run)), job=jobname[0], sha256=digest(file))
    if len(list((run / "slurm_script").glob("*.sh"))) != len(POINTS):
        raise ValueError("unexpected additional Slurm scripts")
    return plan


def native_prepare(run, site, configs, texts, name, inputs, program_dir, identity):
    ini, override, xbench, _ = texts
    run.mkdir()  # exclusive creation; a foreign directory is never reset
    lane = run / "LBeu2"
    write_json(run / ".bugfix20-owner.json", identity)
    lane.mkdir()
    for f in ("Simulator", "pss_clear.sh", "pss_reset.sh"):
        shutil.copyfile(site / f, run / f)
    (run / "Simulator").chmod(0o755)
    for f, data in configs.items():
        dest = lane / "cfg" / f
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    if BASE_CFG not in configs:
        # Simulator only puts this -c argument into the job. EncoderApp opens it on the node.
        (lane / "cfg" / BASE_CFG).symlink_to(identity["deferred_base_cfg"])
    chart = run / "AJ2017_2.csv"
    shutil.copyfile(site / "blankChart" / chart.name, chart)
    (lane / "ConfigLB.ini").write_text(ini)
    (run / "Update2.txt").write_text(override)
    (run / "xbench.cfg").write_text(xbench)
    with (run / "prepare.txt").open("wb") as log:
        subprocess.run(["bash", "./pss_reset.sh"], cwd=run, env=clean_env(), stdin=subprocess.DEVNULL,
                       stdout=log, stderr=subprocess.STDOUT, check=True)
        if result_points(chart):
            raise ValueError(f"{chart}: reset did not clear prior results")
        # Simulator -c normally submits immediately. Spool its files without access to Slurm.
        with tempfile.TemporaryDirectory(dir=run) as tmp:
            for cmd, body in (("sbatch", "exit 0"), ("squeue", "exit 0"),
                              ("srun", "exit 91"), ("scancel", "exit 92")):
                path = Path(tmp) / cmd
                path.write_text("#!/bin/sh\n" + body + "\n")
                path.chmod(0o755)
            env = clean_env()
            env["PATH"] = tmp + os.pathsep + env["PATH"]
            subprocess.run(["./Simulator", "-c", "xbench.cfg"], cwd=run, env=env, stdin=subprocess.DEVNULL,
                           stdout=log, stderr=subprocess.STDOUT, timeout=180, check=True)
    # Create these explicitly; even Slurm's first stdout must have a destination.
    for directory in ("slurm_out", "slurm_err"):
        (run / directory).mkdir(exist_ok=True)
    return validate_jobs(run, name, inputs, program_dir)

"""Zero-argument panel entry points for the HHI PSS/Slurm submission host."""
import csv
import getpass
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import settings
from panel import (ANCHOR, BASE_CFG, MODES, PANEL_REVISION, POINTS, clean_env, digest, lock,
                   read_json, result_points, verify_programs, write_json)
from pss import SITE_FILES, inputs_for, native_path, native_prepare, render, require_template, runtime_configs, validate_jobs


def inside(path, parent):
    return path == parent or parent in path.parents


def layout():
    site, root, programs = (p.resolve() for p in (settings.TEMPLATE, settings.RUNS, settings.PROGRAMS))
    for other in (site, programs):
        if inside(root, other) or inside(other, root):
            raise ValueError(f"RUNS must be independent of template and programs: {root}, {other}")
    return site, root, programs


def prepare(name):
    site, root, programs = layout()
    run = root / name
    native_path(run)
    record = verify_programs(programs, name)
    require_template(site)
    if run.is_symlink():
        raise ValueError(f"unexpected symlink {run}")
    state = run / "plan.json"
    owner = run / ".bugfix20-owner.json"
    plan = read_json(state) if state.is_file() else None
    previous = plan["identity"] if plan else {}
    if not plan and owner.is_file():
        previous = read_json(owner)
    configs = runtime_configs(site, programs, record.get("cfg_sha256"), previous.get("cfg"))
    hashes = {f: hashlib.sha256(data).hexdigest() for f, data in configs.items()}
    texts = render(site, programs, name, settings.INPUTS)
    inputs = inputs_for(configs, texts[3], site)
    identity = dict(protocol="bugfix20-lbce-v1", build_id=record["build_id"], method=name, mode=MODES[name], source=record["source"], anchor_sha256=ANCHOR, lane="LBeu2",
                    run=str(run), program_dir=str(programs / name), inputs=inputs, programs=record["sha256"],
                    cfg=hashes, site={f: digest(site / f) for f in SITE_FILES})
    if BASE_CFG not in configs:
        identity["cfg"][BASE_CFG] = None
        identity["deferred_base_cfg"] = str(site / "LBeu2/cfg" / BASE_CFG)
        if not plan:
            print(f"{name}: EncoderApp will read {identity['deferred_base_cfg']} when the job runs", flush=True)
    if plan:
        if plan["identity"] != identity:
            raise ValueError(f"{name}: changed program/template/input identity; use a new RUNS directory")
        return run, plan
    if run.exists():
        if previous != identity or (run / "receipts.json").exists():
            raise ValueError(f"existing unrecognised/incompatible directory, refusing reset: {run}")
        backup = Path(tempfile.mkdtemp(prefix=f".incomplete-{name}-", dir=root)) / name
        run.rename(backup)
        print(f"{name}: preserved interrupted preparation in {backup}", flush=True)
    # A fresh run path is required because native Slurm files embed absolute paths.
    jobs = native_prepare(run, site, configs, texts, name, inputs, programs / name, identity)
    immutable = ("Simulator", "xbench.cfg", "Update2.txt") + tuple(f"LBeu2/cfg/{f}" for f in configs)
    plan = dict(identity=identity, jobs=jobs, order=list(jobs),
                runtime_sha256={f: digest(run / f) for f in immutable})
    write_json(state, plan)
    return run, plan


def queue_names():
    p = subprocess.run(["squeue", "-h", "-u", getpass.getuser(), "-o", "%i|%j"], env=clean_env(), check=True,
                       stdout=subprocess.PIPE, text=True, timeout=60)
    jobs = {}
    for line in p.stdout.splitlines():
        job_id, sep, name = line.strip().partition("|")
        if sep and name:
            jobs.setdefault(name, set()).add(job_id.split("_", 1)[0])
    return jobs


def verify_plan(run, plan):
    for f, h in plan["runtime_sha256"].items():
        if digest(run / f) != h:
            raise ValueError(f"prepared runtime file changed: {run / f}")
    spec = plan["identity"]
    if "deferred_base_cfg" in spec:
        link = run / "LBeu2/cfg" / BASE_CFG
        if not link.is_symlink() or os.readlink(link) != spec["deferred_base_cfg"]:
            raise ValueError(f"prepared encoder configuration link changed: {link}")
    jobs = validate_jobs(run, spec["method"], spec["inputs"], Path(spec["program_dir"]))
    if jobs != plan["jobs"]:
        raise ValueError(f"generated Slurm jobs differ from saved plan: {run}")
    if len(plan["order"]) != len(POINTS) or set(plan["order"]) != POINTS:
        raise ValueError(f"changed submission order/grid: {run}")


def send(run, plan):
    path = run / "receipts.json"
    records = read_json(path) if path.exists() else {}
    passed = result_points(run / "AJ2017_2.csv")
    if passed - records.keys():
        raise ValueError(f"{run}: passing result without a submission record: {sorted(passed - records.keys())}")
    pending = [p for p in plan["order"] if p not in passed and records.get(p, {}).get("state") != "accepted"]
    if not pending:
        return
    verify_plan(run, plan)
    jobs = plan["jobs"]
    queue = queue_names()
    for point in pending:
        job = jobs[point]
        previous = records.get(point, {})
        ids = queue.get(job["job"], set())
        if previous.get("state") == "submitting" and len(ids) == 1:
            job_id = next(iter(ids))
            if not job_id.isdigit():
                raise ValueError(f"unrecognised Slurm ID {ids}")
            records[point] = dict(state="accepted", id=job_id, recovered="squeue", job=job["job"])
            write_json(path, records)
            continue
        if ids or previous.get("state") == "submitting":
            raise ValueError(f"{point}: ambiguous prior submission; verify {job['job']} in squeue/sacct and {path}")
        # Persist intent before invoking Slurm. An interruption can never cause a blind resubmit.
        records[point] = dict(state="submitting", job=job["job"])
        write_json(path, records)
        deadline = time.monotonic() + settings.SUBMIT_LIMIT_WAIT_HOURS * 3600
        while True:
            result = subprocess.run(["sbatch", job["file"]], cwd=run, env=clean_env(), stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, timeout=90)
            output = result.stdout.strip()
            with (run / "submit.log").open("a") as out:
                print(point, result.returncode, output[:4000], file=out, flush=True)
            full = (result.returncode and "Batch job submission failed:" in output and
                    re.search(r"(?:QOS|Assoc)(?:GrpSubmitJobsLimit|MaxSubmitJob\w*Limit)", output, re.I))
            if not full or time.monotonic() >= deadline:
                break
            # Slurm explicitly rejected this attempt due to a submit quota. No job exists.
            records[point]["state"] = "rejected"
            write_json(path, records)
            print(f"{run.name}/{point}: Slurm submission quota full; retrying in 60s", flush=True)
            time.sleep(60)
            records[point]["state"] = "submitting"
            write_json(path, records)
        ids = re.findall(r"(?m)^(?:Submitted batch job (\d+)|(\d+)(?:;[\w.-]+)?)\s*$", output)
        if result.returncode != 0 or len(ids) != 1:
            # Slurm's explicit controller rejection is safe to retry. A lost response is ambiguous.
            if (result.returncode and "Batch job submission failed:" in output
                    and not re.search(r"timeout|timed out|socket|connection", output, re.I)):
                records[point]["state"] = "rejected"
                write_json(path, records)
            raise ValueError(f"unconfirmed sbatch for {run.name}/{point}; see {run / 'submit.log'}")
        job_id = ids[0][0] or ids[0][1]
        if any(v.get("id") == job_id for v in records.values()):
            raise ValueError(f"duplicate Slurm ID {job_id} for {point}; see {path}")
        records[point] = dict(state="accepted", id=job_id, job=job["job"])
        write_json(path, records)


def status(run):
    if not (run / "plan.json").is_file():
        return f"{run.name}: unprepared"
    records = read_json(run / "receipts.json") if (run / "receipts.json").exists() else {}
    passed = result_points(run / "AJ2017_2.csv")
    failed = []
    with (run / "AJ2017_2.csv").open() as source:
        for row in csv.reader(source):
            key = row[0].split(".") if row else []
            if len(key) == 4 and key[-1] == "lb" and f"{key[0]}_{key[1]}" in POINTS:
                if len(row) > 9 and row[9].strip().lower() not in ("", "pass"):
                    failed.append(row[0])
    accepted = sum(v["state"] == "accepted" for v in records.values())
    unclear = [p for p, v in records.items() if v["state"] in ("submitting", "rejected")]
    unmatched = sorted(passed - records.keys())
    return (f"{run.name}: prepared=28 accepted={accepted}/28 result_pass={len(passed)}/28 "
            f"result_errors={','.join(failed) or '-'} submission_to_check={','.join(unclear) or '-'} "
            f"pass_without_record={','.join(unmatched) or '-'}")


def entry(action):
    if action == "status":
        print(f"bugfix20 {PANEL_REVISION}", flush=True)
        print(f"Results: {settings.RUNS}", flush=True)
        for name in MODES:
            print(status(settings.RUNS / name))
        return
    op, sep, which = action.partition("_")
    if not sep or op not in ("build", "submit", "check"):
        raise ValueError(f"unknown entry {action}")
    names = list(MODES)
    if which.startswith("group_") and which[-1:] in ("1", "2", "3", "4"):
        i = int(which[-1]) - 1
        names = names[5*i:5*i+5]
    elif which in MODES:
        names = [which]
    elif which != "all":
        raise ValueError(f"unknown method/group: {which}")
    if op == "build":
        from build import build
        build(names)
        return
    print(f"bugfix20 {PANEL_REVISION} {op}: {', '.join(names)}", flush=True)
    submitting = op == "submit"
    if submitting and any(not shutil.which(x) for x in ("sbatch", "squeue")):
        raise ValueError("squeue/sbatch unavailable; check_all.sh can prepare the jobs without Slurm")
    site, root, programs = layout()
    source = None
    if submitting:
        require_template(site)
        render(site, programs, names[0], settings.INPUTS)
        print(f"Programs: {programs}\nTemplate: {site}\nResults: {root}", flush=True)
        common = read_json(programs / "build.json") if (programs / "build.json").is_file() else {}
        missing = any(not (programs / name / "manifest.json").is_file() for name in names)
        has_sources = ((settings.HERE / "build.py").is_file() and (settings.REPOSITORY / "CMakeLists.txt").is_file()
                       and (settings.REPOSITORY / "source/Lib/CommonLib/TypeDef.h").is_file())
        if missing or has_sources:
            from build import LocalSource, build
            source = LocalSource(settings.REPOSITORY)
            source.manifest_identity(common)
            print(f"Build inputs: {source.root} (SHA256 {source.sha256})", flush=True)
    failures = []
    for name in names:
        try:
            with lock(root / ".locks" / name):
                if submitting and not (programs / name / "manifest.json").is_file():
                    if source is None:
                        raise ValueError("prebuilt program disappeared during submission; rerun the entry")
                    build([name], source=source)
                run, plan = prepare(name)
                if submitting:
                    send(run, plan)
                else:
                    verify_plan(run, plan)
                print(status(run), flush=True)
        except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
            print(f"{name}: {exc}", file=sys.stderr, flush=True)
            failures.append(name)
    if failures:
        raise ValueError("failed methods: " + ", ".join(failures))


if __name__ == "__main__":
    try:
        entry(sys.argv[1])
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))

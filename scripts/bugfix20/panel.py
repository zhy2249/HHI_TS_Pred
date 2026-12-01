"""Fixed bugfix regression panel, shared between build, preflight and submit."""
import contextlib
import csv
import fcntl
import hashlib
import json
import math
import os
import re
import subprocess
import tempfile

SOURCE = "897eb689aedeec6248547b7dc710f56aad30d049"
# SHA256 of this revision's original build inputs plus the eight CTC files.
REFERENCE_TREE = "5cb93c81fcf932f244a84e197552646fb5dcdf7b82e77620d65aa9f0c83acb19"
REFERENCE_CODE_TREE = "f6f79dc0db9fd0f7d8d439a512fec0c60049e77b9d6582393aea6dcb636fb2d3"
PANEL_REVISION = "nonexpert-v2"
ANCHOR = "416731989ceb81ff8c84307ea0f38d2e1967c5f7d6d16f2292b40a19e39bb408"
SEQUENCES = {"BasketballDrill": 250, "BQMall": 300, "PartyScene": 250, "RaceHorsesC": 150,
             "FourPeople": 300, "Johnny": 300, "KristenAndSara": 300}
QPS = (22, 27, 32, 37)
POINTS = {f"{name}_Q{qp}" for name in SEQUENCES for qp in QPS}
APPS = ("EncoderApp", "DecoderApp", "parcat")
BASE_CFG = "encoder_lowdelay_nx2High.cfg"
CFG_FILES = (BASE_CFG,) + tuple(f"per-sequence/{seq}.cfg" for seq in SEQUENCES)

# Non-expert panel v2, five entries per independently launchable group.
# SOURCE also identifies packages built with the original Git-based launcher.
MODES = {
    "R3-1": "r3_risk_guard", "R6-2": "r6_reject_nopred",
    "R3-2": "r3_risk_guard_y", "Fixed-NoPred": "nopred", "R13-1": "r13_keep_hit_uniform",

    "Fixed-Directional": "directional", "R2-2": "r2_risk", "R6-3": "r6_trim_cost",
    "R6-5": "r6_sparse_max", "R13-2": "r13_keep_hit_spatial",

    "R7-1": "rate_raw", "R7-2": "rate_guard", "R8-12": "r8_trim_sparse_max",
    "R9-3": "r9_axis_sparse", "R14-9": "r14_fixed_threequarter",

    "R14-10": "r14_g2_pair2_equal", "R15-2": "r15_g_eq_k2", "R15-3": "r15_g_eq_k3",
    "R15-17": "r15_g_sp_k3", "R15-14": "r15_d_eq_k3",
}


def macro(name):
    if name.startswith("Fixed-"):
        return "JVET_BJUT_TS_FIXED_" + MODES[name].upper(), 1
    family, mode = name.split("-")
    return f"JVET_BJUT_TS_{family}_MODE", int(mode)


def tag(name):
    return "BF20_" + name.replace("-", "_")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def clean_env():
    return {k: v for k, v in os.environ.items() if not k.startswith(("TS_", "JVET_BJUT_TS_"))}


def probe(binary, mode):
    p = subprocess.run([str(binary), "-h"], env=clean_env(), stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=30)
    lines = p.stdout.decode(errors="replace").splitlines()
    for expected in (f"EXPERIMENT: TS_FIXED_PREDICTOR={mode}; syntax=experimental-v1",
                     f"TS predictor default: {mode}; selection: TypeDef.h default"):
        if expected not in lines:
            raise ValueError(f"{binary}: missing compiled identity {expected!r} (exit {p.returncode})")


@contextlib.contextmanager
def lock(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError(f"already in progress: {path}")
        yield


def write_json(path, value):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(value, f, sort_keys=True, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def read_json(path):
    return json.loads(path.read_text())


def verify_programs(root, name):
    directory = root / name
    record = read_json(directory / "manifest.json")
    common = read_json(root / "build.json")
    source = common["source"]
    tree = common.get("source_tree_sha256")
    reference_tree = REFERENCE_TREE if "cfg_sha256" in common else REFERENCE_CODE_TREE
    if source == SOURCE and tree != reference_tree and not (tree is None and "cfg_sha256" in common):
        raise ValueError(f"{directory}: invalid reference source identity")
    if source != SOURCE and (not isinstance(tree, str) or not re.fullmatch(r"[0-9a-f]{64}", tree)
                             or source != "sha256:" + tree or record.get("source_tree_sha256") != tree):
        raise ValueError(f"{directory}: invalid local source identity")
    if (record.get("source_tree_sha256", tree) != tree or record["build_id"] != common["build_id"]
            or record.get("cfg_sha256") != common.get("cfg_sha256") or record["flags"] != common["flags"]):
        raise ValueError(f"{directory}: mixed build manifests")
    key, value = macro(name)
    if (record["source"], record["method"], record["mode"], record["macro"]) != (
            source, name, MODES[name], {key: value}):
        raise ValueError(f"{directory}: wrong source/method/macro")
    for app in APPS:
        binary = directory / app
        if not os.access(binary, os.X_OK) or digest(binary) != record["sha256"][app]:
            raise ValueError(f"{binary}: checksum or executable permission mismatch")
        if app != "parcat":
            probe(binary, MODES[name])
    return record


def result_points(path):
    """Only complete pass rows count. Blank rows in a fresh chart stay pending."""
    passed = set()
    grid = set()
    for row in csv.reader(path.read_text(encoding="utf-8-sig").splitlines()):
        match = re.fullmatch(r"(\w+)\.Q(22|27|32|37)\.(?:ecm|\*)\.lb", row[0].strip() if row else "")
        if not match:
            continue
        seq, qp = match.groups()
        if seq not in SEQUENCES:
            continue
        point = f"{seq}_Q{qp}"
        if point in grid:
            raise ValueError(f"{path}: duplicate {point}")
        grid.add(point)
        if len(row) > 9 and row[9].strip().lower() == "pass":
            if all(math.isfinite(float(x)) and float(x) > 0 for x in row[1:5]):
                passed.add(point)
    if grid != POINTS:
        raise ValueError(f"{path}: incomplete CE grid ({len(grid)}/28)")
    return passed

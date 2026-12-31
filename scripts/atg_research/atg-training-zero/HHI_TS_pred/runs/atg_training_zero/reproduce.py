#!/usr/bin/env python3
"""Reproduce one frozen experiment from local traces, e.g. python3 reproduce.py A 1."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("arm", choices=("A", "B", "AB"))
parser.add_argument("group", choices=("1", "2", "3"))
parser.add_argument("--trainer", type=Path, default=root/"clean/HHI/bin/release/CabacModelTraining")
args = parser.parse_args()
trainer = args.trainer.resolve()
with (root/"traces.csv").open() as csvfile:
    expected = {f'traces/{r["group"]}/{r["key"]}.cmt': r["hash"] for r in csv.DictReader(csvfile)}
with (root/"models.csv").open() as csvfile:
    target = next(r for r in csv.DictReader(csvfile) if r["arm"] == args.arm and r["group"] == args.group)
source = root/"chains"/args.arm/(args.group+".tsv")
with tempfile.TemporaryDirectory(prefix="z1-",dir=root) as scratch:
    work = Path(scratch)
    targetlist = work/"chains"/args.arm/source.name
    targetlist.parent.mkdir(parents=True)
    targetlist.write_bytes(source.read_bytes())
    with zipfile.ZipFile(root/"training-traces.zip") as pack:
        for line in targetlist.read_text().splitlines():
            path = (targetlist.parent/line.split("\t")[-1]).resolve()
            key = str(path.relative_to(work))
            if key not in expected or not key.startswith(f"traces/{args.group}/"):
                raise ValueError(key)
            raw = pack.read(key)
            if hashlib.sha256(raw).hexdigest() != expected[key]:
                raise ValueError("Unexpected trace checksum " + key)
            path.parent.mkdir(exist_ok=True,parents=True)
            path.write_bytes(raw)
    output = work/"candidate.inl"
    subprocess.run([trainer,"fit","--from-zero","--balance-labels","--require-valid","--group",args.group,
                    "--manifest",targetlist,"--out",output],check=True,cwd=work)
    actual = hashlib.sha256(output.read_bytes()).hexdigest()
    if actual != target["isolated_model"]:
        raise ValueError("Unexpected isolated model checksum " + actual)
    print("PASS",args.arm,args.group,actual)

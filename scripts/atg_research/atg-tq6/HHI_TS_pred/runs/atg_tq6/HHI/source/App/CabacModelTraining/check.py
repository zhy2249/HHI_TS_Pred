#!/usr/bin/env python3
"""End-to-end CLI smoke test. Supply two short, independent Current streams."""
import argparse
import pathlib
import subprocess
import tempfile

P = pathlib.Path


def call(cmd, success=True):
    proc = subprocess.run(cmd, text=True, capture_output=True)
    if (proc.returncode == 0) != success:
        raise RuntimeError(f"{cmd}\n{proc.stdout[-600:]}\n{proc.stderr[-600:]}")
    return proc.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=P, required=True, help="directory containing both executables")
    parser.add_argument("--group", type=int, choices=(1, 2, 3), required=True)
    parser.add_argument("--lb", type=P, required=True)
    parser.add_argument("--ra", type=P, required=True)
    args = parser.parse_args()
    train = args.bin.resolve() / "CabacModelTraining"
    collect = args.bin.resolve() / "CabacModelCollect"
    with tempfile.TemporaryDirectory(prefix="cabac-model-test-") as work:
        folder = P(work)
        for name, src in (("lb", args.lb), ("ra", args.ra)):
            call([collect, "-b", src, "-o", folder / f"{name}.cmt"])
        manifest = folder / "train.tsv"
        manifest.write_text("train\tLB\t1\tlb.cmt\ntrain\tRA\t1\tra.cmt\n")
        settings = ["--group", str(args.group), "--manifest", manifest]
        orig, zero, learned = (folder / f"{s}.inl" for s in ("orig", "zero", "learned"))
        call([train, "export", "--out", orig])
        call([train, "fit", *settings, "--passes", "0", "--out", zero])
        if orig.read_bytes() != zero.read_bytes():
            raise RuntimeError("non-identical zero-pass export")
        call([train, "fit", *settings, "--passes", "1", "--max-updates", "64", "--out", learned])
        print(call([train, "evaluate", *settings, "--initial", learned]), end="")
        neutral, cold, repeat = (folder / s for s in ("neutral.inl", "cold.inl", "repeat.inl"))
        call([train, "zero", "--group", str(args.group), "--out", neutral])
        cmd = [train, "fit", "--from-zero", "--balance-labels", *settings]
        call([*cmd, "--passes", "0", "--out", cold])
        if cold.read_bytes() != neutral.read_bytes():
            raise RuntimeError("zero-pass from-zero fit changed neutral weights")
        fitted = folder / "fitted.inl"
        call([*cmd, "--out", fitted])
        manifest.write_text("train\tRA\t1\tra.cmt\ntrain\tLB\t1\tlb.cmt\n")
        call([*cmd, "--initial", learned, "--out", repeat])
        if fitted.read_bytes() != repeat.read_bytes():
            raise RuntimeError("from-zero depends on initial weights or manifest order")
        for flags in (["--min-count", "2"], ["--smooth", "-1"], ["--ridge", "0"], ["--require-valid"]):
            call([*cmd, *flags, "--out", folder / "invalid.inl"], False)
        # A non-matching group, duplicate input, corrupt file, or overwrite must fail.
        call([train, "evaluate", "--group", str(args.group % 3 + 1), "--manifest", manifest], False)
        call([train, "export", "--out", learned], False)
        manifest.write_text("train\tLB\t1\tlb.cmt\ntest\tcopy\t1\tlb.cmt\n")
        call([train, "evaluate", *settings], False)
        manifest.write_text("train\tLB\t1\tlb.cmt\n")
        path = folder / "lb.cmt"
        path.write_bytes(path.read_bytes()[:-1])
        call([train, "evaluate", *settings], False)
    print("PASS")


if __name__ == "__main__":
    main()

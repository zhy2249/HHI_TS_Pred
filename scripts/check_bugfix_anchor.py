#!/usr/bin/env python3
"""Compare the fixed reference and the TS project's default Current on three real prefixes."""

import argparse
import filecmp
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
CASES = (
    ("AI", "intra", "BasketballDrill", "classC/BasketballDrill_832x480_50.yuv", 22, 1),
    ("LB", "lowdelay", "BasketballPass", "classD/BasketballPass_416x240_50.yuv", 27, 5),
    ("RA", "randomaccess", "RaceHorses", "classD/RaceHorses_416x240_30.yuv", 32, 5),
)
FRAME = re.compile(r"^POC\s+(\d+)\b.*?\b([IPB])-SLICE\b")
MD5 = re.compile(r"\[MD5:([0-9a-f]{32},[0-9a-f]{32},[0-9a-f]{32})(,\(OK\))?\]")
RD = re.compile(r"\)\s+(\d+) bits .*?\[xY ([0-9a-f]+) xU ([0-9a-f]+) xV ([0-9a-f]+)\]")


def check_log(log, frames, decoder, ts_project):
    text = log.read_text(errors="replace")
    identity = "EXPERIMENT: TS_FIXED_PREDICTOR=current; syntax=experimental-v1"
    if ts_project:
        if identity not in text or "TS predictor default: current; selection: TypeDef.h default" not in text:
            raise ValueError(f"{log}: expected Current from TypeDef.h")
    elif "EXPERIMENT: TS_FIXED_PREDICTOR=" in text:
        raise ValueError(f"{log}: expected the independent reference build")

    pictures, rd = {}, {}
    for line in text.splitlines():
        if not line.startswith("POC"):
            continue
        frame, checksum = FRAME.search(line), MD5.search(line)
        if not frame or not checksum or (decoder and not checksum[2]):
            raise ValueError(f"{log}: invalid picture or MD5 record: {line}")
        poc = int(frame[1])
        if poc in pictures:
            raise ValueError(f"{log}: duplicate POC {poc}")
        pictures[poc] = (frame[2], checksum[1])
        if not decoder:
            values = RD.search(line)
            if not values:
                raise ValueError(f"{log}: missing picture bits or hexadecimal PSNR for POC {poc}")
            rd[poc] = values.groups()
    if set(pictures) != set(range(frames)):
        raise ValueError(f"{log}: unexpected POCs {sorted(pictures)}")
    return pictures, rd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-bin", type=Path, required=True, help="Directory with the reference EncoderApp and DecoderApp")
    parser.add_argument("--ts-bin", type=Path, required=True, help="Directory with the TS EncoderApp and DecoderApp")
    parser.add_argument("--videos", type=Path, required=True, help="Parent of classC/ and classD/")
    parser.add_argument("--out", type=Path, default=ROOT / "runs", help="Parent directory for an isolated short test")
    args = parser.parse_args()
    bins = {"ref": args.reference_bin.resolve(), "ts": args.ts_bin.resolve()}
    for app in ("EncoderApp", "DecoderApp"):
        if (bins["ref"] / app).samefile(bins["ts"] / app):
            parser.error(f"Both paths select the same {app}")
    args.out.mkdir(parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix="bugfix-anchor-", dir=args.out.resolve()))
    print(f"Logs and bitstreams: {out}", flush=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("TS_")}

    def run(cmd, log):
        with log.open("w") as stream:
            result = subprocess.run(cmd, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(f"{cmd[0]} exited with {result.returncode}. See {log}")

    for tag, config, sequence, src, qp, frames in CASES:
        cfg = ["-c", f"cfg/encoder_{config}_nx2High.cfg"]
        if tag == "RA":
            cfg += ["-c", "cfg/per-class/classD_randomaccess.cfg"]
        common = [*cfg, "-c", f"cfg/per-sequence/{sequence}.cfg", "-i", (args.videos / src).resolve(),
                  "-f", str(frames), "-q", str(qp), "--TemporalSubsampleRatio=1", "--PrintHexPSNR=1",
                  "--SEIDecodedPictureHash=1", "-o", os.devnull]
        streams = {side: out / f"{tag}.{side}.bin" for side in bins}
        encoded = {}
        for side, apps in bins.items():
            log = out / f"{tag}.{side}.enc.log"
            run([apps / "EncoderApp", *common, "-b", streams[side]], log)
            encoded[side] = check_log(log, frames, decoder=False, ts_project=(side == "ts"))

        ref = streams["ref"]
        if not ref.stat().st_size or not filecmp.cmp(ref, streams["ts"], shallow=False):
            raise ValueError(f"{tag}: unequal or empty bitstreams in {out}")
        if encoded["ref"] != encoded["ts"]:
            raise ValueError(f"{tag}: unequal slice types, MD5, bits or hexadecimal Y/U/V PSNR")
        pictures = encoded["ref"][0]
        if any(kind != ("I" if poc == 0 else "B") for poc, (kind, _) in pictures.items()):
            raise ValueError(f"{tag}: unexpected slice types in the short prefix")
        for side, other in (("ts", "ref"), ("ref", "ts")):
            log = out / f"{tag}.{side}.dec.log"
            run([bins[side] / "DecoderApp", "-b", streams[other], "-dph", "1", "-o", os.devnull], log)
            decoded, _ = check_log(log, frames, decoder=True, ts_project=(side == "ts"))
            if decoded != pictures:
                raise ValueError(f"{log}: cross-decoded picture hashes differ from the encoder")
        print(f"{tag} {sequence}: {frames} pictures, {ref.stat().st_size} bytes, "
              f"SHA256 {hashlib.sha256(ref.read_bytes()).hexdigest()}, cross-decode OK", flush=True)


if __name__ == "__main__":
    main()

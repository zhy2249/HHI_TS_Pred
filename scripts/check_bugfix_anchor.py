#!/usr/bin/env python3
"""Compare the reference, default Current and optionally the TS-compiled-out build on real prefixes."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import filecmp
import hashlib
from itertools import combinations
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
LOW_DELAY_P = ("LP", "lowdelay_P", "BlowingBubbles", "classD/BlowingBubbles_416x240_50.yuv", 37, 3)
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
        raise ValueError(f"{log}: unexpected TS experiment banner")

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
    parser.add_argument("--compiled-out-bin", type=Path, help="Also verify a build with the TS master macro set to zero")
    all_cases = {case[0]: case for case in (*CASES, LOW_DELAY_P)}
    parser.add_argument("--cases", nargs="+", choices=all_cases, default=[c[0] for c in CASES],
                        help="Prefixes to check (default AI LB RA, LP selects the I/P prefix at QP37)")
    parser.add_argument("--encoding-only", action="store_true",
                        help="Compare encoded bytes, picture order, bits, PSNR and encoder-side MD5; skip decoding")
    parser.add_argument("--jobs", type=int, default=1, help="Maximum number of concurrent short encodes (default 1)")
    parser.add_argument("--videos", type=Path, required=True, help="Parent of classC/ and classD/")
    parser.add_argument("--out", type=Path, default=ROOT / "runs", help="Parent directory for an isolated short test")
    args = parser.parse_args()
    test_builds = {"ts": args.ts_bin.resolve()}
    if args.compiled_out_bin:
        test_builds["off"] = args.compiled_out_bin.resolve()
    bins = {"ref": args.reference_bin.resolve(), **test_builds}
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    required_apps = ("EncoderApp",) if args.encoding_only else ("EncoderApp", "DecoderApp")
    for app in required_apps:
        for a, b in combinations(bins.values(), 2):
            if (a / app).samefile(b / app):
                parser.error(f"Two paths select the same {app}")
    args.out.mkdir(parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix="bugfix-anchor-", dir=args.out.resolve()))
    print(f"Logs and bitstreams: {out}", flush=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("TS_")}

    def run(cmd, log):
        with log.open("w") as stream:
            result = subprocess.run(cmd, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(f"{cmd[0]} exited with {result.returncode}. See {log}")

    cases = [all_cases[tag] for tag in dict.fromkeys(args.cases)]

    def encode(case, side):
        tag, config, sequence, src, qp, frames = case
        cfg = ["-c", f"cfg/encoder_{config}_nx2High.cfg"]
        if tag == "RA":
            cfg += ["-c", "cfg/per-class/classD_randomaccess.cfg"]
        common = [*cfg, "-c", f"cfg/per-sequence/{sequence}.cfg", "-i", (args.videos / src).resolve(),
                  "-f", str(frames), "-q", str(qp), "--TemporalSubsampleRatio=1", "--PrintHexPSNR=1",
                  "--SEIDecodedPictureHash=1", "-o", os.devnull]
        stream = out / f"{tag}.{side}.bin"
        log = out / f"{tag}.{side}.enc.log"
        run([bins[side] / "EncoderApp", *common, "-b", stream], log)
        return stream, check_log(log, frames, decoder=False, ts_project=(side == "ts"))

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        jobs = {(case[0], side): pool.submit(encode, case, side) for case in cases for side in bins}
        for tag, _, sequence, _, _, frames in cases:
            ref, ref_rd = jobs[tag, "ref"].result()
            pictures = ref_rd[0]
            inter_type = "P" if tag == "LP" else "B"
            if any(kind != ("I" if poc == 0 else inter_type) for poc, (kind, _) in pictures.items()):
                raise ValueError(f"{tag}: unexpected slice types in the short prefix")
            streams = {}
            for side in test_builds:
                stream, rd = jobs[tag, side].result()
                if not ref.stat().st_size or not filecmp.cmp(ref, stream, shallow=False):
                    raise ValueError(f"{tag}/{side}: unequal or empty bitstreams in {out}")
                if rd != ref_rd or list(rd[0]) != list(pictures):
                    raise ValueError(f"{tag}/{side}: unequal picture order, slice types, MD5, bits or hexadecimal Y/U/V PSNR")
                streams[side] = stream
            print(f"{tag} {sequence}: {frames} pictures, {ref.stat().st_size} bytes, "
                  f"SHA256 {hashlib.sha256(ref.read_bytes()).hexdigest()}, encoding match", flush=True)
            if args.encoding_only:
                continue

            def decode(decoder, incoming, label):
                log = out / f"{tag}.{label}.dec.log"
                run([bins[decoder] / "DecoderApp", "-b", incoming, "-dph", "1", "-o", os.devnull], log)
                decoded, _ = check_log(log, frames, decoder=True, ts_project=(decoder == "ts"))
                if decoded != pictures:
                    raise ValueError(f"{log}: cross-decoded picture hashes differ from the encoder")

            failures = []
            for side, stream in streams.items():
                ref_label = "ref" if side == "ts" else f"ref-from-{side}"
                for decoder, incoming, label in ((side, ref, side), ("ref", stream, ref_label)):
                    try:
                        decode(decoder, incoming, label)
                    except (RuntimeError, ValueError) as error:
                        failures.append(str(error))
            if failures:
                try:
                    decode("ref", ref, "ref-self")
                except (RuntimeError, ValueError) as error:
                    failures.append(f"Reference self-decode also failed: {error}")
                else:
                    failures.append("Reference self-decode passed.")
                raise RuntimeError(f"{tag} failed decoder validation.\n" + "\n".join(failures))
            print(f"{tag} cross-decode OK", flush=True)


if __name__ == "__main__":
    main()

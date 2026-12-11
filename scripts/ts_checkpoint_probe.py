#!/usr/bin/env python3
"""Interrupt an identified native encoder after a memory checkpoint and compare its restored output."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import time

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text, sync_files
from ts_r20_results import read_arm
from ts_r20_window import ROOT, sha


def count(path):
    return len(re.findall(rb'^POC\s+\d+ ', path.read_bytes(), re.M)) if path.is_file() else 0


def wait_for(proc, condition, timeout):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if condition():
            return
        if proc.poll() is not None:
            raise RuntimeError(f'encoder ended early with {proc.returncode}')
        time.sleep(0.4)
    raise TimeoutError('checkpoint diagnostic condition')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, required=True)
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--existing-image', action='store_true', help='resume a diagnostic already interrupted immediately after writing its first image')
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=args.existing_image)
    bindir = args.bin.resolve()
    reference = ROOT / 'runs/ts_r20/windows/BQSquare_s96_q27'
    rec, source = read_arm(reference, 'reference')
    cmd = list(rec['encode'])
    stream, log, err = (work / name for name in ('stream.bin', 'encode.log', 'encode.stderr'))
    cmd[cmd.index('-b') + 1] = str(stream)
    options = ['--new-coordinator', '--coord-port', '0', '--ckptdir', str(work), '-i', '0']
    environment = {k:v for k,v in os.environ.items() if not k.startswith(('TS_', 'HHI_R', 'DMTCP_'))}
    environment['DMTCP_GZIP'] = '0'
    def run(argv, label):
        with (work / (label + '.trace')).open('xb') as trace:
            return subprocess.Popen(argv, cwd=rec['cwd'], env=environment, stdin=subprocess.DEVNULL,
                                    stdout=trace, stderr=subprocess.STDOUT)
    # Open the codec's log descriptors inside the checkpointed process tree so their offsets can also be restored.
    redirect = ['/bin/sh', '-c', 'out=$1; err=$2; shift 2; exec "$@" >"$out" 2>"$err"', 'codec',
                str(log), str(err)]
    port = work / 'launch.port'
    start = [str(bindir/'dmtcp_launch'), *options, '--port-file', str(port), *redirect, *cmd]
    def ready():
        return (work/'dmtcp_restart_script.sh').is_file() and len(list(work.glob('ckpt_EncoderApp_*.dmtcp'))) == 1
    if not args.existing_image:
        proc = run(start, 'launch')
        wait_for(proc, lambda: count(log) >= 2 and port.is_file(), 300)
        control = [str(bindir/'dmtcp_command'), '--coord-port', port.read_text().strip()]
        subprocess.run([*control, '-bc'], check=True, timeout=120)
        wait_for(proc, ready, 120)
    else:
        if not ready() or (work/'restart.trace').exists():
            raise ValueError('no recoverable initial image for this diagnostic')
        for fd in Path('/proc').glob('[0-9]*/cmdline'):
            try:
                args0 = fd.read_bytes().split(b'\0')
            except (FileNotFoundError, PermissionError, ProcessLookupError):
                continue
            if args0 and Path(os.fsdecode(args0[0])).name == 'EncoderApp' and os.fsencode(stream) in args0:
                raise ValueError('diagnostic already has a live native encoder')
        before=count(log)
        label=f'first_restart_{time.time_ns()}'
        first=work/(label+'.port')
        proc=run([str(bindir/'dmtcp_restart'),*options,'--port-file',str(first),str(next(work.glob('ckpt_EncoderApp_*.dmtcp')))], label)
        wait_for(proc, first.is_file, 100)
        if (work/'first_restart.trace').is_file() and before>2:
            wait_for(proc, lambda: count(log)<before, 45)
        control=[str(bindir/'dmtcp_command'),'--coord-port',first.read_text().strip()]
    images = list(work.glob('ckpt_EncoderApp_*.dmtcp'))
    prefix = count(log)
    sync_files([images[0], log, err, stream])
    wait_for(proc, lambda: count(log) >= prefix + 2, 220)
    discarded = count(log)
    subprocess.run([*control, '--quit'], check=True, timeout=30)
    code = proc.wait(timeout=30)
    if not prefix < discarded < 32 or count(log) >= 32:
        raise ValueError('coordinator quit did not interrupt the native encode before completion')
    # Retain the actual rolled-back suffix and logs for audit.
    for path in (log, err, stream):
        (work / ('before_restart_' + path.name)).write_bytes(path.read_bytes())
    restart = [str(bindir/'dmtcp_restart'), *options, '--port-file', str(work/'restart.port'), str(images[0])]
    retry = run(restart, 'restart')
    if retry.wait(timeout=3000):
        raise RuntimeError('native process image failed to restore')
    normal_md, normal_rd = check_log(source/'encode.log', 32, False, False)
    if check_log(log, 32, False, False) != (normal_md, normal_rd) or sha(stream) != sha(source/'stream.bin'):
        raise ValueError('restored normal encoder differs from the independent original')
    with (work/'decode.log').open('xb') as fp:
        subprocess.run([rec['decode'][0], '-b', str(stream)], stdout=fp, stderr=subprocess.STDOUT, check=True, timeout=300)
    if check_log(work/'decode.log', 32, True, False)[0] != normal_md:
        raise ValueError('the independent normal receiver detected a reconstruction difference')
    files = [log, err, stream, work/'decode.log', images[0], work/'before_restart_stream.bin', work/'before_restart_encode.log']
    sync_files(files)
    row = dict(reference=sha(reference/'reference/ok.json'), checkpoint_after_logged_pictures=prefix,
               interrupted_after_logged_pictures=discarded, restored_pictures=32, all_native_bits_hex_psnr_md5_equal=True,
               byte_identical_stream=sha(stream), checkpoint_bytes=images[0].stat().st_size, file_hashes={p.name:sha(p) for p in files},
               build={p:sha(bindir/p) for p in ('dmtcp_launch','dmtcp_command','dmtcp_restart')},
               start=start, restore=restart, interrupted_returncode=code, formal_full_points=0)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    publish_text(args.out, json.dumps(row, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()

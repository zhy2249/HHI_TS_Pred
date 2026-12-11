"""Verify a compile-out declaration separately from the independently SPS-selected temporal syntax."""
import json
from pathlib import Path
from ts_r20_window import ROOT,sha


def verify_historical_off(executable):
    exe=Path(executable).resolve()
    expected=sha(exe)
    archived=json.loads((ROOT/'docs/experiments/results/retrained_cabac_anchor_20261211.json').read_text())['build']['binaries']['off']
    if archived.get(exe.name)==expected:return 'verified retrained historical-off control'
    receipt=exe.parent.parent/'ok.json'
    if receipt.is_file():
        build=json.loads(receipt.read_text())
        if (build['programs'].get(exe.name)==expected and '-DJVET_BJUT_TS_FIXED_PREDICTOR=0' in build['inputs']['compiler_features']):
            return 'verified temporal build with historical family compiled out'
    raise ValueError('unregistered historical-off executable')

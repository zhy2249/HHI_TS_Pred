"""Write only validated full-length points into fresh copies of the repaired JVET workbook."""
import argparse
import csv
import json
from pathlib import Path
import zipfile

from results import PANELS, WHOLE_PANELS, ROOT, sha
from pss_report_workbook import COLS, Template, data_rows, xl

TEMPLATE_SHA = 'eff9e252d97349cecbeab7df07b698ed9c5cd8a4d2bd53191c0bf93b0d6e2521'
METRICS = ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db','enc_cpu_s','dec_cpu_s',
           'enc_vm_peak_kb','dec_vm_peak_kb')


def key(row):
    return f"{row['sequence']}.Q{row['qp']}.ecm.lb"


def verify(path, template, expected):
    with zipfile.ZipFile(path) as book, zipfile.ZipFile(template) as original:
        reference = xl._get_sheet_xml_by_name(book, 'Reference')
        if any(book.read(part) != original.read(part) for part in (reference,'xl/vbaProject.bin')):
            raise ValueError('Reference or VBA changed')
        strings = xl._load_shared_strings(book)
        sheet = xl._read_xml(book, xl._get_sheet_xml_by_name(book,'Test'))
        rows, _ = data_rows(sheet,strings)
        if not expected.keys() <= rows.keys():
            raise ValueError(f'Test lacks registered data rows: {sorted(expected.keys() - rows.keys())}')
        for name, row in rows.items():
            values = [xl._get_cell_value(cell,strings) if cell is not None else None
                      for col in COLS[1:] for cell in [row.find(f"{{{xl._NS['ss']}}}c[@r='{col}{row.get('r')}']")]]
            if name in expected:
                if tuple(values) != expected[name]:
                    raise ValueError(f'Test mismatch at {name}')
            elif any(v is not None for v in values):
                raise ValueError(f'stale Test values at {name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    parser.add_argument('--template',type=Path,default=ROOT.parent/'HHI_baseline_fixed_2/experiments/anchors/anchor_bugfix_20261201/JVET-hhi_anchor_bugfix_20261201.xlsm')
    args = parser.parse_args()
    archive = list(csv.DictReader((args.results/'archive_check.csv').open()))
    rows = list(csv.DictReader((args.results/'rd_points.csv').open()))
    if len(archive)!=4 or any(r['status']!='exact' for r in archive):
        raise ValueError('requires four exact archived reference points')
    if not rows or rows[0]['phase'] not in WHOLE_PANELS:
        raise ValueError('requires a provisioned full-length sequence')
    phase = rows[0]['phase']
    sequence, frames = WHOLE_PANELS[phase]
    modes = [m for m,_,_ in PANELS[phase][2]]
    if len(rows)!=len(modes)*4:
        raise ValueError('requires four QPs for each native profile')
    if any(r['frames']!=str(frames) or r['sequence']!=sequence or r['phase']!=phase or r['status']!='measured' for r in rows):
        raise ValueError('incomplete formal panel')
    if sha(args.template) != TEMPLATE_SHA:
        raise ValueError('unexpected reference workbook')
    keys = {key(r) for r in rows}
    template = Template(args.template,keys)
    args.out.mkdir(parents=True,exist_ok=False)
    for mode in modes:
        expected = {}
        for row in rows:
            if row['mode'] != mode:
                continue
            name = key(row)
            measurements = tuple(float(row[c]) for c in METRICS)
            if mode=='current' and measurements[:4] != template.reference[name][:4]:
                raise ValueError(f'wrong Reference cells {name}')
            marker = args.runs/Path(row['result']).with_suffix('.done.json')
            timestamp = json.loads(marker.read_text())['result']['time']
            expected[name] = (*measurements,'pass',timestamp)
        if set(expected)!=keys or len(keys)!=4:
            raise ValueError(f'bad keys for {mode}')
        path = args.out/f'{mode}_{sequence}_D_LB.xlsm'
        template.write(path,expected)
        verify(path,args.template,expected)
        print(f'{sha(path)}  {path}')

if __name__ == '__main__':
    main()

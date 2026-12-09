"""Write a standalone short-window workbook and read every published numeric cell back."""
import argparse
import csv
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile

from window_results import RAW,WINDOWS,sha
from pss_report_workbook import write_summary,xl

SHEETS=(('summary','等权均值'),('windows','独立32帧'),('by_start','按源起点'),('stability','稳定性'),
        ('rd_points','原始测点'),
        ('qp_bdrate','单QP替换'),('poc_1_31','同流POC1至31'),('factorial_qp','四臂交互'))
NAMES={'sequence':'序列','mode':'运行名','anchor':'参考','test':'测试','qp':'QP',
       'start':'源起点','last':'源终点','frames':'帧数','windows':'窗口数','improved_windows':'改善窗口数',
       'rate_kbps':'总码率 (kbps)','enc_cpu_s':'编码 CPU 秒','dec_cpu_s':'解码 CPU 秒',
       'enc_cpu_s_ratio_pct':'编码 CPU 比 (%)','dec_cpu_s_ratio_pct':'解码 CPU 比 (%)',
       'enc_elapsed_s_ratio_pct':'编码墙钟比 (%)','enc_elapsed_s':'编码墙钟秒','md5_pocs':'MD5 图像',
       'bd_y_pct':'Y BD-Rate (%)','bd_u_pct':'U BD-Rate (%)','bd_v_pct':'V BD-Rate (%)',
       'bd_611_pct':'6:1:1 BD-Rate (%)','initial_bits':'首幅比特','total_bits':'全段比特',
       'psnr_y_db':'Y PSNR (dB)','psnr_u_db':'U PSNR (dB)','psnr_v_db':'V PSNR (dB)'}


def value(k,v):
    if not v:return None
    if 'sha' in k or k=='resume_fingerprint':return v
    try: return int(v)
    except ValueError:
        try: return float(v)
        except ValueError:return v


def sheets(panel):
    receipt=json.loads((panel/'sources.json').read_text())
    tables={}
    for name,sheet in SHEETS:
        source=panel/(name+'.csv')
        if not source.is_file():continue
        with source.open() as f:
            table=csv.DictReader(f)
            labels=table.fieldnames
            rows=list(table)
        if not rows:raise ValueError(f'empty {name}')
        if name=='rd_points':
            if (len(rows)!=receipt['measurements'] or receipt['decoded_pictures']!=len(rows)*32 or
                    any(r['frames']!='32' or r['md5_pocs']!='32' or r['status']!='measured' for r in rows)):
                raise ValueError('missing native measurements')
        tables[sheet]=[[NAMES.get(k,k) for k in labels]]+[[value(k,r[k]) for k in labels] for r in rows]
    if '原始测点' not in tables:raise ValueError('missing RD records')
    return tables


def verify(path,tables):
    with zipfile.ZipFile(path) as archive:
        for name,expected in tables.items():
            sheet=xl._read_xml(archive,xl._get_sheet_xml_by_name(archive,name))
            cells={c.get('r'):xl._get_cell_value(c,[]) for c in sheet.iter(xl._q('ss:c'))}
            for i,row in enumerate(expected,1):
                for j,v in enumerate(row,1):
                    cell=xl._idx_to_col(j)+str(i)
                    actual=cells.get(cell)
                    if isinstance(v,(int,float)):
                        ok=isinstance(actual,(int,float)) and math.isclose(actual,v,rel_tol=1e-12,abs_tol=1e-12)
                    else:ok=actual==v
                    if not ok:raise ValueError(f'{name} {cell}: {v!r} versus {actual!r}')


def publish(panel,directory):
    tables=sheets(panel)
    out=directory/f'R17_LBeu32_{panel.name}.xlsx'
    directory.mkdir(parents=True,exist_ok=True)
    if not out.exists():
        with TemporaryDirectory(dir=directory) as tmp:
            new=Path(tmp)/out.name
            write_summary(new,tables)
            verify(new,tables)
            new.rename(out)
    verify(out,tables)
    return dict(workbook=out.name,sha256=sha(out),tables={k:len(v)-1 for k,v in tables.items()})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('panels',nargs='+')
    p.add_argument('--results',type=Path,default=WINDOWS.parent)
    p.add_argument('--directory',type=Path,default=RAW/'reports')
    args=p.parse_args()
    for name in args.panels:
        print(json.dumps(publish(args.results/name,args.directory),ensure_ascii=False))

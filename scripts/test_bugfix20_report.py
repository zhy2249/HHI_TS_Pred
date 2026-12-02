import contextlib
import csv
import hashlib
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from xml.etree import ElementTree as ET

import summarize_bugfix20_LB_CE as report
import xlsm_table_fill as xl
from pss_report_workbook import COLS, FIELDS, Template, put
from ts_fixed_analyze import sheet_values, workbook_bdrate

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS / "bugfix20"))
import package_server


def write_rows(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerows(rows)
        out.writerow(FIELDS)


class Reports(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.scripts = self.base / "zhy_HHI/HHI/scripts"
        (self.scripts / "bugfix20").mkdir(parents=True)
        self.runs = self.base / "zhy/test_bugfix20_LB_CE"
        self.runs.mkdir(parents=True)
        self.template = self.scripts / "JVET-hhi.xlsm"
        shutil.copy2(SCRIPTS / self.template.name, self.template)
        self.ref = Template(self.template, report.KEYS).reference
        self.full = []
        for key, values in self.ref.items():
            fields = list(values)
            fields[0] *= 0.9
            fields[4] *= 2
            self.full.append([key, *fields])

    def generate(self, names):
        with contextlib.redirect_stdout(io.StringIO()):
            return report.collect(self.template, self.runs, {n: report.panel.MODES[n] for n in names})

    def test_deployed_single_file_all_modes_and_numeric_summary(self):
        archive = self.scripts / package_server.REPORT
        package_server.export_report(archive)
        for f in ("settings.py", "panel.py"):
            shutil.copy2(SCRIPTS / "bugfix20" / f, self.scripts / "bugfix20" / f)
        path = self.runs / "R3-1/AJ2017_2.csv"
        write_rows(path, reversed(self.full))
        template_hash = self.template.read_bytes()
        source = path.read_bytes()
        p = subprocess.run([sys.executable, "-I", "-B", str(archive)], cwd=self.base, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        with patch.object(package_server.settings, "HERE", self.scripts / "bugfix20"):
            reexport = self.base / "reexport" / archive.name
            package_server.export_report(reexport)
            self.assertEqual(reexport.read_bytes(), archive.read_bytes())
        output = self.runs / "reports"
        self.assertEqual(len(list(output.glob("*.xlsm"))), len(report.panel.MODES))
        self.assertTrue((output / "R15-17_未完成.xlsm").is_file())
        self.assertEqual(self.template.read_bytes(), template_hash)
        self.assertEqual(path.read_bytes(), source)
        with zipfile.ZipFile(self.template) as a, zipfile.ZipFile(output / "R3-1.xlsm") as b:
            self.assertIsNone(b.testzip())
            self.assertEqual(a.namelist(), b.namelist())
            changes = {n for n in a.namelist() if a.read(n) != b.read(n)}
            self.assertEqual(changes, {"xl/workbook.xml", xl._get_sheet_xml_by_name(a, "Test")})
            self.assertIn("xl/vbaProject.bin", a.namelist())
            calc = xl._read_xml(b, "xl/workbook.xml").find(xl._q("ss:calcPr"))
            self.assertEqual(calc.get("fullCalcOnLoad"), "1")
        vals = sheet_values(output / "R3-1.xlsm", "Test")
        self.assertEqual([vals[f"{col}285"] for col in COLS[1:]], self.full[0][1:])
        summary = output / report.SUMMARY
        cells = sheet_values(summary, "总览")
        self.assertEqual((cells["A2"], cells["C2"], cells["D2"]), ("R3-1", 28, 28))
        for col in "HIJKLM":
            self.assertAlmostEqual(cells[col + "2"], -10, places=9)
        self.assertAlmostEqual(cells["N2"], 200)
        self.assertAlmostEqual(cells["O2"], 100)
        self.assertEqual(cells["S2"], hashlib.sha256(source).hexdigest())
        self.assertIn("模板", cells["T2"])
        details = sheet_values(summary, "逐点结果")
        self.assertEqual(sum(v in report.panel.MODES for k, v in details.items() if k.startswith("A") and k[1:].isdigit()), 560)

    def test_partial_stale_template_qp_and_resume(self):
        # A site workbook may only have 'Sequence' in the bottom header and contain old Test data.
        with zipfile.ZipFile(self.template) as src:
            entries = {i.filename: src.read(i) for i in src.infolist()}
            xml = xl._get_sheet_xml_by_name(src, "Test")
        tree = ET.fromstring(entries[xml])
        rows = {r.get("r"): r for r in tree.find(xl._q("ss:sheetData"))}
        for col in COLS[1:]:
            put(rows["481"], col, None)
        for r in ("1", "287", "288", "323"):
            put(rows[r], "B", 9876543)
            put(rows[r], "J", "pass")
        entries[xml] = xl._write_xml_bytes(tree)
        with zipfile.ZipFile(self.template, "w", zipfile.ZIP_DEFLATED) as z:
            for part, data in entries.items():
                z.writestr(part, data)
        chart = self.runs / "R6-2/AJ2017_2.csv"
        good = list(self.full[0])
        good[0] = good[0].replace(".ecm.", ".*.")
        failed = list(self.full[1])
        failed[9] = "MD5 mismatch"
        invalid = list(self.full[2])
        invalid[1] = "nan"
        write_rows(chart, [failed, invalid, good, [self.full[3][0]], []])
        output = self.generate(["R6-2"])
        copy = output / "R6-2_未完成.xlsm"
        cells = sheet_values(copy, "Test")
        self.assertEqual([cells[c + "481"] for c in COLS], list(FIELDS))
        self.assertEqual(cells["B285"], good[1])
        self.assertEqual(cells["J286"], "MD5 mismatch")
        self.assertEqual(cells["J287"], "invalid RD (CSV: pass)")
        for cell in ("B286", "B287", "B288", "B323", "J323", "B1"):
            self.assertIsNone(cells.get(cell), cell)
        summary = output / report.SUMMARY
        vals = sheet_values(summary, "总览")
        self.assertEqual([vals[c + "2"] for c in "CDEFG"], [1, 28, 25, 1, 1])
        self.assertIsNone(vals.get("M2"))
        pts = sheet_values(summary, "逐点结果")
        self.assertEqual((pts["E3"], pts["G3"]), ("失败", failed[1]))
        bd = sheet_values(summary, "BD-rate")
        self.assertEqual([bd[c + "3"] for c in "CD"], ["BasketballDrill", 22])
        a = [(self.ref[r[0]][1], self.ref[r[0]][0]) for r in self.full[:4]]
        self.assertAlmostEqual(bd["H3"], workbook_bdrate(a, [(good[2], good[1]), *a[1:]]), places=9)
        self.assertIsNone(bd.get("H2"))
        self.assertIsNone(bd.get("H4"))
        write_rows(chart, self.full)
        self.generate(["R6-2"])
        self.assertFalse(copy.exists())
        self.assertTrue((output / "R6-2.xlsm").is_file())
        saved = summary.read_bytes()
        write_rows(chart, [*self.full, good])
        with self.assertRaisesRegex(ValueError, "duplicate measurement"):
            self.generate(["R6-2"])
        self.assertEqual(summary.read_bytes(), saved)
        write_rows(chart, self.full)
        report.panel.write_json(chart.with_name("plan.json"), {"identity": {"method": "R3-1", "mode": "r3_risk_guard"}})
        with self.assertRaisesRegex(ValueError, "does not match directory"):
            self.generate(["R6-2"])
        self.assertEqual(summary.read_bytes(), saved)

    def test_failed_anchor_excludes_affected_curves_only(self):
        reference = {key: report.Point.parse(fields) for key, fields in self.ref.items()}
        points = {row[0]: report.Point.parse(row[1:]) for row in self.full}
        reference[self.full[0][0]].status = "失败"
        self.assertEqual(report.reference_digest(reference), "")
        table = []
        classes, ce = report.bd_rows("R3-1", points, reference, "模板参考", table)
        self.assertIsNone(classes[0])
        self.assertAlmostEqual(classes[1], -10)
        self.assertEqual(ce, (None,) * 4)
        for row in table:
            if row[2] == "BasketballDrill":
                self.assertEqual(row[7:11], (None,) * 4)


if __name__ == "__main__":
    unittest.main()

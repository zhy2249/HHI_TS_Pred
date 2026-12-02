"""Read and copy a JVET template; write a small, value-only Excel summary."""
import copy
import hashlib
import io
import re
import zipfile
from xml.etree import ElementTree as ET

import xlsm_table_fill as xl

FIELDS = ("Sequence", "kbps", "Ypsnr", "Upsnr", "Vpsnr", "EncT[s]", "DecT[s]",
          "EncVmPeak[KB]", "DecVmPeak[KB]", "ErrorInfo", "Time")
COLS = "ABCDEFGHIJK"
SS = xl._NS["ss"]
OFFICE = xl._NS["r"]
RELS = xl._NS["rel"]
TYPES = "http://schemas.openxmlformats.org/package/2006/content-types"


def data_rows(root, strings):
    """Find keys in column A. AJ charts can have their header on the last row."""
    keyed = {}
    header = None
    for row in root.find(xl._q("ss:sheetData")).findall(xl._q("ss:row")):
        number = row.get("r")
        cell = row.find(f"{{{SS}}}c[@r='A{number}']")
        key = xl._get_cell_value(cell, strings) if cell is not None else None
        if not isinstance(key, str):
            continue
        key = key.strip().replace(".*.", ".ecm.")
        if key == "Sequence":
            header = row
        elif re.fullmatch(r"[^.]+\.Q\d+\.ecm\.(?:ai|ra|lb|lp)", key):
            if key in keyed:
                raise ValueError(f"duplicate workbook key {key}")
            keyed[key] = row
    if header is None:
        raise ValueError("JVET sheet has no Sequence header in column A")
    for col, expected in zip(COLS, FIELDS):
        cell = header.find(f"{{{SS}}}c[@r='{col}{header.get('r')}']")
        value = xl._get_cell_value(cell, strings) if cell is not None else None
        if value not in (None, "", expected):
            raise ValueError(f"unexpected JVET column {col}: {value!r}, expected {expected}")
    return keyed, header


def put(row, col, value):
    address = col + row.get("r")
    cell = row.find(f"{{{SS}}}c[@r='{address}']")
    if cell is None:
        if value is None:
            return
        cell = xl._ensure_cell(row, address)
    if cell.find(xl._q("ss:f")) is not None:
        raise ValueError(f"formula in a Test input cell: {address}")
    row.attrib.pop("spans", None)
    cell.attrib.pop("t", None)
    for child in list(cell):
        if child.tag in (xl._q("ss:v"), xl._q("ss:is")):
            cell.remove(child)
    if isinstance(value, (float, int)):
        ET.SubElement(cell, xl._q("ss:v")).text = str(value)
    elif value is not None:
        cell.set("t", "inlineStr")
        ET.SubElement(ET.SubElement(cell, xl._q("ss:is")), xl._q("ss:t")).text = str(value)


def recalculate_on_open(xml):
    # Edit only calcPr; workbook.xml may declare extension prefixes used by Excel/VBA.
    attributes = b' calcMode="auto" fullCalcOnLoad="1" forceFullCalc="1"'
    tag = re.search(rb"<(?:[\w.-]+:)?calcPr\b[^>]*>", xml)
    if tag:
        value = re.sub(rb"""\s+(?:calcMode|fullCalcOnLoad|forceFullCalc)\s*=\s*(?:"[^"]*"|'[^']*')""",
                       b"", tag.group())
        return xml[:tag.start()] + re.sub(rb"(/?>)$", attributes + rb"\1", value) + xml[tag.end():]
    close = re.search(rb"</([\w.-]+:)?workbook>", xml)
    if not close:
        raise ValueError("cannot locate workbook calculation settings")
    return xml[:close.start()] + b"<" + (close[1] or b"") + b"calcPr" + attributes + b"/>" + xml[close.start():]


class Template:
    def __init__(self, path, keys):
        self.data = path.read_bytes()
        self.sha256 = hashlib.sha256(self.data).hexdigest()
        with zipfile.ZipFile(io.BytesIO(self.data)) as book:
            strings = xl._load_shared_strings(book)
            self.test_xml = xl._get_sheet_xml_by_name(book, "Test")
            ref_xml = xl._get_sheet_xml_by_name(book, "Reference")
            if not self.test_xml or not ref_xml:
                raise ValueError(f"{path}: expected Test and Reference worksheets")
            self.clean_test = xl._read_xml(book, self.test_xml)
            test, header = data_rows(self.clean_test, strings)
            reference, _ = data_rows(xl._read_xml(book, ref_xml), strings)
            missing = set(keys) - (test.keys() & reference.keys())
            if missing:
                raise ValueError(f"{path}: JVET template is missing keys: {', '.join(sorted(missing))}")
            self.target_numbers = {key: test[key].get("r") for key in keys}
            self.reference = {}
            for key in keys:
                row = reference[key]
                cells = {c.get("r"): xl._get_cell_value(c, strings) for c in row.findall(xl._q("ss:c"))}
                self.reference[key] = tuple(cells.get(col + row.get("r")) for col in COLS[1:])
            # Some server templates have old Test values or only the A cell of the header.
            for row in test.values():
                for cell in row.findall(xl._q("ss:c")):
                    col, _ = xl._split_cell_ref(cell.get("r"))
                    if len(col) == 1 and col in COLS[1:]:
                        put(row, col, None)
            for col, title in zip(COLS[1:], FIELDS[1:]):
                put(header, col, title)
            dimension = self.clean_test.find(xl._q("ss:dimension"))
            if dimension is not None:
                _, _, max_col, max_row = xl._parse_range(dimension.get("ref"))
                dimension.set("ref", f"A1:{xl._idx_to_col(max(max_col, len(FIELDS)))}{max_row}")
            self.workbook_xml = recalculate_on_open(book.read("xl/workbook.xml"))

    def write(self, path, values):
        test = copy.deepcopy(self.clean_test)
        rows = {row.get("r"): row for row in test.find(xl._q("ss:sheetData")).findall(xl._q("ss:row"))}
        for key, fields in values.items():
            row = rows[self.target_numbers[key]]
            for col, value in zip(COLS[1:], fields):
                if value is not None:
                    put(row, col, value)
        changed = {self.test_xml: xl._write_xml_bytes(test), "xl/workbook.xml": self.workbook_xml}
        with zipfile.ZipFile(io.BytesIO(self.data)) as src, zipfile.ZipFile(path, "w") as dest:
            for item in src.infolist():
                dest.writestr(item, changed[item.filename] if item.filename in changed else src.read(item))


def summary_sheet(rows):
    root = ET.Element("worksheet", xmlns=SS)
    extent = f"A1:{xl._idx_to_col(len(rows[0]))}{len(rows)}"
    ET.SubElement(root, "dimension", ref=extent)
    view = ET.SubElement(ET.SubElement(root, "sheetViews"), "sheetView", workbookViewId="0")
    ET.SubElement(view, "pane", ySplit="1", topLeftCell="A2", activePane="bottomLeft", state="frozen")
    cols = ET.SubElement(root, "cols")
    for i, column in enumerate(zip(*rows), 1):
        # Chinese characters generally occupy two latin character widths in Excel.
        width = max(sum(1 + (ord(c) > 127) for c in str(v)) for v in column if v is not None)
        ET.SubElement(cols, "col", min=str(i), max=str(i), width=str(min(72, max(11, width + 2))), customWidth="1")
    data = ET.SubElement(root, "sheetData")
    for r, fields in enumerate(rows, 1):
        row = ET.SubElement(data, "row", r=str(r))
        for i, value in enumerate(fields, 1):
            if value is None or value == "":
                continue
            cell = ET.SubElement(row, "c", r=xl._idx_to_col(i) + str(r))
            if isinstance(value, (int, float)):
                ET.SubElement(cell, "v").text = str(value)
            else:
                cell.set("t", "inlineStr")
                ET.SubElement(ET.SubElement(cell, "is"), "t").text = str(value)
    ET.SubElement(root, "autoFilter", ref=extent)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def write_summary(path, sheets):
    """A standalone XLSX with numeric cells and no external links or formula-cache dependency."""
    book = ET.Element("workbook", {"xmlns": SS, "xmlns:r": OFFICE})
    names = ET.SubElement(book, "sheets")
    package_rels = ET.Element("Relationships", xmlns=RELS)
    ET.SubElement(package_rels, "Relationship", Id="rId1", Type=OFFICE + "/officeDocument", Target="xl/workbook.xml")
    book_rels = ET.Element("Relationships", xmlns=RELS)
    types = ET.Element("Types", xmlns=TYPES)
    ET.SubElement(types, "Default", Extension="rels", ContentType="application/vnd.openxmlformats-package.relationships+xml")
    ET.SubElement(types, "Default", Extension="xml", ContentType="application/xml")
    prefix = "application/vnd.openxmlformats-officedocument.spreadsheetml."
    ET.SubElement(types, "Override", PartName="/xl/workbook.xml", ContentType=prefix + "sheet.main+xml")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as out:
        for i, (title, rows) in enumerate(sheets.items(), 1):
            target = f"worksheets/sheet{i}.xml"
            ET.SubElement(names, "sheet", {"name": title, "sheetId": str(i), "r:id": f"rId{i}"})
            ET.SubElement(book_rels, "Relationship", Id=f"rId{i}", Type=OFFICE + "/worksheet", Target=target)
            ET.SubElement(types, "Override", PartName="/xl/" + target, ContentType=prefix + "worksheet+xml")
            out.writestr("xl/" + target, summary_sheet(rows))
        for part, element in (("[Content_Types].xml", types), ("_rels/.rels", package_rels),
                              ("xl/workbook.xml", book), ("xl/_rels/workbook.xml.rels", book_rels)):
            out.writestr(part, ET.tostring(element, encoding="utf-8", xml_declaration=True))

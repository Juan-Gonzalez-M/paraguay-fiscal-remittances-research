#!/usr/bin/env python3
"""Read sheet CUADRO 58 of the BCP Anexo Estadistico xlsx (stdlib only) and compare it with the committed extract.
The xlsx is NOT shipped (data/raw/ is gitignored). Usage:
  python3 src/common/cuadro58_xlsx.py <Anexo.xlsx> [data/raw/series_mensual_cuadro58.csv]
Checks: SHA-256 of the xlsx, header cells (A10, P11, A257), 221 monthly rows (2008-01..2026-05), 15 columns,
annual rows are publisher aggregates and are never treated as monthly observations. Prints max |diff| vs the extract."""
import csv, hashlib, re, sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
SHA = "25818cb75022083e13cab48e773038b4f4c82557fa6e307ec50b428eefd9f0ae"
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
COLS = dict(zip("BCDEFGHIJKLMNOP", ["america_latina_argentina", "america_latina_brasil", "america_latina_chile", "america_latina_otros",
        "america_del_norte_ee_uu", "america_del_norte_otros", "europa_espana", "europa_alemania", "europa_italia", "europa_francia",
        "europa_otros", "asia_japon", "asia_otros", "resto_del_mundo_otros", "total_otros"]))
MONTHS = {m: i + 1 for i, m in enumerate(["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "set", "oct", "nov", "dic"])}
MONTHS["sep"] = 9

def cells(path):
    with zipfile.ZipFile(path) as z:
        sh = [''.join(t.text or '' for t in i.findall('.//s:t', NS)) for i in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        rel = {a.attrib['Id']: a.attrib['Target'] for a in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        for s in ET.fromstring(z.read('xl/workbook.xml')).find('s:sheets', NS):
            if s.attrib['name'] == 'CUADRO 58':
                t = rel[s.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']]
                out = {}
                for c in ET.fromstring(z.read('xl/' + t)).findall('.//s:sheetData/s:row/s:c', NS):
                    v = c.find('s:v', NS)
                    if v is not None:
                        out[c.attrib['r']] = sh[int(v.text)] if c.attrib.get('t') == 's' else v.text
                return out
    raise SystemExit("CUADRO 58 not found")

def monthly(cs):
    year, rows = None, {}
    for key in sorted((k for k in cs if re.fullmatch(r'A\d+', k)), key=lambda k: int(k[1:])):
        v = cs[key].strip(); row = int(key[1:])
        if re.fullmatch(r'20\d\d(?: 1/)?', v):
            year = int(v[:4])
        elif year and v.lower()[:3] in MONTHS and row < 255:
            rows[f"{year:04d}-{MONTHS[v.lower()[:3]]:02d}-01"] = row
    return rows

def main(xlsx, extract="data/raw/series_mensual_cuadro58.csv"):
    h = hashlib.sha256(Path(xlsx).read_bytes()).hexdigest()
    assert h == SHA, ("xlsx SHA mismatch", h)
    cs = cells(xlsx)
    assert cs["A10"] == "En miles de dólares. " and cs["P11"] == "Total" and cs["A257"].startswith("Nota: 1/  Cifras preliminares")
    rows = monthly(cs); assert len(rows) == 221, len(rows)
    with open(extract, newline="", encoding="utf-8") as f:
        ref = {(r["serie"], r["fecha"]): float(r["valor"]) for r in csv.DictReader(f)}
    dmax, n = 0.0, 0
    for d, row in rows.items():
        for col, name in COLS.items():
            x = float(cs[f"{col}{row}"]); y = ref[("remesas_cuadro_58_" + name, d)]
            dmax = max(dmax, abs(x - y)); n += 1
    assert n == len(ref) == 3315
    print(f"xlsx sha OK; {len(rows)} months x 15 columns = {n} cells; max |xlsx - extract| = {dmax:.3e}")
    return dmax, n

if __name__ == "__main__":
    main(*sys.argv[1:])

"""ENERGY-025 P20 — convert reporting_plots CSV tables (header row + units row) into one XLSX workbook.

Octave 8.4 has no writecell/writetable, so reporting_plots marks XLSX NOT RUN and this post-process builds
<folder>/tables/tables.xlsx: one sheet per CSV (name ≤ 31 chars), row 1 header (bold), row 2 units (italic),
values typed as numbers where they parse. Values only (no formulas): the workbook is an export of computed
results, the calculations live in the MATLAB/Octave engine. Font Arial throughout.
Usage: python3 tools/csv_to_xlsx.py <folder with tables/> [...]
"""
import csv, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment


def conv(v):
    try:
        f = float(v)
        return int(f) if f.is_integer() and 'e' not in v.lower() and '.' not in v else f
    except ValueError:
        return v


def main(folders):
    for d in folders:
        t = os.path.join(d, 'tables')
        files = sorted(f for f in os.listdir(t) if f.endswith('.csv'))
        wb = Workbook(); wb.remove(wb.active); used = set()
        ws = wb.create_sheet('README')
        for r in [['ENERGY-025 P20 report tables (export of engine results; values only, no formulas)'],
                  ['Row 1 = column header, row 2 = unit; one sheet per CSV in tables/'],
                  ['Preliminary academic model (SR-6). Assumed inputs are labelled ASSUMED-ILLUSTRATIVE in the registers.'],
                  ['Source folder', os.path.abspath(d)]]:
            ws.append(r)
        for f in files:
            name = f[:-4][:31]
            k = 1
            while name in used:
                k += 1; name = f[:-4][:28] + '_%d' % k
            used.add(name); ws = wb.create_sheet(name)
            with open(os.path.join(t, f), newline='') as fh:
                for i, row in enumerate(csv.reader(fh)):
                    ws.append([conv(v) if i >= 2 else v for v in row])
            for row in ws.iter_rows():
                for c in row:
                    c.font = Font(name='Arial', size=10, bold=(c.row == 1), italic=(c.row == 2))
            for col in ws.columns:
                w = max(len(str(c.value)) if c.value is not None else 0 for c in col)
                ws.column_dimensions[col[0].column_letter].width = min(max(10, w + 2), 60)
            ws.freeze_panes = 'A3'
        for c in wb['README']['A']:
            c.font = Font(name='Arial', size=10)
        out = os.path.join(t, 'tables.xlsx'); wb.save(out); print(out, len(files), 'sheets')


if __name__ == '__main__':
    main(sys.argv[1:])

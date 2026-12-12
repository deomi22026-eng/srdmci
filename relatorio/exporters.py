from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

HEAD_ROW = 5
NUMBER_FORMATS = {
    "money": "#,##0.00",
    "int": "#,##0",
    "coord": "0.000000",
    "date": "DD/MM/YYYY",
}

GREEN = "A9D08E"
SHEET_COLS = 11
SHEET_WIDTHS = [5, 32, 14, 14, 16, 36, 12, 12, 14, 16, 32]
SHEET_CENTER = {1, 7, 8, 9}  # No, TIN, Tinan, Kontaktu


# ═════════ Generic report (Ekipamentu, Matéria Prima, Produsaun, Dokumentu) ═════════
def build_workbook(mod, flt, report, kompanha_name=None, atividade_label=None):
    wb = Workbook()
    ws = wb.active
    ws.title = mod.label[:31]

    thin = Side(style="thin", color="BBBBBB")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    head_fill = PatternFill("solid", fgColor="1F4E78")
    total_fill = PatternFill("solid", fgColor="E7EEF7")

    # Title block
    info = [f"Períodu: {flt.label}"]
    if kompanha_name:
        info.append(f"Kompañia: {kompanha_name}")
    if atividade_label:
        info.append(f"Atividade: {atividade_label}")
    ws["A1"] = f"Relatóriu {mod.label}"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = "  |  ".join(info)
    ws["A3"] = f"Data hatais: {timezone.localtime():%d/%m/%Y %H:%M}  |  Total rejistu: {len(report.rows)}"

    # Header
    headers = ["Nu."] + [c.label for c in report.columns]
    for i, h in enumerate(headers, 1):
        cell = ws.cell(HEAD_ROW, i, h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = head_fill
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[HEAD_ROW].height = 32

    widths = [len(h) for h in headers]
    widths[0] = 6

    # Rows
    for n, raw in enumerate(report.rows, 1):
        r = HEAD_ROW + n
        ws.cell(r, 1, n).border = border
        for j, (col, val) in enumerate(zip(report.columns, raw), 2):
            if col.kind == "bool":
                val = "Sin" if val else "Lae"
            cell = ws.cell(r, j)
            cell.value = val
            if isinstance(val, str) and val.startswith(("=", "+", "-", "@")):
                cell.data_type = "s"  # user text must never run as a formula
            fmt = NUMBER_FORMATS.get(col.kind)
            if fmt:
                cell.number_format = fmt
            cell.border = border
            cell.alignment = Alignment(
                horizontal="right" if col.kind in ("money", "int", "coord") else None,
                vertical="top", wrap_text=col.kind == "text",
            )
            widths[j - 1] = max(widths[j - 1], len(str(val)) if val is not None else 0)

    # Totals row
    if any(t is not None for t in report.totals):
        r = HEAD_ROW + len(report.rows) + 1
        ws.cell(r, 1, "TOTAL")
        for j, (col, t) in enumerate(zip(report.columns, report.totals), 2):
            if t is not None:
                ws.cell(r, j, t).number_format = NUMBER_FORMATS["money"]
        for j in range(1, len(headers) + 1):
            c = ws.cell(r, j)
            c.font = Font(bold=True)
            c.fill = total_fill
            c.border = border

    # Layout, printing
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = min(max(w + 2, 12), 45)
    ws.freeze_panes = ws.cell(HEAD_ROW + 1, 1)
    if report.rows:
        ws.auto_filter.ref = f"A{HEAD_ROW}:{get_column_letter(len(headers))}{HEAD_ROW + len(report.rows)}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.print_title_rows = f"{HEAD_ROW}:{HEAD_ROW}"
    return wb


# ═════════ Kompañia in the spreadsheet layout ═════════
def build_kompanha_workbook(groups):
    wb = Workbook()
    ws = wb.active
    ws.title = "Kompañia"

    side = Side(style="thin", color="000000")
    border = Border(left=side, right=side, top=side, bottom=side)
    fill = PatternFill("solid", fgColor=GREEN)
    font_head = Font(name="Times New Roman", bold=True, size=11)
    font_body = Font(name="Times New Roman", size=11)
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Header (rows 1-2)
    for r in (1, 2):
        for c in range(1, SHEET_COLS + 1):
            cell = ws.cell(r, c)
            cell.fill, cell.border, cell.font, cell.alignment = fill, border, font_head, center

    top = {
        1: "No",
        2: "Naran (Nain Ba Negosiu/Kompanha)",
        3: "Fatin",
        6: "Naran (Negosiu/Kompanha)",
        7: "No. TIN",
        8: "Tinan Hari",
        9: "No Kontakto",
        10: "Tipo Aktividades",
        11: "OBS",
    }
    for c, text in top.items():
        ws.cell(1, c, text)
    for c, text in zip((3, 4, 5), ("Posto Adm", "Suco", "Aldeia")):
        ws.cell(2, c, text)

    for c in (1, 2, 6, 7, 8, 9, 10, 11):
        ws.merge_cells(start_row=1, start_column=c, end_row=2, end_column=c)
    ws.merge_cells("C1:E1")

    # Rows
    r = 3
    for gi, (_postu, items) in enumerate(groups):
        if gi:  # green separator between Posto Adm groups
            for c in range(1, SHEET_COLS + 1):
                cell = ws.cell(r, c)
                cell.fill, cell.border = fill, border
            r += 1

        for no, k in items:
            values = [
                no, str(k.negosiante), k.postu_adm.postu, k.postu_adm.suco, k.aldeia,
                k.naran_kompanha, k.nu_tin, k.tinan, k.nu_kontaktu, str(k.atividade), k.obs,
            ]
            for c, v in enumerate(values, 1):
                cell = ws.cell(r, c)
                cell.value = v
                if isinstance(v, str) and v.startswith(("=", "+", "-", "@")):
                    cell.data_type = "s"
                cell.font = font_body
                cell.border = border
                cell.alignment = Alignment(
                    horizontal="center" if c in SHEET_CENTER else "left",
                    vertical="center", wrap_text=True,
                )
            r += 1

    # Layout and printing
    for i, w in enumerate(SHEET_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A3"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.print_title_rows = "1:2"
    ws.page_margins.left = ws.page_margins.right = 0.4
    return wb
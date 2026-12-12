from collections import namedtuple
from datetime import date
from decimal import Decimal

from django.db.models import Sum

from .modules import MODULES

Report = namedtuple("Report", "columns rows totals")


class Filters:
    """Period and company filters from the screen, plus the Atividade chosen in the print dialog."""

    def __init__(self, data):
        p = data.get("periodu", "hotu")
        self.periodu = p if p in ("hotu", "loron", "fulan") else "hotu"
        self.loron_raw = data.get("loron", "")
        self.fulan_raw = data.get("fulan", "")
        self.loron = self._day(self.loron_raw)
        self.fulan = self._month(self.fulan_raw)
        k = data.get("kompanha", "")
        self.kompanha = int(k) if k.isdigit() else None
        # Atividade is only sent by the print dialog (empty = all)
        self.atividade = [int(x) for x in data.getlist("atividade") if x.isdigit()]

        if self.periodu == "loron" and not self.loron:
            self.periodu = "hotu"
        if self.periodu == "fulan" and not self.fulan:
            self.periodu = "hotu"

    @staticmethod
    def _day(raw):
        try:
            return date.fromisoformat(raw)
        except ValueError:
            return None

    @staticmethod
    def _month(raw):
        try:
            y, m = (int(x) for x in raw.split("-"))
            date(y, m, 1)
            return (y, m)
        except ValueError:
            return None

    @property
    def label(self):
        if self.periodu == "loron":
            return f"Loron {self.loron:%d/%m/%Y}"
        if self.periodu == "fulan":
            return f"Fulan {self.fulan[1]:02d}/{self.fulan[0]}"
        return "Hotu"

    @property
    def file_suffix(self):
        if self.periodu == "loron":
            return self.loron.isoformat()
        if self.periodu == "fulan":
            return f"{self.fulan[0]}-{self.fulan[1]:02d}"
        return date.today().isoformat()

    def querydict(self):
        """Screen filters only (used by the tab links); Atividade is not a screen filter."""
        q = {"periodu": self.periodu}
        if self.periodu == "loron":
            q["loron"] = self.loron_raw
        if self.periodu == "fulan":
            q["fulan"] = self.fulan_raw
        if self.kompanha:
            q["kompanha"] = self.kompanha
        return q


def apply_filters(mod, flt):
    qs = mod.queryset()
    f = mod.date_field
    if flt.periodu == "loron":
        qs = qs.filter(**{f + ("__date" if mod.is_datetime else ""): flt.loron})
    elif flt.periodu == "fulan":
        y, m = flt.fulan
        qs = qs.filter(**{f + "__year": y, f + "__month": m})
    if flt.kompanha:
        qs = qs.filter(**{mod.company_lookup: flt.kompanha})
    if flt.atividade:
        qs = qs.filter(**{mod.atividade_lookup: flt.atividade})
    return qs


def run(mod, flt, columns=None):
    columns = list(columns or mod.columns)
    rows = [[c.getter(o) for c in columns] for o in apply_filters(mod, flt).order_by(mod.date_field, "pk")]
    totals = [
        sum((r[i] or Decimal("0") for r in rows), Decimal("0")) if c.total else None
        for i, c in enumerate(columns)
    ]
    return Report(columns, rows, totals)


def grouped_kompanha(mod, flt):
    """Kompañia in the spreadsheet layout: [(postu, [(no, kompanha), ...]), ...].
    Grouped by Posto Adm; numbering continues across groups."""
    qs = apply_filters(mod, flt).order_by("postu_adm__postu", "postu_adm__suco", "naran_kompanha")
    groups, n = [], 0
    for k in qs:
        postu = k.postu_adm.postu
        if not groups or groups[-1][0] != postu:
            groups.append((postu, []))
        n += 1
        groups[-1][1].append((n, k))
    return groups


def overview(flt):
    """Count and total per module for the chosen period (summary cards)."""
    out = []
    for mod in MODULES.values():
        qs = apply_filters(mod, flt).order_by()
        total = None
        if mod.total_field:
            total = qs.aggregate(t=Sum(mod.total_field))["t"] or Decimal("0")
        out.append({"key": mod.key, "label": mod.label, "count": qs.count(), "total": total})
    return out


# ───────────── Formatting for the screen ─────────────
def display(col, value):
    if value is None or value == "":
        return "-"
    if col.kind == "money":
        return f"{value:,.2f}"
    if col.kind == "int":
        return f"{value:,}"
    if col.kind == "coord":
        return f"{value:.6f}"
    if col.kind == "date":
        return value.strftime("%d/%m/%Y")
    if col.kind == "bool":
        return "Sin" if value else "Lae"
    return str(value)


def display_rows(report):
    return [
        [(display(c, v), c.align) for c, v in zip(report.columns, row)]
        for row in report.rows
    ]


def display_totals(report):
    if not any(t is not None for t in report.totals):
        return None
    return [
        (display(c, t) if t is not None else "", c.align)
        for c, t in zip(report.columns, report.totals)
    ]
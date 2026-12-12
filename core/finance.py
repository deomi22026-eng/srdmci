"""Balansu kada tinan: gastu (ekipamentu + matéria prima) no rendimentu (produsaun)."""
from decimal import Decimal

from django.db.models import Sum

from ekipamentos.models import Ekipamentos
from kompanha.models import Kompanha
from materia_prima.models import MateriaPrima
from produsaun.models import Produsaun

SOURCES = {
    "ekipamentu": (Ekipamentos, "total_ano"),
    "materia": (MateriaPrima, "total_prod_ano"),
    "produsaun": (Produsaun, "total_prod_ano"),
}


def yearly_summary(kompanha=None):
    """Lista kada tinan. kompanha=None signifika kompañia hotu."""
    years = {}
    for key, (model, field) in SOURCES.items():
        qs = model.objects.all()
        if kompanha is not None:
            qs = qs.filter(kompanha=kompanha)
        # order_by() hamoos ordering default atu GROUP BY tinan loos
        for row in qs.order_by().values("tinan").annotate(t=Sum(field)):
            item = years.setdefault(row["tinan"], dict.fromkeys(SOURCES, Decimal("0")))
            item[key] = row["t"] or Decimal("0")

    result = []
    for tinan in sorted(years, reverse=True):
        item = years[tinan]
        gastu = item["ekipamentu"] + item["materia"]
        result.append({"tinan": tinan, **item, "gastu": gastu,
                       "balansu": item["produsaun"] - gastu})
    return result


def chart_data(rows):
    rows = rows[::-1]  # tinan tuan uluk
    return {
        "labels": [r["tinan"] for r in rows],
        "gastu": [float(r["gastu"]) for r in rows],
        "produsaun": [float(r["produsaun"]) for r in rows],
    }


def company_summary(tinan=None):
    """Liña ida ba kompañia ida-idak. tinan=None signifika tinan hotu."""
    totals = {}
    for key, (model, field) in SOURCES.items():
        qs = model.objects.all()
        if tinan:
            qs = qs.filter(tinan=tinan)
        for row in qs.order_by().values("kompanha_id").annotate(t=Sum(field)):
            item = totals.setdefault(row["kompanha_id"], {})
            item[key] = row["t"] or Decimal("0")

    rows = []
    for kompanha in Kompanha.objects.order_by("naran_kompanha"):
        item = {key: Decimal("0") for key in SOURCES}
        item.update(totals.get(kompanha.pk, {}))
        gastu = item["ekipamentu"] + item["materia"]
        rows.append({"kompanha": kompanha, **item, "gastu": gastu,
                     "balansu": item["produsaun"] - gastu})
    return rows
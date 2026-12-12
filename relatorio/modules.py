from datetime import date, datetime
from decimal import Decimal

from django.db.models import DecimalField, OuterRef, Subquery, Sum, Value
from django.db.models.functions import Coalesce
from django.utils import timezone

from dokumentu.models import DetallaDokumento
from ekipamentos.models import Ekipamentos
from kompanha.models import Kompanha
from materia_prima.models import MateriaPrima
from produsaun.models import Produsaun

_MONEY = DecimalField(max_digits=18, decimal_places=2)


def local_date(value):
    """DateTime -> local date (Asia/Dili); dates pass through."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return timezone.localtime(value).date()
    return value


class Col:
    """kind: text | int | money | coord | date | bool. total=True adds the column to the totals row."""

    def __init__(self, key, label, getter, kind="text", total=False):
        self.key, self.label, self.getter, self.kind, self.total = key, label, getter, kind, total

    @property
    def align(self):
        return "text-end" if self.kind in ("money", "int", "coord") else ""


class Module:
    def __init__(self, key, label, queryset, date_field, columns,
                 is_datetime=True, company_lookup="kompanha_id", total_field=None,
                 atividade_lookup="kompanha__atividade_id__in"):
        self.key, self.label, self.queryset = key, label, queryset
        self.date_field, self.columns = date_field, columns
        self.is_datetime, self.company_lookup = is_datetime, company_lookup
        self.total_field = total_field  # used for the summary cards
        self.atividade_lookup = atividade_lookup  # used by the print dialog


def _sum_per_kompanha(model, field):
    sub = (
        model.objects.filter(kompanha=OuterRef("pk"))
        .order_by().values("kompanha").annotate(t=Sum(field)).values("t")
    )
    return Coalesce(Subquery(sub, output_field=_MONEY), Value(Decimal("0")), output_field=_MONEY)


def _adisional(total_field):
    # total = base + sum(presu adisional)  ->  adisional = total - base
    return lambda o: getattr(o, total_field) - o.total_base


def _n_adisional(o):
    return len(o.presu_adisional.all())  # uses prefetch_related, no extra queries


# ───────────── Kompañia ─────────────
def _kompanha_qs():
    return Kompanha.objects.select_related("negosiante", "postu_adm", "atividade").annotate(
        tot_ekip=_sum_per_kompanha(Ekipamentos, "total_ano"),
        tot_materia=_sum_per_kompanha(MateriaPrima, "total_prod_ano"),
        tot_prod=_sum_per_kompanha(Produsaun, "total_prod_ano"),
    )


KOMPANHA = Module(
    "kompanha", "Kompañia", _kompanha_qs, "data_rejistu",
    company_lookup="pk", atividade_lookup="atividade_id__in",
    columns=[
        Col("naran", "Naran Kompañia", lambda o: o.naran_kompanha),
        Col("tin", "Nu. TIN", lambda o: o.nu_tin),
        Col("tinan", "Tinan Harii", lambda o: o.tinan),
        Col("kontaktu", "Nu. Kontaktu", lambda o: o.nu_kontaktu),
        Col("negosiante", "Negosiante", lambda o: str(o.negosiante)),
        Col("fatin", "Postu-Suco", lambda o: str(o.postu_adm)),
        Col("aldeia", "Aldeia", lambda o: o.aldeia),
        Col("atividade", "Atividade", lambda o: str(o.atividade)),
        Col("rai", "Rai", lambda o: o.rai),
        Col("kons_uma", "Konstrusaun Uma", lambda o: o.kons_uma),
        Col("lat", "Latitude", lambda o: o.latitude, "coord"),
        Col("lng", "Longitude", lambda o: o.longitude, "coord"),
        Col("tot_ekip", "Total Ekipamentu", lambda o: o.tot_ekip, "money", True),
        Col("tot_materia", "Total Matéria Prima", lambda o: o.tot_materia, "money", True),
        Col("tot_prod", "Total Produsaun", lambda o: o.tot_prod, "money", True),
        Col("data", "Data Rejistu", lambda o: local_date(o.data_rejistu), "date"),
        Col("obs", "Observasaun", lambda o: o.obs),
    ],
)

# ───────────── Ekipamentu ─────────────
EKIPAMENTU = Module(
    "ekipamentu", "Ekipamentu",
    lambda: Ekipamentos.objects.select_related("kompanha").prefetch_related("presu_adisional"),
    "data_rejistu", total_field="total_ano",
    columns=[
        Col("kompanha", "Kompañia", lambda o: o.kompanha.naran_kompanha),
        Col("deskrisaun", "Deskrisaun Makina", lambda o: o.deskrisaun_ekip),
        Col("unit", "Total Unit/Set", lambda o: o.total_unit, "int"),
        Col("presu", "Preco", lambda o: o.presu, "money"),
        Col("base", "Total Prinsipál", lambda o: o.total_base, "money", True),
        Col("n_adis", "Presu Adisionál (nú.)", _n_adisional, "int"),
        Col("adis", "Total Adisionál", _adisional("total_ano"), "money", True),
        Col("total", "Total Ano", lambda o: o.total_ano, "money", True),
        Col("data", "Data Rejistu", lambda o: local_date(o.data_rejistu), "date"),
        Col("obs", "Observasaun", lambda o: o.obs),
    ],
)

# ───────────── Matéria prima ─────────────
MATERIA = Module(
    "materia", "Matéria Prima",
    lambda: MateriaPrima.objects.select_related("kompanha").prefetch_related("presu_adisional"),
    "data_rejistu", total_field="total_prod_ano",
    columns=[
        Col("kompanha", "Kompañia", lambda o: o.kompanha.naran_kompanha),
        Col("tipu", "Tipu Matéria Prima", lambda o: o.tipo_materia),
        Col("orijen", "Orijen", lambda o: o.origin_materia),
        Col("unit", "Total Unit", lambda o: o.unit, "int"),
        Col("presu", "Preco", lambda o: o.presu, "money"),
        Col("base", "Total Prinsipál", lambda o: o.total_base, "money", True),
        Col("n_adis", "Presu Adisionál (nú.)", _n_adisional, "int"),
        Col("adis", "Total Adisionál", _adisional("total_prod_ano"), "money", True),
        Col("total", "Total Produsaun Ano", lambda o: o.total_prod_ano, "money", True),
        Col("data", "Data Rejistu", lambda o: local_date(o.data_rejistu), "date"),
        Col("obs", "Observasaun", lambda o: o.obs),
    ],
)

# ───────────── Produsaun ─────────────
PRODUSAUN = Module(
    "produsaun", "Produsaun",
    lambda: Produsaun.objects.select_related("kompanha").prefetch_related("presu_adisional"),
    "data_rejistu", total_field="total_prod_ano",
    columns=[
        Col("kompanha", "Kompañia", lambda o: o.kompanha.naran_kompanha),
        Col("tipu", "Tipu Produtu", lambda o: o.tipos_prod),
        Col("merkadu", "Merkadu Lokál", lambda o: o.merkadu_lokal),
        Col("suporta", "Suportasaun", lambda o: o.suportasaun, "bool"),
        Col("unit", "Total Unit/Set", lambda o: o.total_unit, "int"),
        Col("presu", "Preco", lambda o: o.presu, "money"),
        Col("base", "Total Prinsipál", lambda o: o.total_base, "money", True),
        Col("n_adis", "Presu Adisionál (nú.)", _n_adisional, "int"),
        Col("adis", "Total Adisionál", _adisional("total_prod_ano"), "money", True),
        Col("total", "Total Produsaun Ano", lambda o: o.total_prod_ano, "money", True),
        Col("data", "Data Rejistu", lambda o: local_date(o.data_rejistu), "date"),
        Col("obs", "Observasaun", lambda o: o.obs),
    ],
)

# ───────────── Dokumentu ─────────────
DOKUMENTU = Module(
    "dokumentu", "Dokumentu",
    lambda: DetallaDokumento.objects.select_related("kompanha", "tipu_doc"),
    "data_fo_sai", is_datetime=False,
    columns=[
        Col("kompanha", "Kompañia", lambda o: o.kompanha.naran_kompanha),
        Col("tipu", "Tipu Dokumentu", lambda o: str(o.tipu_doc)),
        Col("ministeriu", "Ministériu", lambda o: o.ministeriu),
        Col("no_doc", "Numeru Dokumentu", lambda o: o.no_doc),
        Col("fo_sai", "Data Fo Sai", lambda o: o.data_fo_sai, "date"),
        Col("expira", "Data Expira", lambda o: o.data_expira, "date"),
        Col("status", "Status", lambda o: "Expira ona" if o.is_expired else "Válidu"),
        Col("obs", "Observasaun", lambda o: o.obs),
    ],
)

MODULES = {m.key: m for m in (KOMPANHA, EKIPAMENTU, MATERIA, PRODUSAUN, DOKUMENTU)}


def get_module(key):
    return MODULES.get(key) or KOMPANHA
from django.urls import reverse
from django.views.generic import DetailView

from core.views import (
    CreateRecordView, DeleteRecordView, ModuleMixin, SearchListView, UpdateRecordView,
)

from .forms import AtividadeForm, FatinForm, KompanhaForm, NegosianteForm
from .models import Atividade, PostuAdministrativo, Kompanha, Negosiante
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.urls import reverse
from django.views.generic import CreateView, DetailView


# ───────────── Kompañia ─────────────
class KompanhaListView(SearchListView):
    model = Kompanha
    menu = "kompanha"
    page_title = "Lista kompañia"
    search_fields = [
        "naran_kompanha", "nu_tin", "negosiante__naran_negosiante",
        "atividade__atividade", "fatin__postu", "fatin__suco", "fatin__aldeia",
    ]

    def get_queryset(self):
        return super().get_queryset().select_related("negosiante", "fatin", "atividade")


class KompanhaDetailView(ModuleMixin, DetailView):
    model = Kompanha
    menu = "kompanha"
    page_title = "Detalle kompañia"

    def get_queryset(self):
        return super().get_queryset().select_related("negosiante", "fatin", "atividade")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ekipamentos = list(self.object.ekipamentos.prefetch_related("presu_adisional"))
        materias = list(self.object.materias_primas.prefetch_related("presu_adisional"))
        produsaun = list(self.object.produsaun.prefetch_related("presu_adisional"))
        ctx.update(
            ekipamentos=ekipamentos,
            materias=materias,
            total_ekipamentu=sum(e.total_ano for e in ekipamentos),
            total_materia=sum(m.total_prod_ano for m in materias),
            produsaun=produsaun,
            total_produsaun=sum(p.total_prod_ano for p in produsaun),
        )
        return ctx


class KompanhaCreateView(CreateRecordView):
    model = Kompanha
    form_class = KompanhaForm
    menu = "kompanha"
    page_title = "Aumenta kompañia"


class KompanhaUpdateView(UpdateRecordView):
    model = Kompanha
    form_class = KompanhaForm
    menu = "kompanha"
    page_title = "Edita kompañia"


class KompanhaDeleteView(DeleteRecordView):
    model = Kompanha
    menu = "kompanha"
    page_title = "Hamoos kompañia"

    def get_success_url(self):
        return reverse("kompanha:list")


# ───────────── Dadus baze (Negosiante, Fatin, Atividade) ─────────────
class MasterMixin:
    """Konfigurasaun hanesan ba dadus baze; template generiku iha kompanha/master_*.html."""

    url_prefix = ""   # ex: "kompanha:negosiante"
    singular = ""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        p = self.url_prefix
        ctx.update(
            singular=self.singular,
            url_list=f"{p}_list",
            url_create=f"{p}_create",
            url_update=f"{p}_update",
            url_delete=f"{p}_delete",
        )
        return ctx

    def get_success_url(self):
        return reverse(f"{self.url_prefix}_list")


class MasterListView(MasterMixin, SearchListView):
    template_name = "kompanha/master_list.html"
    columns = ()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["columns"] = self.columns
        return ctx


class MasterCreateView(MasterMixin, CreateRecordView):
    template_name = "kompanha/master_form.html"


class MasterUpdateView(MasterMixin, UpdateRecordView):
    template_name = "kompanha/master_form.html"


class MasterDeleteView(MasterMixin, DeleteRecordView):
    template_name = "kompanha/master_confirm_delete.html"


# Negosiante
class NegosianteListView(MasterListView):
    model = Negosiante
    menu = "negosiante"
    page_title = "Lista negosiante"
    singular = "Negosiante"
    url_prefix = "kompanha:negosiante"
    search_fields = ["naran_negosiante"]
    columns = [("Naran Negosiante", "naran_negosiante")]


class NegosianteCreateView(MasterCreateView):
    model = Negosiante
    form_class = NegosianteForm
    menu = "negosiante"
    page_title = "Aumenta negosiante"
    singular = "Negosiante"
    url_prefix = "kompanha:negosiante"


class NegosianteUpdateView(MasterUpdateView):
    model = Negosiante
    form_class = NegosianteForm
    menu = "negosiante"
    page_title = "Edita negosiante"
    singular = "Negosiante"
    url_prefix = "kompanha:negosiante"


class NegosianteDeleteView(MasterDeleteView):
    model = Negosiante
    menu = "negosiante"
    page_title = "Hamoos negosiante"
    singular = "Negosiante"
    url_prefix = "kompanha:negosiante"


# Fatin
class FatinListView(MasterListView):
    model = PostuAdministrativo
    menu = "fatin"
    page_title = "Lista fatin"
    singular = "Fatin"
    url_prefix = "kompanha:fatin"
    search_fields = ["postu", "suco", "aldeia"]
    columns = [("Postu Administrativu", "postu"), ("Suku", "suco"), ("Aldeia", "aldeia")]


class FatinCreateView(MasterCreateView):
    model = PostuAdministrativo
    form_class = FatinForm
    menu = "fatin"
    page_title = "Aumenta fatin"
    singular = "Fatin"
    url_prefix = "kompanha:fatin"


class FatinUpdateView(MasterUpdateView):
    model = PostuAdministrativo
    form_class = FatinForm
    menu = "fatin"
    page_title = "Edita fatin"
    singular = "Fatin"
    url_prefix = "kompanha:fatin"


class FatinDeleteView(MasterDeleteView):
    model = PostuAdministrativo
    menu = "fatin"
    page_title = "Hamoos fatin"
    singular = "Fatin"
    url_prefix = "kompanha:fatin"


# Atividade
class AtividadeListView(MasterListView):
    model = Atividade
    menu = "atividade"
    page_title = "Lista atividade"
    singular = "Atividade"
    url_prefix = "kompanha:atividade"
    search_fields = ["atividade"]
    columns = [("Atividade", "atividade")]


class AtividadeCreateView(MasterCreateView):
    model = Atividade
    form_class = AtividadeForm
    menu = "atividade"
    page_title = "Aumenta atividade"
    singular = "Atividade"
    url_prefix = "kompanha:atividade"


class AtividadeUpdateView(MasterUpdateView):
    model = Atividade
    form_class = AtividadeForm
    menu = "atividade"
    page_title = "Edita atividade"
    singular = "Atividade"
    url_prefix = "kompanha:atividade"


class AtividadeDeleteView(MasterDeleteView):
    model = Atividade
    menu = "atividade"
    page_title = "Hamoos atividade"
    singular = "Atividade"
    url_prefix = "kompanha:atividade"
    
    
class QuickCreateView(LoginRequiredMixin, CreateView):
    """GET: fragmen form untuk modal. POST: 201 + JSON {id, label}, atau 400 + form berisi error."""

    template_name = "kompanha/quick_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["auto_id"] = "quick_%s"  # hindari ID bentrok dengan form utama
        return kwargs

    def form_valid(self, form):
        obj = form.save()
        return JsonResponse({"id": obj.pk, "label": str(obj)}, status=201)

    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(form=form), status=400)


class NegosianteQuickCreateView(QuickCreateView):
    model = Negosiante
    form_class = NegosianteForm


class FatinQuickCreateView(QuickCreateView):
    model = PostuAdministrativo
    form_class = FatinForm

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, DecimalField, F, Q, Sum
from django.db.models.deletion import ProtectedError
from django.db.models import Count, Q, Sum
from django.shortcuts import redirect
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView
from produsaun.models import Produsaun

from ekipamentos.models import Ekipamentos
from kompanha.models import Atividade, Kompanha
from materia_prima.models import MateriaPrima
from core.finance import chart_data, yearly_summary

class ModuleMixin(LoginRequiredMixin):
    """Hotu view tenke login no hatene menu sidebar ne'ebé ativu."""

    menu = ""
    page_title = ""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["menu"] = self.menu
        ctx["page_title"] = self.page_title
        return ctx


class SearchListView(ModuleMixin, ListView):
    paginate_by = 10
    search_fields = ()

    def get_search_term(self):
        return self.request.GET.get("q", "").strip()

    def get_queryset(self):
        qs = super().get_queryset()
        term = self.get_search_term()
        if term and self.search_fields:
            cond = Q()
            for name in self.search_fields:
                cond |= Q(**{f"{name}__icontains": term})
            qs = qs.filter(cond)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop("page", None)
        ctx["q"] = self.get_search_term()
        ctx["query_string"] = params.urlencode()
        return ctx


class CreateRecordView(ModuleMixin, SuccessMessageMixin, CreateView):
    success_message = "Dadus rai ona ho susesu."


class UpdateRecordView(ModuleMixin, SuccessMessageMixin, UpdateView):
    success_message = "Dadus atualiza ona ho susesu."


class DeleteRecordView(ModuleMixin, DeleteView):
    def form_valid(self, form):
        success_url = self.get_success_url()
        try:
            self.object.delete()
        except ProtectedError:
            messages.error(
                self.request,
                "Dadus ne'e labele hamoos tanba seidauk uza hela iha dadus seluk.",
            )
        else:
            messages.success(self.request, "Dadus hamoos ona.")
        return redirect(success_url)


def _total(model, unit_field):
    expr = Sum(F(unit_field) * F("presu"), output_field=DecimalField(max_digits=20, decimal_places=2))
    return model.objects.aggregate(t=expr)["t"] or 0


class DashboardView(ModuleMixin, TemplateView):
    template_name = "core/dashboard.html"
    menu = "dashboard"
    page_title = "Painél prinsipál"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        stats = list(Atividade.objects.annotate(total=Count("kompanha")).order_by("-total", "atividade")[:6])
        peak = max((a.total for a in stats), default=0) or 1
        for a in stats:
            a.pct = round(a.total * 100 / peak)
        ctx.update(
            total_kompanha=Kompanha.objects.count(),
            total_ekipamentu=Ekipamentos.objects.count(),
            total_materia=MateriaPrima.objects.count(),
            valor_ekipamentu=Ekipamentos.objects.aggregate(t=Sum("total_ano"))["t"] or 0,
            valor_materia=MateriaPrima.objects.aggregate(t=Sum("total_prod_ano"))["t"] or 0,
            total_produsaun=Produsaun.objects.count(),
            valor_produsaun=Produsaun.objects.aggregate(t=Sum("total_prod_ano"))["t"] or 0,
            kompanha_foun=Kompanha.objects.select_related("atividade", "postu_adm").order_by("-id")[:5],
            atividade_stats=stats,
        )
        return ctx

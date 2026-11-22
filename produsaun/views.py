from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView

from core.views import CreateRecordView, DeleteRecordView, SearchListView, UpdateRecordView

from .forms import ProdusaunForm, ProdusaunPresuForm
from .models import Produsaun, ProdusaunPresu


class ProdusaunListView(SearchListView):
    model = Produsaun
    menu = "produsaun"
    page_title = "Lista produsaun"
    search_fields = ["tipos_prod", "merkadu_lokal", "kompanha__naran_kompanha", "obs"]

    def get_queryset(self):
        return super().get_queryset().select_related("kompanha").prefetch_related("presu_adisional")


class ProdusaunCreateView(CreateRecordView):
    model = Produsaun
    form_class = ProdusaunForm
    menu = "produsaun"
    page_title = "Aumenta produsaun"
    success_url = reverse_lazy("produsaun:list")

    def get_initial(self):
        initial = super().get_initial()
        kompanha = self.request.GET.get("kompanha")  # husi butaun iha detalle kompañia
        if kompanha:
            initial["kompanha"] = kompanha
        return initial


class ProdusaunUpdateView(UpdateRecordView):
    model = Produsaun
    form_class = ProdusaunForm
    menu = "produsaun"
    page_title = "Edita produsaun"
    success_url = reverse_lazy("produsaun:list")


class ProdusaunDeleteView(DeleteRecordView):
    model = Produsaun
    menu = "produsaun"
    page_title = "Hamoos produsaun"
    success_url = reverse_lazy("produsaun:list")


# ───────────── Presu adisionál ─────────────
class PresuCreateView(LoginRequiredMixin, CreateView):
    """Modal: GET = fragmentu form; POST = 201 + JSON, ka 400 + form ho error."""

    model = ProdusaunPresu
    form_class = ProdusaunPresuForm
    template_name = "kompanha/quick_form.html"  # fragmentu form jenerikú

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        produsaun = get_object_or_404(Produsaun, pk=self.kwargs["pk"])
        kwargs["instance"] = ProdusaunPresu(produsaun=produsaun)
        kwargs["auto_id"] = "quick_%s"
        return kwargs

    def form_valid(self, form):
        obj = form.save()
        return JsonResponse({"id": obj.pk, "label": str(obj)}, status=201)

    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(form=form), status=400)


class PresuDeleteView(DeleteRecordView):
    model = ProdusaunPresu
    menu = "produsaun"
    page_title = "Hamoos presu adisionál"
    success_url = reverse_lazy("produsaun:list")
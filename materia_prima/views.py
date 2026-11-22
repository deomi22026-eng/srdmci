from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView

from core.views import CreateRecordView, DeleteRecordView, SearchListView, UpdateRecordView

from .forms import MateriaPrimaForm, MateriaPrimaPresuForm
from .models import MateriaPrima, MateriaPrimaPresu


class MateriaPrimaListView(SearchListView):
    model = MateriaPrima
    menu = "materia"
    page_title = "Lista matéria prima"
    search_fields = ["tipo_materia", "origin_materia", "kompanha__naran_kompanha", "obs"]

    def get_queryset(self):
        return super().get_queryset().select_related("kompanha").prefetch_related("presu_adisional")


class MateriaPrimaCreateView(CreateRecordView):
    model = MateriaPrima
    form_class = MateriaPrimaForm
    menu = "materia"
    page_title = "Aumenta matéria prima"
    success_url = reverse_lazy("materia_prima:list")

    def get_initial(self):
        initial = super().get_initial()
        kompanha = self.request.GET.get("kompanha")
        if kompanha:
            initial["kompanha"] = kompanha
        return initial


class MateriaPrimaUpdateView(UpdateRecordView):
    model = MateriaPrima
    form_class = MateriaPrimaForm
    menu = "materia"
    page_title = "Edita matéria prima"
    success_url = reverse_lazy("materia_prima:list")


class MateriaPrimaDeleteView(DeleteRecordView):
    model = MateriaPrima
    menu = "materia"
    page_title = "Hamoos matéria prima"
    success_url = reverse_lazy("materia_prima:list")


# ───────────── Presu adisionál ─────────────
class PresuCreateView(LoginRequiredMixin, CreateView):
    """Modal: GET = fragmentu form; POST = 201 + JSON, ka 400 + form ho error."""

    model = MateriaPrimaPresu
    form_class = MateriaPrimaPresuForm
    template_name = "kompanha/quick_form.html"  # fragmentu form jenerikú

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        materia = get_object_or_404(MateriaPrima, pk=self.kwargs["pk"])
        kwargs["instance"] = MateriaPrimaPresu(materia=materia)
        kwargs["auto_id"] = "quick_%s"
        return kwargs

    def form_valid(self, form):
        obj = form.save()
        return JsonResponse({"id": obj.pk, "label": str(obj)}, status=201)

    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(form=form), status=400)


class PresuDeleteView(DeleteRecordView):
    model = MateriaPrimaPresu
    menu = "materia"
    page_title = "Hamoos presu adisionál"
    success_url = reverse_lazy("materia_prima:list")
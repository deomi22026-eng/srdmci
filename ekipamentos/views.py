from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView

from core.views import CreateRecordView, DeleteRecordView, SearchListView, UpdateRecordView

from .forms import EkipamentosForm, EkipamentosPresuForm
from .models import Ekipamentos, EkipamentosPresu


class EkipamentosListView(SearchListView):
    model = Ekipamentos
    menu = "ekipamentos"
    page_title = "Lista ekipamentu"
    search_fields = ["deskrisaun_ekip", "kompanha__naran_kompanha", "obs"]

    def get_queryset(self):
        return super().get_queryset().select_related("kompanha").prefetch_related("presu_adisional")


class EkipamentosCreateView(CreateRecordView):
    model = Ekipamentos
    form_class = EkipamentosForm
    menu = "ekipamentos"
    page_title = "Aumenta ekipamentu"
    success_url = reverse_lazy("ekipamentos:list")

    def get_initial(self):
        initial = super().get_initial()
        kompanha = self.request.GET.get("kompanha")  # husi butaun iha detalle kompañia
        if kompanha:
            initial["kompanha"] = kompanha
        return initial


class EkipamentosUpdateView(UpdateRecordView):
    model = Ekipamentos
    form_class = EkipamentosForm
    menu = "ekipamentos"
    page_title = "Edita ekipamentu"
    success_url = reverse_lazy("ekipamentos:list")


class EkipamentosDeleteView(DeleteRecordView):
    model = Ekipamentos
    menu = "ekipamentos"
    page_title = "Hamoos ekipamentu"
    success_url = reverse_lazy("ekipamentos:list")
    
    
class PresuCreateView(LoginRequiredMixin, CreateView):
    """Modal: GET = fragmen form; POST = 201 + JSON, atau 400 + form berisi error."""

    model = EkipamentosPresu
    form_class = EkipamentosPresuForm
    template_name = "kompanha/quick_form.html"  # fragmen form generik

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        ekipamentu = get_object_or_404(Ekipamentos, pk=self.kwargs["pk"])
        kwargs["instance"] = EkipamentosPresu(ekipamentos=ekipamentu)
        kwargs["auto_id"] = "quick_%s"
        return kwargs

    def form_valid(self, form):
        obj = form.save()
        return JsonResponse({"id": obj.pk, "label": str(obj)}, status=201)

    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(form=form), status=400)


class PresuDeleteView(DeleteRecordView):
    model = EkipamentosPresu
    template_name = "ekipamentos/ekipamentos_confirm_delete.html"
    menu = "ekipamentos"
    page_title = "Hamoos presu adisionál"
    success_url = reverse_lazy("ekipamentos:list")

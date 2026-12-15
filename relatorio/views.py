from urllib.parse import urlencode

from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.views import View
from django.views.generic import TemplateView

from core.views import DiretorRequiredMixin, is_diretor
from kompanha.models import Atividade, Kompanha

from . import services
from .exporters import build_kompanha_workbook, build_workbook
from .modules import MODULES, get_module

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


class RelatorioView(LoginRequiredMixin, TemplateView):
    """Pájina relatóriu: uzuáriu hotu bele hare. Imprime/Excel ba Diretor deit."""

    template_name = "relatorio/index.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        mod = get_module(self.request.GET.get("modul"))
        flt = services.Filters(self.request.GET)

        if mod.key == "kompanha":
            # Spreadsheet layout
            groups = services.grouped_kompanha(mod, flt)
            ctx.update(
                is_sheet=True,
                groups=groups,
                count=sum(len(items) for _, items in groups),
            )
        else:
            report = services.run(mod, flt)
            ctx.update(
                is_sheet=False,
                columns=report.columns,
                rows=services.display_rows(report),
                totals_row=services.display_totals(report),
                count=len(report.rows),
            )

        ctx.update(
            menu="relatorio",
            page_title="Relatóriu",
            is_diretor=is_diretor(self.request.user),
            modules=list(MODULES.values()),
            mod=mod,
            flt=flt,
            overview=services.overview(flt),
            kompanhas=Kompanha.objects.order_by("naran_kompanha").only("id", "naran_kompanha"),
            atividades=Atividade.objects.all(),
            base_qs=urlencode(flt.querydict()),
        )
        return ctx


class RelatorioExcelView(DiretorRequiredMixin, View):
    def get(self, request):
        mod = get_module(request.GET.get("modul"))
        flt = services.Filters(request.GET)

        if mod.key == "kompanha":
            wb = build_kompanha_workbook(services.grouped_kompanha(mod, flt))
        else:
            kompanha_name = None
            if flt.kompanha:
                kompanha_name = (
                    Kompanha.objects.filter(pk=flt.kompanha)
                    .values_list("naran_kompanha", flat=True).first()
                )
            atividade_label = None
            if flt.atividade:
                atividade_label = ", ".join(
                    Atividade.objects.filter(pk__in=flt.atividade).values_list("atividade", flat=True)
                )
            report = services.run(mod, flt)
            wb = build_workbook(mod, flt, report, kompanha_name, atividade_label)

        response = HttpResponse(content_type=XLSX)
        response["Content-Disposition"] = (
            f'attachment; filename="relatoriu_{mod.key}_{flt.file_suffix}.xlsx"'
        )
        wb.save(response)
        return response
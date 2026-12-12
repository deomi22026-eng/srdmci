from django.urls import path

from . import views

app_name = "relatorio"

urlpatterns = [
    path("", views.RelatorioView.as_view(), name="index"),
    path("excel/", views.RelatorioExcelView.as_view(), name="excel"),
]
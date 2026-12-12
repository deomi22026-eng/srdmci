from django.urls import path

from . import views as v

app_name = "kompanha"

urlpatterns = [
    # Kompañia
    path("", v.KompanhaListView.as_view(), name="list"),
    path("foun/", v.KompanhaCreateView.as_view(), name="create"),
    path("<int:pk>/", v.KompanhaDetailView.as_view(), name="detail"),
    path("<int:pk>/edita/", v.KompanhaUpdateView.as_view(), name="update"),
    path("<int:pk>/hamoos/", v.KompanhaDeleteView.as_view(), name="delete"),
    # Negosiante
    path("negosiante/", v.NegosianteListView.as_view(), name="negosiante_list"),
    path("negosiante/foun/", v.NegosianteCreateView.as_view(), name="negosiante_create"),
    path("negosiante/<int:pk>/edita/", v.NegosianteUpdateView.as_view(), name="negosiante_update"),
    path("negosiante/<int:pk>/hamoos/", v.NegosianteDeleteView.as_view(), name="negosiante_delete"),
    path("negosiante/rapidu/", v.NegosianteQuickCreateView.as_view(), name="negosiante_quick"),
    path("atividade/rapidu/", v.AtividadeQuickCreateView.as_view(), name="atividade_quick"),
    # Fatin
    path("fatin/", v.FatinListView.as_view(), name="fatin_list"),
    path("fatin/foun/", v.FatinCreateView.as_view(), name="fatin_create"),
    path("fatin/<int:pk>/edita/", v.FatinUpdateView.as_view(), name="fatin_update"),
    path("fatin/<int:pk>/hamoos/", v.FatinDeleteView.as_view(), name="fatin_delete"),
    path("fatin/rapidu/", v.FatinQuickCreateView.as_view(), name="fatin_quick"),
    # Atividade
    path("atividade/", v.AtividadeListView.as_view(), name="atividade_list"),
    path("atividade/foun/", v.AtividadeCreateView.as_view(), name="atividade_create"),
    path("atividade/<int:pk>/edita/", v.AtividadeUpdateView.as_view(), name="atividade_update"),
    path("atividade/<int:pk>/hamoos/", v.AtividadeDeleteView.as_view(), name="atividade_delete"),
    
    path("negosiante/quick/", v.NegosianteQuickCreateView.as_view(), name="negosiante_quick"),
    path("fatin/quick/", v.FatinQuickCreateView.as_view(), name="fatin_quick"),
]

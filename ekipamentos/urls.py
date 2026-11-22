from django.urls import path

from . import views as v

app_name = "ekipamentos"

urlpatterns = [
    path("", v.EkipamentosListView.as_view(), name="list"),
    path("foun/", v.EkipamentosCreateView.as_view(), name="create"),
    path("<int:pk>/edita/", v.EkipamentosUpdateView.as_view(), name="update"),
    path("<int:pk>/hamoos/", v.EkipamentosDeleteView.as_view(), name="delete"),
    path("<int:pk>/presu/foun/", v.PresuCreateView.as_view(), name="presu_create"),
    path("presu/<int:pk>/hamoos/", v.PresuDeleteView.as_view(), name="presu_delete"),
]

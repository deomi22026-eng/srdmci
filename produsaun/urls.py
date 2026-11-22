from django.urls import path

from . import views as v

app_name = "produsaun"

urlpatterns = [
    path("", v.ProdusaunListView.as_view(), name="list"),
    path("foun/", v.ProdusaunCreateView.as_view(), name="create"),
    path("<int:pk>/edita/", v.ProdusaunUpdateView.as_view(), name="update"),
    path("<int:pk>/hamoos/", v.ProdusaunDeleteView.as_view(), name="delete"),
    path("<int:pk>/presu/foun/", v.PresuCreateView.as_view(), name="presu_create"),
    path("presu/<int:pk>/hamoos/", v.PresuDeleteView.as_view(), name="presu_delete"),
]
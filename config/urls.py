from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from core.forms import LoginForm

admin.site.site_header = "Rejistu Kompañia · Admin"
admin.site.site_title = "Rejistu Kompañia"
admin.site.index_title = "Jestaun dadus"

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "tama/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            authentication_form=LoginForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("sai/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("core.urls")),
    path("kompanha/", include("kompanha.urls")),
    path("ekipamentu/", include("ekipamentos.urls")),
    path("materia-prima/", include("materia_prima.urls")),
    path("produsaun/", include("produsaun.urls")),
    path("relatorio/", include("relatorio.urls")),
]

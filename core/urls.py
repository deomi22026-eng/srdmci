from django.urls import path

from .views import DashboardView
from core import views

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("uzuariu/", views.UserCreateView.as_view(), name="users"),
    path("perfil/", views.ProfileView.as_view(), name="profile"),
]

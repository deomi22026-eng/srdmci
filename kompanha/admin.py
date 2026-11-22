from django.contrib import admin

from .models import Atividade, PostuAdministrativo, Kompanha, Negosiante


@admin.register(Negosiante)
class NegosianteAdmin(admin.ModelAdmin):
    search_fields = ["naran_negosiante"]


@admin.register(PostuAdministrativo)
class FatinAdmin(admin.ModelAdmin):
    list_display = ["postu", "suco"]
    search_fields = ["postu", "suco"]


@admin.register(Atividade)
class AtividadeAdmin(admin.ModelAdmin):
    search_fields = ["atividade"]


@admin.register(Kompanha)
class KompanhaAdmin(admin.ModelAdmin):
    list_display = ["naran_kompanha", "nu_tin", "negosiante", "atividade", "postu_adm"]
    list_filter = ["atividade"]
    search_fields = ["naran_kompanha", "nu_tin", "negosiante__naran_negosiante"]

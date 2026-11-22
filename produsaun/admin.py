from django.contrib import admin

from .models import Produsaun, ProdusaunPresu


class ProdusaunPresuInline(admin.TabularInline):
    model = ProdusaunPresu
    extra = 0
    fields = ["total_unit", "presu", "total", "obs"]
    readonly_fields = ["total"]


@admin.register(Produsaun)
class ProdusaunAdmin(admin.ModelAdmin):
    list_display = ["tipos_prod", "merkadu_lokal", "kompanha", "suportasaun", "total_unit", "presu", "total_prod_ano"]
    list_filter = ["suportasaun"]
    search_fields = ["tipos_prod", "merkadu_lokal", "kompanha__naran_kompanha"]
    readonly_fields = ["total_prod_ano"]
    inlines = [ProdusaunPresuInline]
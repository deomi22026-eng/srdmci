from django.contrib import admin

from .models import Ekipamentos, EkipamentosPresu


class EkipamentosPresuInline(admin.TabularInline):
    model = EkipamentosPresu
    extra = 0
    fields = ["total_unit", "presu", "total", "obs"]
    readonly_fields = ["total"]


@admin.register(Ekipamentos)
class EkipamentosAdmin(admin.ModelAdmin):
    list_display = ["deskrisaun_ekip", "kompanha", "total_unit", "presu", "total_ano"]
    search_fields = ["deskrisaun_ekip", "kompanha__naran_kompanha"]
    readonly_fields = ["total_ano"]
    inlines = [EkipamentosPresuInline]
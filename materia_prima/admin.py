from django.contrib import admin

from .models import MateriaPrima, MateriaPrimaPresu


class MateriaPrimaPresuInline(admin.TabularInline):
    model = MateriaPrimaPresu
    extra = 0
    fields = ["unit", "presu", "total", "obs"]
    readonly_fields = ["total"]


@admin.register(MateriaPrima)
class MateriaPrimaAdmin(admin.ModelAdmin):
    list_display = ["tipo_materia", "origin_materia", "kompanha", "unit", "presu", "total_prod_ano"]
    list_filter = ["origin_materia"]
    search_fields = ["tipo_materia", "kompanha__naran_kompanha"]
    readonly_fields = ["total_prod_ano"]
    inlines = [MateriaPrimaPresuInline]
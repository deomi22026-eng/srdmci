from django.contrib import admin

from .models import DetallaDokumento, TipoDokumentu


@admin.register(TipoDokumentu)
class TipoDokumentuAdmin(admin.ModelAdmin):
    list_display = ("dokumento", "presiza_ministeriu")
    list_filter = ("presiza_ministeriu",)
    search_fields = ("dokumento",)


@admin.register(DetallaDokumento)
class DetallaDokumentoAdmin(admin.ModelAdmin):
    list_display = ("kompanha", "tipu_doc", "ministeriu", "no_doc", "data_fo_sai", "data_expira")
    list_filter = ("tipu_doc",)
    search_fields = ("no_doc", "ministeriu", "kompanha__naran_kompanha")
    autocomplete_fields = ("kompanha",)
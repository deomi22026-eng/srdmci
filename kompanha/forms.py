from datetime import date

from django import forms
from django.urls import reverse

from core.forms import BootstrapModelForm

from .models import Atividade, PostuAdministrativo, Kompanha, Negosiante


class NegosianteForm(BootstrapModelForm):
    class Meta:
        model = Negosiante
        fields = ["naran_negosiante"]


class FatinForm(BootstrapModelForm):
    class Meta:
        model = PostuAdministrativo
        fields = ["postu", "suco"]


class AtividadeForm(BootstrapModelForm):
    class Meta:
        model = Atividade
        fields = ["atividade"]
        error_messages = {"atividade": {"unique": "Atividade ne'e iha ona."}}


class KompanhaForm(BootstrapModelForm):
    rai = forms.ChoiceField(
        label="Rai", required=False,
        choices=Kompanha.RAI_CHOICES,
        widget=forms.RadioSelect,
    )
    kons_uma = forms.ChoiceField(
        label="Konstrusaun Uma", required=False,
        choices=Kompanha.KONS_UMA_CHOICES,
        widget=forms.RadioSelect,
    )
    LAT_RANGE = (-9.55, -8.05)
    LNG_RANGE = (124.0, 127.4)

    class Meta:
        model = Kompanha
        fields = [
            "naran_kompanha", "nu_tin", "tinan", "nu_kontaktu",
            "negosiante", "postu_adm", "aldeia", "atividade",
            "rai", "kons_uma",
            "latitude", "longitude", "obs",
        ]
        widgets = {
            "tinan": forms.TextInput(attrs={
                "inputmode": "numeric", "maxlength": 4,
                "pattern": "[0-9]{4}", "placeholder": "2020",
            }),
            "obs": forms.Textarea(attrs={"rows": 3}),
            "latitude": forms.NumberInput(attrs={"step": "any", "placeholder": "-8.556900"}),
            "longitude": forms.NumberInput(attrs={"step": "any", "placeholder": "125.560300"}),
        }
        error_messages = {"nu_tin": {"unique": "Nu. TIN ne'e rejistu ona ba kompañia seluk."}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("rai", "kons_uma"):
            self.fields[name].widget.attrs["class"] = "form-check-input"
        self.fields["negosiante"].empty_label = "Hili negosiante"
        self.fields["postu_adm"].widget.attrs.update({
            "data-use-select2": "true",
            "data-placeholder": "Postu - Suco",
        })
        self.fields["atividade"].empty_label = "Hili atividade"
        self.quick_add = {
            "negosiante": {
                "url": reverse("kompanha:negosiante_quick"),
                "title": "Rejistu negosiante foun",
                "label": "negosiante",
            },
            "postu_adm": {
                "url": reverse("kompanha:fatin_quick"),
                "title": "Rejistu fatin foun",
                "label": "Postu-Suco",
            },
            "atividade": {
                "url": reverse("kompanha:atividade_quick"),
                "title": "Rejistu atividade foun",
                "label": "atividade",
            },
        }

    def clean(self):
        data = super().clean()
        lat, lng = data.get("latitude"), data.get("longitude")
        if (lat is None) != (lng is None):
            raise forms.ValidationError("Latitude no longitude tenke prense hamutuk.")
        if lat is not None:
            if not (self.LAT_RANGE[0] <= lat <= self.LAT_RANGE[1] and
                    self.LNG_RANGE[0] <= lng <= self.LNG_RANGE[1]):
                raise forms.ValidationError("Koordenada ne'e iha li'ur husi Timor-Leste.")
        return data

    def clean_tinan(self):
        value = (self.cleaned_data.get("tinan") or "").strip()
        if not value.isdigit() or len(value) != 4:
            raise forms.ValidationError("Hakerek tinan ho digitu 4 (ex: 2020).")
        if not (1900 <= int(value) <= date.today().year):
            raise forms.ValidationError(f"Tinan tenke entre 1900 no {date.today().year}.")
        return value
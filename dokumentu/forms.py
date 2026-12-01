from django import forms
from django.forms import inlineformset_factory

from core.forms import BootstrapModelForm
from kompanha.models import Kompanha
from .models import DetallaDokumento, TipoDokumentu


class DokumentuInlineForm(BootstrapModelForm):
    class Meta:
        model = DetallaDokumento
        fields = ["tipu_doc", "ministeriu", "no_doc", "data_hahu", "data_expira", "obs"]
        widgets = {
            "ministeriu": forms.TextInput(attrs={"placeholder": "Ex: Ministériu Saúde"}),
            "data_hahu": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "data_expira": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "obs": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["tipu_doc"].queryset = TipoDokumentu.objects.all()
        self.fields["tipu_doc"].empty_label = "Hili tipu dokumentu"
        ids = TipoDokumentu.objects.filter(presiza_ministeriu=True).values_list("pk", flat=True)
        self.fields["tipu_doc"].widget.attrs["data-need-ministeriu"] = ",".join(map(str, ids))


DokumentuFormSet = inlineformset_factory(
    Kompanha, DetallaDokumento,
    form=DokumentuInlineForm,
    extra=1,
    can_delete=True,
)
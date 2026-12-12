from django import forms
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet, inlineformset_factory

from core.forms import BootstrapModelForm
from kompanha.models import Kompanha
from .models import DetallaDokumento, TipoDokumentu


class DokumentuInlineForm(BootstrapModelForm):
    class Meta:
        model = DetallaDokumento
        fields = ["tipu_doc", "ministeriu", "no_doc", "data_fo_sai", "data_expira", "obs"]
        widgets = {
            "ministeriu": forms.TextInput(attrs={"placeholder": "Ex: Ministériu Saúde"}),
            "data_fo_sai": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "data_expira": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "obs": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, used_types=None, **kwargs):
        super().__init__(*args, **kwargs)

        # Saved rows keep their own type; everything already saved is hidden elsewhere.
        used = set(used_types or [])
        own = self.instance.tipu_doc_id if self.instance and self.instance.pk else None
        hidden = used - {own}

        self.fields["tipu_doc"].queryset = TipoDokumentu.objects.exclude(pk__in=hidden)
        self.fields["tipu_doc"].empty_label = "Hili tipu dokumentu"

        # Keep the ministériu rule for ALL types, not only the visible ones
        ids = TipoDokumentu.objects.filter(presiza_ministeriu=True).values_list("pk", flat=True)
        self.fields["tipu_doc"].widget.attrs["data-need-ministeriu"] = ",".join(map(str, ids))


class BaseDokumentuFormSet(BaseInlineFormSet):
    def _saved_type_ids(self):
        if hasattr(self, "_used_cache"):
            return self._used_cache

        used = set()
        if self.instance is not None and self.instance.pk:
            rows = list(self.instance.dokumentus.values_list("pk", "tipu_doc_id"))
            deleted = set()
            if self.is_bound:
                # Rows ticked for deletion in this POST free their type again
                for i in range(self.initial_form_count()):
                    key = self.add_prefix(i)
                    if self.data.get(f"{key}-DELETE"):
                        try:
                            deleted.add(int(self.data.get(f"{key}-id")))
                        except (TypeError, ValueError):
                            pass
            used = {tipu for pk, tipu in rows if pk not in deleted}
            # Saved rows must still show their own type, handled in the form
            if self.is_bound:
                used |= {tipu for pk, tipu in rows if pk not in deleted}

        self._used_cache = used
        return used

    def get_form_kwargs(self, index):
        kwargs = super().get_form_kwargs(index)
        kwargs["used_types"] = self._saved_type_ids()
        return kwargs

    def clean(self):
        super().clean()
        if any(self.errors):
            return
        seen = set()
        for form in self.forms:
            cd = getattr(form, "cleaned_data", None)
            if not cd or cd.get("DELETE"):
                continue
            tipu = cd.get("tipu_doc")
            if not tipu:
                continue
            if tipu.pk in seen:
                raise ValidationError(f"Dokumentu '{tipu}' seleksiona dala rua. Tipu ida-ida bele uza dala ida de'it.")
            seen.add(tipu.pk)


DokumentuFormSet = inlineformset_factory(
    Kompanha, DetallaDokumento,
    form=DokumentuInlineForm,
    formset=BaseDokumentuFormSet,
    extra=1,
    can_delete=True,
)
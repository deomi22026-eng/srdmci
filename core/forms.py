from django import forms
from django.contrib.auth.forms import AuthenticationForm

REQUIRED = "Kampu ne'e presiza prense."

ERROR_MESSAGES = {
    "required": REQUIRED,
    "invalid": "Valór ne'ebé tama la loos.",
    "invalid_choice": "Hili opsaun ida ne'ebé loos.",
    "max_digits": "Numeru barak liu (maksimu %(max)s dígitu).",
    "max_decimal_places": "Maksimu %(max)s dígitu depois vírgula.",
    "max_whole_digits": "Maksimu %(max)s dígitu molok vírgula.",
}


class BootstrapModelForm(forms.ModelForm):
    """ModelForm ho class Bootstrap no mensajen error iha Tetun."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                css = "form-check-input"
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                css = "form-select"
            else:
                css = "form-control"
            widget.attrs["class"] = f"{widget.attrs.get('class', '')} {css}".strip()
            field.error_messages.update(ERROR_MESSAGES)

    def full_clean(self):
        super().full_clean()
        for name in self._errors or {}:
            if name in self.fields:
                widget = self.fields[name].widget
                widget.attrs["class"] = f"{widget.attrs.get('class', '')} is-invalid".strip()


class LoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Naran uza-na'in ka liafuan-pase la loos.",
        "inactive": "Konta ne'e la ativu.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Naran uza-na'in"
        self.fields["password"].label = "Liafuan-pase"
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
            field.error_messages["required"] = REQUIRED
        self.fields["username"].widget.attrs.update(autofocus=True, autocomplete="username")

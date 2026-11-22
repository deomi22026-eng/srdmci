from core.forms import BootstrapModelForm

from .models import MateriaPrima, MateriaPrimaPresu


class MateriaPrimaForm(BootstrapModelForm):
    class Meta:
        model = MateriaPrima
        fields = ["kompanha", "tipo_materia", "origin_materia", "unit", "presu", "obs"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["kompanha"].empty_label = "Hili kompañia"
        self.fields["origin_materia"].choices = [("", "Hili orijen")] + list(MateriaPrima.ORIJEN)


class MateriaPrimaPresuForm(BootstrapModelForm):
    class Meta:
        model = MateriaPrimaPresu
        fields = ["unit", "presu", "obs"]
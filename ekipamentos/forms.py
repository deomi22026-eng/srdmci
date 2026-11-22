from core.forms import BootstrapModelForm

from .models import Ekipamentos, EkipamentosPresu


class EkipamentosForm(BootstrapModelForm):
    class Meta:
        model = Ekipamentos
        fields = ["kompanha", "deskrisaun_ekip", "total_unit", "presu", "obs"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["kompanha"].empty_label = "Hili kompañia"


class EkipamentosPresuForm(BootstrapModelForm):
    class Meta:
        model = EkipamentosPresu
        fields = ["total_unit", "presu", "obs"]
from core.forms import BootstrapModelForm

from .models import Produsaun, ProdusaunPresu


class ProdusaunForm(BootstrapModelForm):
    class Meta:
        model = Produsaun
        fields = ["kompanha", "tipos_prod", "merkadu_lokal", "suportasaun", "total_unit", "presu", "obs"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["kompanha"].empty_label = "Hili kompañia"


class ProdusaunPresuForm(BootstrapModelForm):
    class Meta:
        model = ProdusaunPresu
        fields = ["total_unit", "presu", "obs"]
from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum
from django.core.validators import MaxValueValidator, MinValueValidator
from core.years import current_year

CENT = Decimal("0.01")


def _dec(value):
    return Decimal(str(value or 0))


class MateriaPrima(models.Model):
    ORIJEN = [
        ("Rai Laran", "Rai Laran"),
        ("Importa Rai Liur", "Importa Rai Liur"),
    ]

    id = models.BigAutoField(primary_key=True)
    tipo_materia = models.CharField("Tipu Matéria Prima", max_length=80)
    origin_materia = models.CharField("Orijen Matéria", max_length=20, choices=ORIJEN)
    unit = models.IntegerField(
        "Total Unit",
        validators=[MinValueValidator(1, message="Valór tenke boot liu ka hanesan %(limit_value)s.")],
    )
    presu = models.DecimalField(
        "Preco", max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0, message="Valór labele negativu.")],
    )
    # total_prod_ano = (unit x presu) + soma presu adisional. Kalkula automátiku iha save().
    total_prod_ano = models.DecimalField(
        "Total Produksaun Ano", max_digits=16, decimal_places=2, default=0, editable=False,
    )
    kompanha = models.ForeignKey(
        "kompanha.Kompanha", on_delete=models.CASCADE,
        related_name="materias_primas", verbose_name="Kompañia",
    )
    obs = models.CharField("Observasaun", max_length=80, blank=True, default="")
    data_rejistu = models.DateTimeField("Data Rejistu", auto_now_add=True, db_index=True)
    tinan = models.PositiveSmallIntegerField(
        "Tinan", default=current_year, db_index=True,
        validators=[MinValueValidator(1900), MaxValueValidator(current_year)],
    )

    class Meta:
        ordering = ["tipo_materia"]
        verbose_name = "Matéria Prima"
        verbose_name_plural = "Matéria Prima sira"

    def __str__(self):
        return self.tipo_materia

    @property
    def total_base(self):
        """Matéria prima prinsipál deit: unit x presu."""
        return (_dec(self.unit) * _dec(self.presu)).quantize(CENT)

    def hitung_total(self):
        total = self.total_base
        if self.pk:
            total += _dec(self.presu_adisional.aggregate(t=Sum("total"))["t"])
        return total.quantize(CENT)

    def save(self, *args, **kwargs):
        self.total_prod_ano = self.hitung_total()
        update_fields = kwargs.get("update_fields")
        if update_fields is not None:
            kwargs["update_fields"] = {*update_fields, "total_prod_ano"}
        super().save(*args, **kwargs)


class MateriaPrimaPresu(models.Model):
    """Unit adisional husi matéria prima hanesan, maibé ho preco diferente."""

    id = models.BigAutoField(primary_key=True)
    materia = models.ForeignKey(
        MateriaPrima, on_delete=models.CASCADE,
        related_name="presu_adisional", verbose_name="Matéria Prima",
    )
    unit = models.IntegerField(
        "Total Unit",
        validators=[MinValueValidator(1, message="Valór tenke boot liu ka hanesan %(limit_value)s.")],
    )
    presu = models.DecimalField(
        "Preco", max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0, message="Valór labele negativu.")],
    )
    total = models.DecimalField("Total", max_digits=16, decimal_places=2, default=0, editable=False)
    obs = models.CharField("Observasaun", max_length=80, blank=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "Presu Adisionál"
        verbose_name_plural = "Presu Adisionál sira"

    def __str__(self):
        return f"{self.materia} · {self.unit} x {self.presu}"

    def save(self, *args, **kwargs):
        self.total = (_dec(self.unit) * _dec(self.presu)).quantize(CENT)
        super().save(*args, **kwargs)
        self.materia.save()  # atualiza total_prod_ano

    def delete(self, *args, **kwargs):
        parent = self.materia
        result = super().delete(*args, **kwargs)
        parent.save()
        return result
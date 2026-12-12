from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum
from django.core.validators import MaxValueValidator, MinValueValidator
from core.years import current_year

CENT = Decimal("0.01")


def _dec(value):
    return Decimal(str(value or 0))


class Ekipamentos(models.Model):
    id = models.BigAutoField(primary_key=True)
    deskrisaun_ekip = models.CharField("Deskrisaun Makina Ekipamentos", max_length=80)
    total_unit = models.IntegerField(
        "Total Unit/Set",
        validators=[MinValueValidator(1, message="Valór tenke boot liu ka hanesan %(limit_value)s.")],
    )
    presu = models.DecimalField(
        "Preco", max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0, message="Valór labele negativu.")],
    )
    # total_ano = (total_unit x presu) + soma presu adisional. Kalkula automátiku iha save().
    total_ano = models.DecimalField("Total Ano", max_digits=16, decimal_places=2, default=0, editable=False)
    kompanha = models.ForeignKey(
        "kompanha.Kompanha", on_delete=models.CASCADE,
        related_name="ekipamentos", verbose_name="Kompañia",
    )
    obs = models.CharField("Observasaun", max_length=80, blank=True)
    data_rejistu = models.DateTimeField("Data Rejistu", auto_now_add=True, db_index=True)
    tinan = models.PositiveSmallIntegerField(
    "Tinan", default=current_year, db_index=True,
    validators=[MinValueValidator(1900), MaxValueValidator(current_year)],
    )

    class Meta:
        ordering = ["deskrisaun_ekip"]
        verbose_name = "Ekipamentu"
        verbose_name_plural = "Ekipamentu sira"

    def __str__(self):
        return self.deskrisaun_ekip

    @property
    def total_base(self):
        """Ekipamentu prinsipál deit: total_unit x presu."""
        return (_dec(self.total_unit) * _dec(self.presu)).quantize(CENT)

    def hitung_total(self):
        total = self.total_base
        if self.pk:
            total += _dec(self.presu_adisional.aggregate(t=Sum("total"))["t"])
        return total.quantize(CENT)

    def save(self, *args, **kwargs):
        self.total_ano = self.hitung_total()
        update_fields = kwargs.get("update_fields")
        if update_fields is not None:
            kwargs["update_fields"] = {*update_fields, "total_ano"}
        super().save(*args, **kwargs)


class EkipamentosPresu(models.Model):
    """Unit adisional husi ekipamentu hanesan, maibé ho preco diferente."""

    id = models.BigAutoField(primary_key=True)
    ekipamentos = models.ForeignKey(
        Ekipamentos, on_delete=models.CASCADE,
        related_name="presu_adisional", verbose_name="Ekipamentu",
    )
    total_unit = models.IntegerField(
        "Total Unit/Set",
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
        return f"{self.ekipamentos} · {self.total_unit} x {self.presu}"

    def save(self, *args, **kwargs):
        self.total = (_dec(self.total_unit) * _dec(self.presu)).quantize(CENT)
        super().save(*args, **kwargs)
        self.ekipamentos.save()  # atualiza total_ano ekipamentu

    def delete(self, *args, **kwargs):
        parent = self.ekipamentos
        result = super().delete(*args, **kwargs)
        parent.save()
        return result
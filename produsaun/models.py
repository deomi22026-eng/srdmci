from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum
from django.core.validators import MaxValueValidator, MinValueValidator
from core.years import current_year

CENT = Decimal("0.01")


def _dec(value):
    return Decimal(str(value or 0))


class Produsaun(models.Model):
    id = models.BigAutoField(primary_key=True)
    tipos_prod = models.CharField("Tipu Produtu", max_length=50, default="")
    merkadu_lokal = models.CharField("Merkadu Lokál", max_length=50, default="")
    suportasaun = models.BooleanField("Suportasaun", default=True)
    total_unit = models.IntegerField(
        "Total Unit/Set",
        validators=[MinValueValidator(1, message="Valór tenke boot liu ka hanesan %(limit_value)s.")],
    )
    presu = models.DecimalField(
        "Preco", max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0, message="Valór labele negativu.")],
    )
    # total_prod_ano = (total_unit x presu) + soma presu adisional. Kalkula automátiku iha save().
    total_prod_ano = models.DecimalField(
        "Total Produksaun Ano", max_digits=16, decimal_places=2, default=0, editable=False,
    )
    kompanha = models.ForeignKey(
        "kompanha.Kompanha", on_delete=models.CASCADE,
        related_name="produsaun", verbose_name="Kompañia",
    )
    obs = models.CharField("Observasaun", max_length=80, blank=True)
    data_rejistu = models.DateTimeField("Data Rejistu", auto_now_add=True, db_index=True)
    tinan = models.PositiveSmallIntegerField(
        "Tinan", default=current_year, db_index=True,
        validators=[MinValueValidator(1900), MaxValueValidator(current_year)],
    )

    class Meta:
        ordering = ["tipos_prod"]
        verbose_name = "Produsaun"
        verbose_name_plural = "Produsaun sira"

    def __str__(self):
        return self.tipos_prod

    @property
    def total_base(self):
        """Produsaun prinsipál deit: total_unit x presu."""
        return (_dec(self.total_unit) * _dec(self.presu)).quantize(CENT)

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


class ProdusaunPresu(models.Model):
    """Unit adisional husi produtu hanesan, maibé ho preco diferente."""

    id = models.BigAutoField(primary_key=True)
    produsaun = models.ForeignKey(
        Produsaun, on_delete=models.CASCADE,
        related_name="presu_adisional", verbose_name="Produsaun",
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
        return f"{self.produsaun} · {self.total_unit} x {self.presu}"

    def save(self, *args, **kwargs):
        self.total = (_dec(self.total_unit) * _dec(self.presu)).quantize(CENT)
        super().save(*args, **kwargs)
        self.produsaun.save()  # atualiza total_prod_ano

    def delete(self, *args, **kwargs):
        parent = self.produsaun
        result = super().delete(*args, **kwargs)
        parent.save()
        return result
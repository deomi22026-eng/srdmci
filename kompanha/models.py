from django.db import models
from django.urls import reverse
from django.core.validators import MaxValueValidator, MinValueValidator

class Negosiante(models.Model):
    id = models.BigAutoField(primary_key=True)
    naran_negosiante = models.CharField("Naran Negosiante", max_length=60)

    class Meta:
        ordering = ["naran_negosiante"]
        verbose_name = "Negosiante"
        verbose_name_plural = "Negosiante sira"

    def __str__(self):
        return self.naran_negosiante


class PostuAdministrativo(models.Model):
    id = models.BigAutoField(primary_key=True)
    postu = models.CharField("Postu Administrativu", max_length=10)
    suco = models.CharField("Suku", max_length=15)


    class Meta:
        ordering = ["postu", "suco"]
        verbose_name = "Fatin"
        verbose_name_plural = "Fatin sira"

    def __str__(self):
        return f"{self.postu} - {self.suco}" 


class Atividade(models.Model):
    id = models.BigAutoField(primary_key=True)
    atividade = models.CharField("Atividade", max_length=30, unique=True)

    class Meta:
        ordering = ["atividade"]
        verbose_name = "Atividade"
        verbose_name_plural = "Atividade sira"

    def __str__(self):
        return self.atividade


class Kompanha(models.Model):
    RAI_CHOICES = [
        ("Rai Privado", "Rai Privado"),
        ("Rai Estado", "Rai Estado"),
        ("Rai Aluga", "Rai Aluga"),
    ]
    KONS_UMA_CHOICES = [
        ("Uma Privado", "Uma Privado"),
        ("Uma Estado", "Uma Estado"),
        ("Uma Aluga", "Uma Aluga"),
    ]
    id = models.BigAutoField(primary_key=True)
    naran_kompanha = models.CharField("Naran Kompañia", max_length=50)
    nu_tin = models.CharField("Nu. TIN", max_length=7, unique=True)
    tinan = models.CharField(max_length=4, null=False, verbose_name="Tinan Harii")
    nu_kontaktu = models.CharField("Nu. Kontaktu", max_length=8)
    atividade = models.ForeignKey(Atividade, on_delete=models.CASCADE)
    obs = models.TextField("Observasaun", blank=True)
    negosiante = models.ForeignKey(Negosiante, on_delete=models.PROTECT, verbose_name="Negosiante")
    postu_adm = models.ForeignKey(PostuAdministrativo, on_delete=models.PROTECT, verbose_name="Postu-Suco")
    aldeia = models.CharField("Aldeia", max_length=100, blank=True, default="")
    rai = models.CharField("Rai", max_length=50, choices=RAI_CHOICES, blank=True)
    kons_uma = models.CharField("Konstrusaun Uma", max_length=50, choices=KONS_UMA_CHOICES, blank=True)
    latitude = models.DecimalField(
        "Latitude", max_digits=9, decimal_places=6, null=True, blank=True,
        validators=[MinValueValidator(-90), MaxValueValidator(90)],
    )
    longitude = models.DecimalField(
        "Longitude", max_digits=9, decimal_places=6, null=True, blank=True,
        validators=[MinValueValidator(-180), MaxValueValidator(180)],
    )
    data_rejistu = models.DateTimeField("Data Rejistu", auto_now_add=True, db_index=True)

    @property
    def has_coord(self):
        return self.latitude is not None and self.longitude is not None

    class Meta:
        ordering = ["naran_kompanha"]
        verbose_name = "Kompañia"
        verbose_name_plural = "Kompañia sira"

    def __str__(self):
        return self.naran_kompanha

    def get_absolute_url(self):
        return reverse("kompanha:detail", args=[self.pk])

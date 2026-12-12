from datetime import date

from django.core.exceptions import ValidationError
from django.db import models


class TipoDokumentu(models.Model):
    id = models.BigAutoField(primary_key=True)
    dokumento = models.CharField(max_length=50, unique=True, verbose_name="Tipu Dokumentu")
    presiza_ministeriu = models.BooleanField(
        "Presiza hili ministériu", default=False,
        help_text="Se tick, uzuáriu tenke hakerek ministériu iha dokumentu.",
    )

    class Meta:
        ordering = ["dokumento"]

    def __str__(self):
        return self.dokumento


class DetallaDokumento(models.Model):
    id = models.BigAutoField(primary_key=True)
    kompanha = models.ForeignKey(
        "kompanha.Kompanha", on_delete=models.CASCADE,
        related_name="dokumentus", verbose_name="Kompañia",
    )
    tipu_doc = models.ForeignKey(TipoDokumentu, on_delete=models.PROTECT, verbose_name="Tipu Dokumentu")
    ministeriu = models.CharField("Ministériu", max_length=100, blank=True)
    no_doc = models.CharField(max_length=30, verbose_name="Numeru Dokumento")
    data_fo_sai = models.DateField()
    data_expira = models.DateField()
    obs = models.TextField(blank=True)
    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["kompanha", "tipu_doc"],
                name="uniq_kompanha_tipu_doc",
            ),
        ]

    @property
    def is_expired(self):
        return self.data_expira < date.today()

    def clean(self):
        if self.tipu_doc_id:
            if self.tipu_doc.presiza_ministeriu and not self.ministeriu.strip():
                raise ValidationError({"ministeriu": "Hakerek ministériu ne'ebé fó dokumentu ne'e."})
            if not self.tipu_doc.presiza_ministeriu:
                self.ministeriu = ""
        if self.data_fo_sai and self.data_expira and self.data_expira < self.data_fo_sai:
            raise ValidationError({"data_expira": "Data expira tenke depois data hahu."})

    def __str__(self):
        return str(self.tipu_doc)
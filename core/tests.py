from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from ekipamentos.models import Ekipamentos
from kompanha.models import Atividade, Fatin, Kompanha, Negosiante
from materia_prima.models import MateriaPrima


class PanelSmokeTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("admin", "a@b.tl", "pass12345")
        cls.negosiante = Negosiante.objects.create(naran_negosiante="Joao")
        cls.fatin = Fatin.objects.create(postu="Dom Aleixo", suco="Comoro", aldeia="Becora")
        cls.atividade = Atividade.objects.create(atividade="Manufatura")
        cls.kompanha = Kompanha.objects.create(
            naran_kompanha="Dili Foods", nu_tin="1234567", tinan="2020-01-15",
            nu_kontaktu="77123456", negosiante=cls.negosiante, fatin=cls.fatin,
            atividade=cls.atividade,
        )
        Ekipamentos.objects.create(kompanha=cls.kompanha, deskrisaun_ekip="Mixer", total_unit=2, presu="150.00")
        MateriaPrima.objects.create(
            kompanha=cls.kompanha, tipo_materia="Farina", origin_materia="Importa Rai Liur",
            unit=10, presu="5.50",
        )

    def test_requires_login(self):
        r = self.client.get(reverse("dashboard"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/tama/", r.url)

    def test_login_page_renders_in_tetun(self):
        r = self.client.get(reverse("login"))
        self.assertContains(r, "Tama ba sistema")
        r = self.client.post(reverse("login"), {"username": "admin", "password": "salah"})
        self.assertContains(r, "la loos")

    def test_pages_render(self):
        self.client.force_login(self.user)
        k = self.kompanha.pk
        urls = [
            reverse("dashboard"),
            reverse("kompanha:list"), reverse("kompanha:create"),
            reverse("kompanha:detail", args=[k]), reverse("kompanha:update", args=[k]),
            reverse("kompanha:delete", args=[k]),
            reverse("ekipamentos:list"), reverse("ekipamentos:create") + f"?kompanha={k}",
            reverse("materia_prima:list"), reverse("materia_prima:create"),
            reverse("kompanha:negosiante_list"), reverse("kompanha:negosiante_create"),
            reverse("kompanha:fatin_list"), reverse("kompanha:fatin_create"),
            reverse("kompanha:atividade_list"), reverse("kompanha:atividade_create"),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_detail_totals(self):
        self.client.force_login(self.user)
        r = self.client.get(reverse("kompanha:detail", args=[self.kompanha.pk]))
        self.assertContains(r, "300.00")  # 2 x 150
        self.assertContains(r, "55.00")   # 10 x 5.50

    def test_create_kompanha_and_duplicate_tin(self):
        self.client.force_login(self.user)
        data = {
            "naran_kompanha": "Baucau Coffee", "nu_tin": "7654321", "tinan": "2021-03-01",
            "nu_kontaktu": "78111222", "negosiante": self.negosiante.pk,
            "fatin": self.fatin.pk, "atividade": self.atividade.pk, "obs": "",
        }
        r = self.client.post(reverse("kompanha:create"), data)
        self.assertEqual(r.status_code, 302)
        r = self.client.post(reverse("kompanha:create"), data)  # TIN hanesan
        self.assertContains(r, "rejistu ona")

    def test_required_message_in_tetun(self):
        self.client.force_login(self.user)
        r = self.client.post(reverse("ekipamentos:create"), {})
        self.assertContains(r, "Kampu ne&#x27;e presiza prense.")

    def test_protected_master_not_deleted(self):
        self.client.force_login(self.user)
        r = self.client.post(reverse("kompanha:atividade_delete", args=[self.atividade.pk]), follow=True)
        self.assertTrue(Atividade.objects.filter(pk=self.atividade.pk).exists())
        self.assertContains(r, "labele hamoos")

    def test_delete_ekipamentu(self):
        self.client.force_login(self.user)
        e = Ekipamentos.objects.get()
        self.client.post(reverse("ekipamentos:delete", args=[e.pk]))
        self.assertFalse(Ekipamentos.objects.exists())

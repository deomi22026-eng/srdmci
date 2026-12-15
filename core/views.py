from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm, UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import Group
from django.contrib.messages.views import SuccessMessageMixin
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.db.models.deletion import ProtectedError
from django.shortcuts import redirect
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView

from core.finance import chart_data, yearly_summary
from ekipamentos.models import Ekipamentos
from kompanha.models import Atividade, Kompanha
from materia_prima.models import MateriaPrima
from produsaun.models import Produsaun

User = get_user_model()

# ───────────── Role: Diretor no Staf ─────────────
# Superuser = Admin: kontrola totál (aumenta, edita, hamoos, uzuáriu, relatóriu) no tama Django admin.
# Diretor   = membru grupu "Diretor": buat hanesan Admin iha aplikasaun, maibé labele tama
#             Django admin (is_staff = False).
# Staf      = uzuáriu seluk hotu (grupu "Staf"): hare, aumenta no edita. Labele hamoos.
DIRETOR = "Diretor"
STAF = "Staf"


def is_diretor(user):
    """True ba Admin (superuser) no Diretor: sira bele hamoos, imprime relatóriu no jere uzuáriu."""
    if not user.is_authenticated:
        return False
    if not hasattr(user, "_is_diretor"):
        user._is_diretor = user.is_superuser or user.groups.filter(name=DIRETOR).exists()
    return user._is_diretor


class DiretorRequiredMixin(UserPassesTestMixin):
    """Diretor deit. Staf hetan mensajen no fila ba pájina prinsipál."""

    def test_func(self):
        return is_diretor(self.request.user)

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            messages.error(self.request, "Asaun ne'e ba Diretor deit.")
            return redirect("/")
        return super().handle_no_permission()


class ModuleMixin(LoginRequiredMixin):
    """Hotu view tenke login no hatene menu sidebar ne'ebé ativu."""

    menu = ""
    page_title = ""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["menu"] = self.menu
        ctx["page_title"] = self.page_title
        ctx["is_diretor"] = is_diretor(self.request.user)
        return ctx


class SearchListView(ModuleMixin, ListView):
    paginate_by = 10
    search_fields = ()

    def get_search_term(self):
        return self.request.GET.get("q", "").strip()

    def get_queryset(self):
        qs = super().get_queryset()
        term = self.get_search_term()
        if term and self.search_fields:
            cond = Q()
            for name in self.search_fields:
                cond |= Q(**{f"{name}__icontains": term})
            qs = qs.filter(cond)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop("page", None)
        ctx["q"] = self.get_search_term()
        ctx["query_string"] = params.urlencode()
        return ctx


class CreateRecordView(ModuleMixin, SuccessMessageMixin, CreateView):
    """Aumenta: Diretor no Staf bele."""

    success_message = "Dadus rai ona ho susesu."


class UpdateRecordView(ModuleMixin, SuccessMessageMixin, UpdateView):
    """Edita: Diretor no Staf bele."""

    success_message = "Dadus atualiza ona ho susesu."


class DeleteRecordView(DiretorRequiredMixin, ModuleMixin, DeleteView):
    """Hamoos: Diretor deit."""

    def form_valid(self, form):
        success_url = self.get_success_url()
        try:
            self.object.delete()
        except ProtectedError:
            messages.error(
                self.request,
                "Dadus ne'e labele hamoos tanba seidauk uza hela iha dadus seluk.",
            )
        else:
            messages.success(self.request, "Dadus hamoos ona.")
        return redirect(success_url)


# ───────────── Dashboard ─────────────
class DashboardView(ModuleMixin, TemplateView):
    template_name = "core/dashboard.html"
    menu = "dashboard"
    page_title = "Dashboard"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        value = self.request.GET.get("tinan", "")
        tinan = int(value) if value.isdecimal() else None
        filtro = {"tinan": tinan} if tinan else {}

        summary = yearly_summary()
        rows = [r for r in summary if not tinan or r["tinan"] == tinan]
        total_gastu = sum(r["gastu"] for r in rows)
        total_balansu = sum(r["balansu"] for r in rows)

        ekip = Ekipamentos.objects.filter(**filtro)
        mat = MateriaPrima.objects.filter(**filtro)
        prod = Produsaun.objects.filter(**filtro)

        ctx.update(
            tinan=tinan,
            years=[r["tinan"] for r in summary],
            balansu_chart=chart_data(summary),
            total_gastu=total_gastu,
            total_balansu=total_balansu,
            total_kompanha=Kompanha.objects.count(),
            total_ekipamentu=ekip.count(),
            total_materia=mat.count(),
            total_produsaun=prod.count(),
            valor_ekipamentu=ekip.aggregate(t=Sum("total_ano"))["t"] or 0,
            valor_materia=mat.aggregate(t=Sum("total_prod_ano"))["t"] or 0,
            valor_produsaun=prod.aggregate(t=Sum("total_prod_ano"))["t"] or 0,
            kompanha_foun=Kompanha.objects.select_related("atividade", "postu_adm").order_by("-id")[:5],
            atividade_stats=list(
                Atividade.objects.annotate(total=Count("kompanha")).order_by("-total", "atividade")[:6]
            ),
        )
        return ctx


# ───────────── Uzuáriu (Staf) — Diretor deit ─────────────
class StafForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name")
        labels = {
            "username": "Naran uzuáriu",
            "first_name": "Naran uluk",
            "last_name": "Naran ikus",
        }

    def __init__(self, *args, **kwargs):
        actor = kwargs.pop("actor", None)
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Password"
        self.fields["password2"].label = "Konfirma password"
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        # Admin (superuser) deit bele hili role; Diretor aumenta Staf deit.
        if actor is not None and actor.is_superuser:
            self.fields["role"] = forms.ChoiceField(
                label="Role",
                choices=[(STAF, "Staf"), (DIRETOR, "Diretor")],
                initial=STAF,
                widget=forms.Select(attrs={"class": "form-select"}),
            )


class UserCreateView(DiretorRequiredMixin, ModuleMixin, CreateView):
    """Lista uzuáriu + form aumenta staf iha pájina ida deit."""

    model = User
    form_class = StafForm
    template_name = "core/users.html"
    menu = "uzuariu"
    page_title = "Uzuáriu"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        users = User.objects.prefetch_related("groups").order_by("username")
        for u in users:
            if u.is_superuser:
                u.role = "Admin"
            elif any(g.name == DIRETOR for g in u.groups.all()):
                u.role = DIRETOR
            else:
                u.role = STAF
        ctx["users"] = users
        return ctx

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["actor"] = self.request.user
        return kwargs

    def form_valid(self, form):
        role = form.cleaned_data.get("role", STAF)
        if role != STAF and not self.request.user.is_superuser:
            role = STAF
        with transaction.atomic():
            user = form.save(commit=False)
            user.is_staff = False       # labele tama Django admin
            user.is_superuser = False
            user.save()
            group, _ = Group.objects.get_or_create(name=role)
            user.groups.add(group)
        self.object = user
        messages.success(self.request, f"{role} '{user.username}' aumenta ona.")
        return redirect(self.request.path)


# ───────────── Perfil: uzuáriu hotu troka nia an rasik ─────────────
class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")
        labels = {
            "username": "Naran uzuáriu",
            "first_name": "Naran uluk",
            "last_name": "Naran ikus",
            "email": "Email",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class StyledPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].label = "Password atuál"
        self.fields["new_password1"].label = "Password foun"
        self.fields["new_password2"].label = "Konfirma password foun"
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class ProfileView(ModuleMixin, TemplateView):
    """Pájina ida ho form rua: profile/username no password. Role la bele troka iha ne'e."""

    template_name = "core/profile.html"
    menu = "profile"
    page_title = "Perfil"

    def build_forms(self, data=None, action=None):
        # Uza instansia foun ba form profile: karik invalid, request.user la muda.
        fresh = User.objects.get(pk=self.request.user.pk)
        profile = ProfileForm(data if action == "profile" else None, instance=fresh)
        password = StyledPasswordChangeForm(
            self.request.user, data if action == "password" else None
        )
        return profile, password

    def get_context_data(self, **kwargs):
        if "profile_form" not in kwargs or "password_form" not in kwargs:
            profile, password = self.build_forms()
            kwargs.setdefault("profile_form", profile)
            kwargs.setdefault("password_form", password)
        return super().get_context_data(**kwargs)

    def post(self, request, *args, **kwargs):
        action = request.POST.get("action")
        profile, password = self.build_forms(request.POST, action)

        if action == "profile" and profile.is_valid():
            profile.save()
            messages.success(request, "Perfil atualiza ona ho susesu.")
            return redirect(request.path)

        if action == "password" and password.is_valid():
            user = password.save()
            update_session_auth_hash(request, user)  # la sai husi sesaun
            messages.success(request, "Password troka ona ho susesu.")
            return redirect(request.path)

        ctx = self.get_context_data(profile_form=profile, password_form=password)
        return self.render_to_response(ctx)
# Rejistu Kompañia

Sistema Django ba rejistu kompañia, ekipamentu no matéria prima (UI iha Tetun).

## Hahú
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install django
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Loke http://127.0.0.1:8000/ no tama ho konta superuser. Django admin: /admin/

## Estrutura
- `core/` – dashboard, mixin view (login, pesquiza, mensajen), form base Bootstrap
- `kompanha/` – Kompañia + dadus baze (Negosiante, Fatin, Atividade)
- `ekipamentos/`, `materia_prima/` – modulu ida-idak ho views, urls, forms, templates rasik
- `templates/` – base, sidebar, partials, login
- `static/css/style.css` – CSS custom (separadu); `static/js/app.js` – toggle sidebar

Teste: `python manage.py test`

// Modal rejistu lais.
// - Ho data-target: dadus foun tama ba <select> (ex: negosiante, fatin).
// - Laiha data-target: pájina muat fali (ex: presu adisionál).
(function () {
  var modalEl = document.getElementById("quickAddModal");
  var form = document.getElementById("quickAddForm");
  if (!modalEl || !form || !window.bootstrap) return;

  var body = document.getElementById("quickAddBody");
  var title = document.getElementById("quickAddTitle");
  var modal = new bootstrap.Modal(modalEl);
  var current = null;

  function csrfToken() {
    var el = document.querySelector("input[name=csrfmiddlewaretoken]");
    return el ? el.value : "";
  }

  function showError(message) {
    body.insertAdjacentHTML("afterbegin", '<div class="alert alert-danger">' + message + "</div>");
  }

  document.querySelectorAll("[data-quick-add]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      current = {
        url: btn.dataset.url,
        select: btn.dataset.target ? document.getElementById(btn.dataset.target) : null,
        trigger: btn
      };
      title.textContent = btn.dataset.title;
      body.innerHTML = '<p class="text-muted mb-0">Karga…</p>';
      modal.show();
      fetch(current.url, { headers: { "X-Requested-With": "XMLHttpRequest" } })
        .then(function (r) { return r.text(); })
        .then(function (html) {
          body.innerHTML = html;
          var first = body.querySelector("input, select, textarea");
          if (first) first.focus();
        })
        .catch(function (err) {
          console.error(err);
          body.innerHTML = "";
          showError("La konsege karga form. Koko fali.");
        });
    });
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!current) return;
    var submit = form.querySelector("[type=submit]");
    submit.disabled = true;

    fetch(current.url, {
      method: "POST",
      body: new FormData(form),
      headers: { "X-CSRFToken": csrfToken(), "X-Requested-With": "XMLHttpRequest" }
    })
      .then(function (r) {
        if (r.status === 201) {
          return r.json().then(function (data) {
            if (!current.select) {      // laiha <select>: muat fali pájina
              window.location.reload();
              return;
            }
            current.select.add(new Option(data.label, data.id, true, true));
            current.select.dispatchEvent(new Event("change", { bubbles: true }));
            current.select.classList.remove("is-invalid");
            modal.hide();
          });
        }
        return r.text().then(function (html) { body.innerHTML = html; });
      })
      .catch(function (err) {
        console.error(err);
        showError("Erru iha rede. Koko fali.");
      })
      .finally(function () { submit.disabled = false; });
  });

  modalEl.addEventListener("hidden.bs.modal", function () {
    body.innerHTML = "";
    if (current && current.trigger) current.trigger.focus();
  });
})();
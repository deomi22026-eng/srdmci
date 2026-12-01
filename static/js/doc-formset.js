(function () {
  var wrap = document.getElementById("docRows");
  if (!wrap) return;
  var prefix = wrap.dataset.prefix;
  var total = document.getElementById("id_" + prefix + "-TOTAL_FORMS");
  var tpl = document.getElementById("docEmptyTpl");

  function toggleMinisteriu(row) {
    var sel = row.querySelector("select[name$='-tipu_doc']");
    var box = row.querySelector(".doc-ministeriu");
    if (!sel || !box) return;
    var need = (sel.dataset.needMinisteriu || "").split(",").filter(Boolean);
    var show = need.indexOf(sel.value) !== -1;
    box.style.display = show ? "" : "none";
    if (!show) {
      var input = box.querySelector("input");
      if (input) input.value = "";
    }
  }

  // Aumenta dokumentu
  document.getElementById("docAdd").addEventListener("click", function () {
    var n = parseInt(total.value, 10);
    wrap.insertAdjacentHTML("beforeend", tpl.innerHTML.replace(/__prefix__/g, n));
    total.value = n + 1;
    toggleMinisteriu(wrap.lastElementChild);
  });

  // Hamoos dokumentu
  wrap.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-doc-remove]");
    if (!btn) return;
    var row = btn.closest(".doc-row");
    var del = row.querySelector("input[name$='-DELETE']");
    if (del) del.checked = true;
    row.style.display = "none";
  });

  // Troka tipu dokumentu
  wrap.addEventListener("change", function (e) {
    if (e.target.matches("select[name$='-tipu_doc']")) {
      toggleMinisteriu(e.target.closest(".doc-row"));
    }
  });

  // Row ne'ebé iha ona (edit / erru validasaun)
  wrap.querySelectorAll(".doc-row").forEach(toggleMinisteriu);
})();
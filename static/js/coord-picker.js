// Pilih koordenada husi mapa. Tau hela input latitude/longitude ne'e.
(function () {
  var latEl = document.getElementById("id_latitude");
  var lngEl = document.getElementById("id_longitude");
  if (!latEl || !lngEl) { console.warn("coord-picker: id_latitude/id_longitude la hetan"); return; }
  if (!window.L) { console.warn("coord-picker: Leaflet seidauk karga"); return; }
  if (!window.MapCommon) { console.warn("coord-picker: map-common.js seidauk karga"); return; }

  // Timor-Leste bounds (hanesan ho KompanhaForm) no sentru default (COVALIMA)
  var BOUNDS = L.latLngBounds([-9.55, 124.0], [-8.05, 127.4]);
  var COVALIMA = [-9.26667, 125.25000];

  // Kria kontainer mapa depois longitude
  var col = document.createElement("div");
  col.className = "col-12";
  col.innerHTML =
    '<label class="form-label">Hili fatin iha mapa</label>' +
    '<div id="coordMap" style="height:320px;border-radius:8px;border:1px solid #dee2e6;"></div>' +
    '<div class="d-flex flex-wrap gap-2 mt-2 align-items-center">' +
    '  <button type="button" class="btn btn-outline-primary btn-sm" id="coordLocate">' +
    '    <i class="bi bi-geo-alt"></i> Uza fatin agora</button>' +
    '  <button type="button" class="btn btn-outline-secondary btn-sm" id="coordClear">' +
    '    <i class="bi bi-x-lg"></i> Hamoos pin</button>' +
    '  <span class="form-text m-0" id="coordMsg">Klik iha mapa atu hili fatin. Bele book pin atu muda.</span>' +
    "</div>";
  var lngCol = lngEl.closest("[class*='col-']");
  lngCol.parentNode.insertBefore(col, lngCol.nextSibling);

  var msg = document.getElementById("coordMsg");
  var map = L.map("coordMap", { maxBounds: BOUNDS.pad(0.1), minZoom: 7 });
  MapCommon.tileLayer().addTo(map);

  var marker = null;

  function setInputs(latlng) {
    latEl.value = latlng.lat.toFixed(6);
    lngEl.value = latlng.lng.toFixed(6);
    latEl.classList.remove("is-invalid");
    lngEl.classList.remove("is-invalid");
  }

  function place(latlng, fromMap) {
    if (!BOUNDS.contains(latlng)) {
      msg.textContent = "Koordenada ne'e iha li'ur husi Timor-Leste.";
      return;
    }
    msg.textContent = "Klik iha mapa atu hili fatin. Bele book pin atu muda.";
    if (!marker) {
      marker = L.marker(latlng, { draggable: true, icon: MapCommon.pinIcon() }).addTo(map);
      marker.on("dragend", function () {
        var p = marker.getLatLng();
        if (BOUNDS.contains(p)) setInputs(p);
      });
    } else {
      marker.setLatLng(latlng);
    }
    if (fromMap) setInputs(latlng);
  }

  function fromInputs() {
    var lat = parseFloat(latEl.value), lng = parseFloat(lngEl.value);
    if (isNaN(lat) || isNaN(lng)) return false;
    var ll = L.latLng(lat, lng);
    if (!BOUNDS.contains(ll)) return false;
    place(ll, false);
    map.setView(ll, 15);
    return true;
  }

  // Estadu inisiál: edit = tau pin iha koordenada ne'ebé iha; foun = COVALIMA
  if (!fromInputs()) map.setView(COVALIMA, 12);

  map.on("click", function (e) { place(e.latlng, true); });

  // Se user hakerek manual iha input, pin mós muda
  [latEl, lngEl].forEach(function (input) {
    input.addEventListener("change", fromInputs);
  });

  document.getElementById("coordClear").addEventListener("click", function () {
    if (marker) { map.removeLayer(marker); marker = null; }
    latEl.value = "";
    lngEl.value = "";
  });

  document.getElementById("coordLocate").addEventListener("click", function () {
    if (!navigator.geolocation) {
      msg.textContent = "Browser ne'e la suporta fatin atual.";
      return;
    }
    navigator.geolocation.getCurrentPosition(
      function (pos) {
        var ll = L.latLng(pos.coords.latitude, pos.coords.longitude);
        place(ll, true);
        if (BOUNDS.contains(ll)) map.setView(ll, 16);
      },
      function () { msg.textContent = "La konsege hetan fatin. Hili manual iha mapa."; }
    );
  });
})();
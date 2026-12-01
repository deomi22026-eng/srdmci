window.MapCommon = {
  // Satelit + naran fatin (kuaze hanesan Google Earth)
  satellite: function () {
    var imagery = L.tileLayer(
      "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
      { maxNativeZoom: 18, maxZoom: 19, attribution: "Tiles &copy; Esri" }
    );
    var labels = L.tileLayer(
      "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
      { maxNativeZoom: 18, maxZoom: 19 }
    );
    return L.layerGroup([imagery, labels]);
  },

  // Mapa dalan/kota
  street: function () {
    return L.tileLayer(
      "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
      { maxNativeZoom: 18, maxZoom: 19, attribution: "Tiles &copy; Esri" }
    );
  },

  // Satelit nudar default + botaun atu troka ba mapa dalan
  addBaseMap: function (map) {
    var sat = this.satellite();
    var street = this.street();
    var current = sat;
    sat.addTo(map);

    var Toggle = L.Control.extend({
      options: { position: "topright" },
      onAdd: function () {
        var btn = L.DomUtil.create("button", "btn btn-light btn-sm shadow-sm");
        btn.type = "button";
        btn.innerHTML = '<i class="bi bi-map"></i> Mapa dalan';
        L.DomEvent.disableClickPropagation(btn);
        L.DomEvent.on(btn, "click", function () {
          map.removeLayer(current);
          if (current === sat) {
            current = street;
            btn.innerHTML = '<i class="bi bi-globe-americas"></i> Satelit';
          } else {
            current = sat;
            btn.innerHTML = '<i class="bi bi-map"></i> Mapa dalan';
          }
          current.addTo(map);
        });
        return btn;
      },
    });
    new Toggle().addTo(map);
  },

  // Kompatibilidade ho kódigu antigu
  tileLayer: function () {
    return this.satellite();
  },

  pinIcon: function () {
    return L.divIcon({
      className: "coord-pin",
      html: '<i class="bi bi-geo-alt-fill"></i>',
      iconSize: [34, 34],
      iconAnchor: [17, 34],
    });
  },
};
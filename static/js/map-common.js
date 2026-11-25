window.MapCommon = {
  tileLayer: function () {
    return L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}", {
      maxZoom: 19,
      attribution: "Tiles &copy; Esri",
    });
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
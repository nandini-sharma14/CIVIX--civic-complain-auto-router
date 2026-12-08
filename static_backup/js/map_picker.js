// Click the map to drop a pin. Fills the hidden latitude/longitude fields.
(function () {
  var el = document.getElementById("picker");
  if (!el) return;
  var latInput = document.getElementById("id_latitude");
  var lngInput = document.getElementById("id_longitude");
  var center = [27.95, 79.73]; // change to your city
  var map = L.map("picker").setView(center, 13);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "&copy; OpenStreetMap contributors", maxZoom: 19
  }).addTo(map);

  var marker = null;
  function setPin(lat, lng) {
    if (marker) { marker.setLatLng([lat, lng]); } else { marker = L.marker([lat, lng]).addTo(map); }
    latInput.value = lat.toFixed(6);
    lngInput.value = lng.toFixed(6);
    document.getElementById("pin-status").textContent = "Pin set at " + lat.toFixed(4) + ", " + lng.toFixed(4);
  }
  map.on("click", function (e) { setPin(e.latlng.lat, e.latlng.lng); });

  var gps = document.getElementById("use-gps");
  if (gps) {
    gps.addEventListener("click", function () {
      if (!navigator.geolocation) { alert("Location is not available in this browser."); return; }
      navigator.geolocation.getCurrentPosition(function (pos) {
        map.setView([pos.coords.latitude, pos.coords.longitude], 16);
        setPin(pos.coords.latitude, pos.coords.longitude);
      }, function () { alert("Could not get your location. Click the map to place the pin."); });
    });
  }
})();
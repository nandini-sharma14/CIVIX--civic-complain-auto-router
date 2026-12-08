// Reads the JSON from #analytics-data and draws the charts and heatmap.
(function () {
  var node = document.getElementById("analytics-data");
  if (!node) return;
  var data = JSON.parse(node.textContent);
    Chart.defaults.font.family = "Inter, system-ui, sans-serif";

  function bar(id, rows, key, color) {
    var el = document.getElementById(id);
    if (!el) return;
    new Chart(el, {
      type: "bar",
      data: {
        labels: rows.map(function (r) { return (r[key] || "unassigned").replace("_", " "); }),
        datasets: [{ data: rows.map(function (r) { return r.n; }), backgroundColor: color }]
      },
      options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } }
    });
  }
    bar("chart-category", data.category, "category", "#174B43");
  bar("chart-status", data.status, "status", "#648C79");
  bar("chart-department", data.department, "department__name", "#E99A70");
  var mapEl = document.getElementById("heat");
  if (mapEl) {
    var map = L.map("heat").setView([22.7196, 75.8577], 12);
          L.heatLayer(pts, { radius: 28, blur: 22, gradient: { 0.3: "#B9D5BE", 0.6: "#E99A70", 1: "#b8432f" } }).addTo(map);
    var weight = { low: 0.3, medium: 0.5, high: 0.8, critical: 1 };
    var pts = data.points.map(function (p) { return [p.lat, p.lng, weight[p.urgency] || 0.5]; });
    if (pts.length) {
      L.heatLayer(pts, { radius: 28, blur: 22 }).addTo(map);
      map.fitBounds(pts.map(function (p) { return [p[0], p[1]]; }), { padding: [30, 30] });
    }
    data.points.forEach(function (p) {
            L.circleMarker([p.lat, p.lng], { radius: 4, color: "#174B43", weight: 1, fillOpacity: 0.9 })
        .bindPopup(p.id + " - " + p.category.replace("_", " ")).addTo(map);
    });
  }
})();
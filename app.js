// Greendale Flock Watch: draws the camera map from data/cameras.geojson.
const GREENDALE = [39.1126, -84.8641]; // city center, used to frame the map

const map = L.map("map", { scrollWheelZoom: false }).setView(GREENDALE, 12);

L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
}).addTo(map);

const isFlock = (props) => (props.vendor || "").toLowerCase().includes("flock");

// OpenStreetMap values are typed by volunteers, so escape them before showing.
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function popupHtml(p) {
  const rows = [
    ["Vendor", p.vendor || "unknown"],
    ["Operator listed", p.operator || "not listed"],
    ["Facing (degrees)", p.direction || "not listed"],
    ["Last edited in OSM", p.last_edited || "unknown"],
  ];
  const body = rows.map(([k, v]) => `<tr><th>${k}</th><td>${esc(v)}</td></tr>`).join("");
  return `<table class="pop">${body}</table>
    <a href="${esc(p.osm_url)}" target="_blank" rel="noopener">View OpenStreetMap record</a>`;
}

let layer;
let data;

function draw() {
  const showFlock = document.getElementById("f-flock").checked;
  const showOther = document.getElementById("f-other").checked;
  if (layer) layer.remove();

  layer = L.geoJSON(data, {
    filter: (f) => (isFlock(f.properties) ? showFlock : showOther),
    pointToLayer: (f, latlng) =>
      L.circleMarker(latlng, {
        radius: 8,
        weight: 2,
        color: "#ffffff",
        fillColor: isFlock(f.properties) ? "#c2410c" : "#475569",
        fillOpacity: 0.95,
      }),
    onEachFeature: (f, l) => l.bindPopup(popupHtml(f.properties)),
  }).addTo(map);

  const shown = layer.getLayers().length;
  document.getElementById("count").textContent =
    `${shown} of ${data.features.length} mapped points shown`;
}

fetch("data/cameras.geojson")
  .then((r) => r.json())
  .then((json) => {
    data = json;
    draw();
    const b = L.geoJSON(data).getBounds();
    if (b.isValid()) map.fitBounds(b.pad(0.1));
  })
  .catch(() => {
    document.getElementById("count").textContent =
      "The map data could not be loaded. Please refresh.";
  });

document.getElementById("f-flock").addEventListener("change", draw);
document.getElementById("f-other").addEventListener("change", draw);
map.on("click", () => map.scrollWheelZoom.enable());

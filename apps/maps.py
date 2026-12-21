from PyQt6.QtWidgets import QVBoxLayout, QWidget
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl

APP_META = {
    "id": "remap",
    "name": "RE:MAP",
    "sub": "Maps & Routing",
    "version": "1.0",
    "category": "Navigation",
    "author": "RE:ARA",
    "icon": "browser",
    "order": 16,
    "description": "RE:ARA maps and route finder powered by OpenStreetMap, Leaflet, and OSRM.",
}

HTML_CODE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RE:MAP — RE:ARA</title>

<link rel="stylesheet"
href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>

<style>
* { box-sizing:border-box; }

body {
  margin:0;
  font-family:Arial,sans-serif;
  background:#101018;
  color:white;
  overflow:hidden;
}

header {
  height:65px;
  background:#171522;
  display:flex;
  align-items:center;
  padding:0 20px;
  gap:12px;
  border-bottom:1px solid #302b40;
}

.logo {
  font-size:25px;
  font-weight:bold;
  color:#bd8aff;
}

.logo span { color:white; }

.tag {
  font-size:11px;
  color:#aaa;
  margin-left:auto;
}

main {
  display:flex;
  height:calc(100vh - 65px);
}

.sidebar {
  width:350px;
  padding:20px;
  background:#171522;
  overflow-y:auto;
  z-index:500;
}

h2 { font-size:21px; margin-top:5px; }

.subtitle {
  color:#aaa;
  font-size:13px;
  margin-bottom:25px;
}

label {
  display:block;
  color:#c9b3ee;
  font-size:12px;
  margin:16px 0 7px;
}

input {
  width:100%;
  padding:14px;
  border:1px solid #403751;
  background:#242131;
  color:white;
  border-radius:10px;
  outline:none;
  font-size:14px;
}

input:focus { border-color:#ae7aff; }

button {
  padding:12px;
  border:0;
  border-radius:9px;
  cursor:pointer;
  font-weight:bold;
  font-size:13px;
}

.primary {
  background:#a66cff;
  color:#160c25;
  width:100%;
  margin-top:12px;
}

.secondary {
  background:#302b40;
  color:white;
  width:100%;
  margin-top:9px;
}

button:hover { filter:brightness(1.12); }

.quick {
  display:grid;
  grid-template-columns:1fr 1fr;
  gap:9px;
  margin-top:25px;
}

.quick button {
  background:#292438;
  color:white;
  padding:14px 5px;
}

#status {
  color:#bba3e5;
  font-size:12px;
  margin-top:17px;
  line-height:1.5;
}

#map {
  flex:1;
  height:100%;
  background:#ddd;
}

.leaflet-container { font-family:Arial,sans-serif; }

@media(max-width:700px) {
  main { flex-direction:column; }
  .sidebar {
    width:100%;
    height:310px;
    padding:13px 17px;
  }
  .sidebar h2 { margin:0; }
  .subtitle { margin:5px 0 10px; }
  label { margin:9px 0 5px; }
  input { padding:10px; }
  .primary,.secondary { margin-top:7px; padding:10px; }
  .quick { display:none; }
  #map { min-height:250px; }
}
</style>
</head>

<body>

<header>
  <div class="logo">RE:<span>MAP</span></div>
  <div class="tag">POWERED BY RE:ARA</div>
</header>

<main>

<section class="sidebar">

  <h2>Explore the world.</h2>
  <p class="subtitle">Find places. Discover routes. Go anywhere.</p>

  <label>STARTING POINT</label>
  <input id="from" placeholder="Enter starting location">

  <label>DESTINATION</label>
  <input id="to" placeholder="Where do you want to go?">

  <button class="primary" onclick="findRoute()">
    FIND MY ROUTE →
  </button>

  <button class="secondary" onclick="myLocation()">
    ◎ USE MY CURRENT LOCATION
  </button>

  <div class="quick">
    <button onclick="quickSearch('Restaurants')">🍽 Restaurants</button>
    <button onclick="quickSearch('Hospitals')">🏥 Hospitals</button>
    <button onclick="quickSearch('Schools')">🎓 Schools</button>
    <button onclick="quickSearch('Parks')">🌳 Parks</button>
  </div>

  <div id="status">
    Ready to explore. Search for a place to begin.
  </div>

</section>

<div id="map"></div>

</main>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

<script>

// INITIAL MAP — BENGALURU
const map = L.map('map').setView([12.9716,77.5946],12);

L.tileLayer(
  'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
  {
    maxZoom:19,
    attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }
).addTo(map);

let startMarker = null;
let endMarker = null;
let routeLine = null;
let startCoords = null;
let endCoords = null;
let lastSearch = 0;

const statusBox = document.getElementById('status');

function status(message) {
  statusBox.textContent = message;
}

// SEARCH A PLACE
async function searchPlace(query) {

  if (!query.trim()) {
    throw new Error("Please enter a location.");
  }

  // Keep requests at least one second apart.
  const wait = Math.max(0, 1100 - (Date.now()-lastSearch));
  if (wait) await new Promise(resolve=>setTimeout(resolve,wait));

  lastSearch = Date.now();

  const url =
    "https://nominatim.openstreetmap.org/search?format=json&limit=1&q="
    + encodeURIComponent(query);

  const response = await fetch(url);

  if (!response.ok) {
    throw new Error("Location search is unavailable. Try again later.");
  }

  const results = await response.json();

  if (!results.length) {
    throw new Error("Location not found. Try another search.");
  }

  return {
    lat:Number(results[0].lat),
    lon:Number(results[0].lon),
    name:results[0].display_name
  };
}

// SEARCH DESTINATION
async function quickSearch(place) {
  document.getElementById('to').value = place;
  await searchDestination();
}

async function searchDestination() {
  try {
    status("Searching for your destination...");

    const place = await searchPlace(
      document.getElementById('to').value
    );

    endCoords = [place.lat,place.lon];

    if (endMarker) map.removeLayer(endMarker);

    endMarker = L.marker(endCoords)
      .addTo(map)
      .bindPopup(place.name)
      .openPopup();

    map.setView(endCoords,15);

    status("Destination found: " + place.name);

  } catch(error) {
    status(error.message);
  }
}

// CURRENT LOCATION
function myLocation() {

  if (!navigator.geolocation) {
    status("Your browser does not support location services.");
    return;
  }

  status("Requesting your location...");

  navigator.geolocation.getCurrentPosition(
    position => {

      startCoords = [
        position.coords.latitude,
        position.coords.longitude
      ];

      if (startMarker) map.removeLayer(startMarker);

      startMarker = L.marker(startCoords)
        .addTo(map)
        .bindPopup("Your current location")
        .openPopup();

      map.setView(startCoords,16);

      document.getElementById('from').value =
        "My current location";

      status("Your current location has been set.");

    },
    () => status("Location permission was not granted."),
    {enableHighAccuracy:true,timeout:10000}
  );
}

// FIND ROUTE
async function findRoute() {

  try {

    status("Finding your route...");

    const fromText = document.getElementById('from').value.trim();
    const toText = document.getElementById('to').value.trim();

    if (!toText) throw new Error("Enter a destination.");

    if (fromText && fromText.toLowerCase() !== "my current location") {

      const start = await searchPlace(fromText);
      startCoords = [start.lat,start.lon];

    }

    if (!startCoords) {
      throw new Error("Set your starting point or use your current location.");
    }

    const destination = await searchPlace(toText);
    endCoords = [destination.lat,destination.lon];

    if (startMarker) map.removeLayer(startMarker);
    if (endMarker) map.removeLayer(endMarker);
    if (routeLine) map.removeLayer(routeLine);

    startMarker = L.marker(startCoords)
      .addTo(map)
      .bindPopup("Starting point");

    endMarker = L.marker(endCoords)
      .addTo(map)
      .bindPopup("Destination");

    // OSRM DEMO ROUTING SERVICE
    const url =
      `https://router.project-osrm.org/route/v1/driving/` +
      `${startCoords[1]},${startCoords[0]};` +
      `${endCoords[1]},${endCoords[0]}` +
      `?overview=full&geometries=geojson`;

    const response = await fetch(url);

    if (!response.ok) {
      throw new Error("Routing service is unavailable.");
    }

    const data = await response.json();

    if (!data.routes || !data.routes.length) {
      throw new Error("No driving route was found.");
    }

    const route = data.routes[0];

    routeLine = L.geoJSON(route.geometry,{
      style:{
        color:'#9859ff',
        weight:6,
        opacity:0.9
      }
    }).addTo(map);

    map.fitBounds(routeLine.getBounds(),{
      padding:[45,45]
    });

    const distance = (route.distance/1000).toFixed(2);
    const minutes = Math.round(route.duration/60);

    status(
      `Route found! Distance: ${distance} km. ` +
      `Estimated driving time: ${minutes} minutes.`
    );

  } catch(error) {
    status(error.message);
  }
}

// CLICK MAP TO SET A POINT
map.on('click', function(event) {

  const coords = [
    event.latlng.lat,
    event.latlng.lng
  ];

  if (!startCoords) {

    startCoords = coords;

    if (startMarker) map.removeLayer(startMarker);

    startMarker = L.marker(coords)
      .addTo(map)
      .bindPopup("Starting point")
      .openPopup();

    document.getElementById('from').value =
      "Selected map location";

    status("Starting point selected. Now choose a destination.");

  } else {

    endCoords = coords;

    if (endMarker) map.removeLayer(endMarker);

    endMarker = L.marker(coords)
      .addTo(map)
      .bindPopup("Destination")
      .openPopup();

    document.getElementById('to').value =
      coords[0].toFixed(5)+", "+coords[1].toFixed(5);

    status("Destination selected. Press FIND MY ROUTE.");
  }

});

</script>
</body>
</html>
"""


def build(shell):
    root = QWidget()
    lay = QVBoxLayout(root)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)

    view = QWebEngineView(root)
    view.setHtml(HTML_CODE, QUrl("https://remap.local/"))
    lay.addWidget(view)

    return root

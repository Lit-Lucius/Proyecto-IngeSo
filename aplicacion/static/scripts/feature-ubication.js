
// Código aún no implementado al proyecto, a la espera de finalización de templates



// Lista de restaurantes con coordenadas (ficticios)
const restaurantes = [
  { nombre: "Sushi Zen", lat: -33.4489, lon: -70.6693 },
  { nombre: "La Parrilla", lat: -33.4402, lon: -70.6506 },
  { nombre: "Café Central", lat: -33.4500, lon: -70.6800 },
];


// Función para calcular distancia en km (Haversine)
function calcularDistancia(lat1, lon1, lat2, lon2) {
  const R = 6371;
  const dLat = (lat2 - lat1) * (Math.PI / 180);
  const dLon = (lon2 - lon1) * (Math.PI / 180);
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(lat1 * (Math.PI / 180)) *
    Math.cos(lat2 * (Math.PI / 180)) *
    Math.sin(dLon / 2) ** 2;
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
}


// Función para mostrar restaurantes con distancia
function mostrarRestaurantes(userLat, userLon) {
  const container = document.getElementById("restaurants");
  container.innerHTML = "";
  restaurantes.forEach(r => {
    const dist = calcularDistancia(userLat, userLon, r.lat, r.lon);
    const div = document.createElement("div");
    div.className = "restaurant";
    div.innerHTML = `<b>${r.nombre}</b><br>Distancia: ${dist.toFixed(2)} km`;
    container.appendChild(div);
  });
}


// Función para obtener dirección usando Nominatim
async function obtenerDireccion(lat, lon) {
  try {
    const res = await fetch(`https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${lat}&lon=${lon}`);
    const data = await res.json();
    return data.display_name || `${lat.toFixed(5)}, ${lon.toFixed(5)}`;
  } catch (err) {
    console.error(err);
    return `${lat.toFixed(5)}, ${lon.toFixed(5)}`;
  }
}


// Obtener ubicación del usuario
if (navigator.geolocation) {
  navigator.geolocation.getCurrentPosition(
    async (pos) => {
      const userLat = pos.coords.latitude;
      const userLon = pos.coords.longitude;
      // Mostrar dirección en navbar
      const address = await obtenerDireccion(userLat, userLon);
      document.getElementById("userAddress").textContent = address;
      // Mostrar restaurantes con distancia
      mostrarRestaurantes(userLat, userLon);
    },
    (err) => {
      console.warn("No se pudo obtener la ubicación, usando predeterminada.");
      const userLat = -33.45;
      const userLon = -70.66;
      document.getElementById("userAddress").textContent = "Santiago Centro (predeterminado)";
      mostrarRestaurantes(userLat, userLon);
    }
  );
} else {
  document.getElementById("userAddress").textContent = "Geolocalización no soportada";
}

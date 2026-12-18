// Retira el modo sin conexión de la versión anterior de NexoLineal.
// El navegador busca actualizaciones en la misma ruta donde lo instaló.
self.addEventListener("install", event => {
  event.waitUntil(self.skipWaiting());
});

self.addEventListener("activate", event => {
  // La próxima navegación vuelve a cargar la calculadora publicada.
  event.waitUntil(self.registration.unregister());
});

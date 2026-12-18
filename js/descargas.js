// Android guarda los archivos con el selector del sistema. Web y Windows usan la descarga habitual.
async function guardarArchivoNexo(blob, nombre) {
  if (window.Capacitor?.getPlatform() === "android") {
    const datos = await new Promise((resolve, reject) => {
      const lector = new FileReader();
      lector.onerror = () => reject(lector.error);
      lector.onload = () => resolve(String(lector.result).split(",", 2)[1]);
      lector.readAsDataURL(blob);
    });
    await window.Capacitor.Plugins.GuardarArchivo.guardar({
      nombre, tipo: blob.type.split(";")[0], contenido: datos,
    });
    return;
  }
  const url = URL.createObjectURL(blob);
  const enlace = document.createElement("a");
  enlace.href = url;
  enlace.download = nombre;
  enlace.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

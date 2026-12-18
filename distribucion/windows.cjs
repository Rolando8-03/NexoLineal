const {app, BrowserWindow, net, protocol} = require("electron");
const fs = require("node:fs/promises");
const path = require("node:path");
const {pathToFileURL} = require("node:url");

const esquema = "nexolineal";
const origen = esquema + "://app";
const web = app.isPackaged ? path.join(process.resourcesPath, "web") : path.join(__dirname, "web");

protocol.registerSchemesAsPrivileged([{scheme: esquema, privileges: {
  standard: true, secure: true, supportFetchAPI: true, corsEnabled: true, codeCache: true,
}}]);

async function servir(peticion) {
  const url = new URL(peticion.url);
  if (url.host !== "app") return new Response(null, {status: 404});
  let archivo;
  try {
    archivo = path.resolve(web, "." + decodeURIComponent(url.pathname));
  } catch {
    return new Response(null, {status: 400});
  }
  if (archivo === web) archivo = path.join(web, "index.html");
  if (path.relative(web, archivo).startsWith("..")) return new Response(null, {status: 403});
  try {
    if (!(await fs.stat(archivo)).isFile()) return new Response(null, {status: 404});
    return net.fetch(pathToFileURL(archivo).href);
  } catch {
    return new Response(null, {status: 404});
  }
}

app.whenReady().then(async () => {
  protocol.handle(esquema, servir);
  const ventana = new BrowserWindow({
    width: 1440, height: 950, minWidth: 370, minHeight: 560, autoHideMenuBar: true,
    icon: path.join(web, "assets", "icono.ico"),
    webPreferences: {nodeIntegration: false, contextIsolation: true, sandbox: true},
  });
  ventana.webContents.setWindowOpenHandler(() => ({action: "deny"}));
  ventana.webContents.on("will-navigate", (evento, url) => {
    const destino = new URL(url);
    if (destino.protocol !== esquema + ":" || destino.host !== "app") evento.preventDefault();
  });
  await ventana.loadURL(origen + "/");
  if (process.argv.includes("--verificar")) {
    const inicio = Date.now();
    while (Date.now() - inicio < 110000) {
      const listo = await ventana.webContents.executeJavaScript("typeof pythonEstaListo === 'function' && pythonEstaListo()");
      if (listo) {
        const aprobado = await ventana.webContents.executeJavaScript(
          "ejecutarTema({accion:'editor_calculo', expresion:'2+2'}).then(r => r.latex === '4')");
        app.exit(aprobado ? 0 : 1);
        return;
      }
      await new Promise(resolve => setTimeout(resolve, 500));
    }
    app.exit(1);
  }
}).catch(error => {
  console.error(error);
  app.exit(1);
});

app.on("window-all-closed", () => app.quit());

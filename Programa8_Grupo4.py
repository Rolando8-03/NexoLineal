"""Inicia la Calculadora integrada del Programa 8 en consola o navegador local.
Autor: Rolando Enrique Mayorga Mena (Grupo 4).
"""
import argparse
import json
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from modulos.operaciones_web import ejecutar_operacion

RAIZ = Path(__file__).resolve().parent


class ServidorCalculadora(SimpleHTTPRequestHandler):
    """Sirve la interfaz y su API Python en la misma dirección local."""

    def log_message(self, formato, *args):
        """Evita llenar la consola con las solicitudes normales de archivos."""
        pass

    def _json(self, contenido, estado=200):
        """Devuelve JSON válido, conservando fracciones como texto."""
        cuerpo = json.dumps(contenido, default=str, ensure_ascii=False, allow_nan=False).encode('utf-8')
        self.send_response(estado)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        """Expone el estado del motor y archivos de la calculadora."""
        ruta = urlsplit(self.path).path
        if ruta == '/api/status':
            return self._json({'python_local':True,'programa':8})
        if any(p.startswith('.') for p in ruta.split('/') if p):
            self.send_error(404)
            return
        return super().do_GET()

    def do_POST(self):
        """Valida una solicitud de cálculo y convierte fallos en mensajes recuperables."""
        ruta = urlsplit(self.path).path
        if ruta not in ('/api/calcular', '/api/sistemas', '/api/iterativos', '/api/iterativos/pdf'):
            self.send_error(404)
            return
        origen = self.headers.get('Origin')
        if origen and urlsplit(origen).netloc != self.headers.get('Host'):
            return self._json({'ok':False,'error':'Origen de la solicitud no permitido.'},403)
        try:
            longitud = int(self.headers.get('Content-Length','0'))
            if not 0 < longitud <= 1000000:
                raise ValueError('La solicitud es demasiado grande o está vacía.')
            datos = json.loads(self.rfile.read(longitud))
            if not isinstance(datos, dict):
                raise ValueError('Se esperaba una operación con sus datos.')
            if ruta in ('/api/sistemas', '/api/iterativos'):
                datos['accion'] = ruta.rsplit('/', 1)[-1]
                return self._calculo_con_progreso(datos)
            if ruta == '/api/iterativos/pdf':
                from modulos.exportar_iterativos import crear_pdf_iterativos
                pdf = crear_pdf_iterativos(datos)
                self.send_response(200)
                self.send_header('Content-Type', 'application/pdf')
                self.send_header('Content-Disposition', 'attachment; filename="Gauss_Seidel_y_Jacobi.pdf"')
                self.send_header('Content-Length', str(len(pdf)))
                self.send_header('Cache-Control', 'no-store')
                self.end_headers()
                self.wfile.write(pdf)
                return
            resultado = ejecutar_operacion(datos)
            self._json({'ok':True,'resultado':resultado})
        except (ValueError, TypeError, KeyError, ArithmeticError) as error:
            self._json({'ok':False,'error':str(error), 'codigo':getattr(error, 'codigo', None)},400)
        except ImportError as error:
            self._json({'ok':False,'error':'Falta una dependencia. Ejecuta python -m pip install -r requirements.txt. '+str(error)},400)
        except Exception as error:
            self._json({'ok':False,'error':'No se pudo completar el cálculo. Revisa los datos. '+str(error)},400)

    def _calculo_con_progreso(self, datos):
        """Envía eventos del cálculo real y termina con el resultado o un error."""
        self.send_response(200)
        self.send_header('Content-Type', 'application/x-ndjson; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Connection', 'close')
        self.end_headers()
        self.close_connection = True

        def enviar(evento):
            cuerpo = json.dumps(evento, ensure_ascii=False, allow_nan=False)
            self.wfile.write((cuerpo + "\n").encode('utf-8'))
            self.wfile.flush()

        try:
            resultado = ejecutar_operacion(
                datos, progreso=lambda porcentaje, mensaje: enviar(
                    {'tipo':'progreso', 'porcentaje':porcentaje, 'mensaje':mensaje}),
            )
            enviar({'tipo':'resultado', 'resultado':resultado})
        except (ValueError, ArithmeticError, TypeError, KeyError) as error:
            enviar({'tipo':'error', 'error':str(error), 'codigo':getattr(error, 'codigo', None)})
        except (BrokenPipeError, ConnectionResetError):
            pass



def crear_servidor(puerto=8765):
    """Crea un servidor restringido a este equipo; admite un puerto automático."""
    manejador = partial(ServidorCalculadora, directory=str(RAIZ))
    return ThreadingHTTPServer(('127.0.0.1',puerto), manejador)


def main():
    """Abre la interfaz o la consola; permite --sin-abrir para pruebas locales."""
    parser = argparse.ArgumentParser(description='NexoLineal · Programa 8')
    parser.add_argument('--consola', action='store_true')
    parser.add_argument('--sin-abrir', action='store_true')
    parser.add_argument('--puerto', type=int, default=8765)
    args = parser.parse_args()
    if args.consola:
        from modulos.consola import menu_principal
        return menu_principal()
    try:
        servidor = crear_servidor(args.puerto)
    except OSError:
        servidor = crear_servidor(0)
    url = f'http://127.0.0.1:{servidor.server_port}/'
    print('NexoLineal · Programa 8\n'+url+'\nMantén esta consola abierta. Ctrl+C para salir.',flush=True)
    if not args.sin_abrir:
        webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print('\nHasta luego.')
    finally:
        servidor.server_close()


if __name__ == '__main__':
    main()

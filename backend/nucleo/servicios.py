"""
nucleo/servicios.py — Logging, métricas del sistema y servidor local de assets.
"""

import os
import sys
import time
import json
import threading
import urllib.parse
from datetime import datetime
from pathlib import Path
from collections import deque

import psutil
from bottle import Bottle, response, static_file


# ================================================================
# Sistema de Logging
# ================================================================

class SalidaLog:
    """Log con historial en memoria para el frontend."""
    
    def __init__(self, max_entradas: int = 200):
        self.historial = deque(maxlen=max_entradas)
        self.ventana = None  # pywebview window ref
        self._lock = threading.Lock()
    
    def log(self, mensaje: str, nivel: str = "info"):
        entrada = {
            "ts": datetime.now().isoformat(),
            "nivel": nivel,
            "mensaje": mensaje,
        }
        with self._lock:
            self.historial.append(entrada)
        
        # Emitir al frontend si hay ventana activa
        if self.ventana:
            try:
                self.ventana.evaluate_js(
                    f"window.dispatchEvent(new CustomEvent('log', {{detail: {json.dumps(entrada)}}}));"
                )
            except Exception:
                pass
        
        # También a consola
        icono = {"info": "ℹ️", "warn": "⚠️", "error": "❌", "ok": "✅"}.get(nivel, "📋")
        print(f"{icono} [{nivel.upper()}] {mensaje}")
    
    def info(self, msg): self.log(msg, "info")
    def warn(self, msg): self.log(msg, "warn")
    def error(self, msg): self.log(msg, "error")
    def ok(self, msg): self.log(msg, "ok")


# Instancias globales
salida_log = SalidaLog()
error_log = SalidaLog(max_entradas=50)


def configurar_logs():
    """Configura el sistema de logging al arranque."""
    salida_log.info("PropHunter inicializando...")


# ================================================================
# Métricas del Sistema
# ================================================================

def obtener_metricas() -> dict:
    """Retorna métricas de CPU, RAM y disco."""
    try:
        mem = psutil.virtual_memory()
        disco = psutil.disk_usage(os.path.abspath("."))
        return {
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "ram_total_gb": round(mem.total / (1024**3), 1),
            "ram_usada_gb": round(mem.used / (1024**3), 1),
            "ram_percent": mem.percent,
            "disco_total_gb": round(disco.total / (1024**3), 1),
            "disco_libre_gb": round(disco.free / (1024**3), 1),
            "disco_percent": disco.percent,
            "pid": os.getpid(),
            "uptime": time.time(),
        }
    except Exception as e:
        return {"error": str(e)}


# ================================================================
# Servidor Local de Assets (Bottle)
# ================================================================

_app_bottle = Bottle()


@_app_bottle.route('/health')
def health():
    response.content_type = 'application/json'
    return json.dumps({"status": "ok", "app": "PropHunter"})


@_app_bottle.route('/file')
def servir_archivo():
    """Sirve un archivo local por ruta completa."""
    from bottle import request
    ruta = request.params.get("path", "")
    ruta = urllib.parse.unquote(ruta)
    if not ruta or not os.path.exists(ruta):
        response.status = 404
        return "Archivo no encontrado"
    
    directorio = os.path.dirname(ruta)
    nombre = os.path.basename(ruta)
    return static_file(nombre, root=directorio)


def iniciar_servidor(puerto: int = None):
    """Inicia el servidor Bottle en un hilo daemon."""
    if puerto is None:
        puerto = int(os.environ.get("ASSET_SERVER_PORT", 8770))
    
    def _run():
        try:
            _app_bottle.run(host='127.0.0.1', port=puerto, quiet=True)
        except Exception as e:
            salida_log.error(f"Error al iniciar servidor de assets: {e}")
    
    hilo = threading.Thread(target=_run, daemon=True)
    hilo.start()
    salida_log.info(f"Servidor de assets en http://127.0.0.1:{puerto}")


# ================================================================
# Utilidades del Sistema
# ================================================================

def abrir_ruta(ruta: str) -> bool:
    """Abre un archivo o carpeta con el programa predeterminado del sistema."""
    try:
        os.startfile(ruta)
        return True
    except Exception as e:
        salida_log.error(f"No se pudo abrir: {ruta} — {e}")
        return False

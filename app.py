"""
██████  ██████   ██████  ██████  ██   ██ ██    ██ ███    ██ ████████ ███████ ██████
██   ██ ██   ██ ██    ██ ██   ██ ██   ██ ██    ██ ████   ██    ██    ██      ██   ██
██████  ██████  ██    ██ ██████  ███████ ██    ██ ██ ██  ██    ██    █████   ██████
██      ██   ██ ██    ██ ██      ██   ██ ██    ██ ██  ██ ██    ██    ██      ██   ██
██      ██   ██  ██████  ██      ██   ██  ██████  ██   ████    ██    ███████ ██   ██

app.py — Punto de entrada principal.
Orquesta backend Python + frontend Next.js via pywebview.
"""

import os
import sys
import json
import threading
import urllib.parse
import webview
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Importaciones del motor
from backend.nucleo.base import datos, config
from backend.nucleo.servicios import configurar_logs, salida_log, error_log, iniciar_servidor, obtener_metricas, abrir_ruta
from backend.scraper.motor import MotorScraping
from backend.exportador.exportar import exportar


# ================================================================
# API Bridge (Python ↔ Frontend)
# ================================================================

class API:
    """Expone métodos al frontend via pywebview js_api."""
    
    def __init__(self):
        self._motor = MotorScraping()
    
    # ── Setup ──────────────────────────────────────────────────
    
    def get_initial_setup(self):
        """Retorna el estado inicial para el frontend."""
        return {
            "inicializado": datos.esta_inicializado(),
            "config": config.obtener_todo(),
            "portales": self._motor.listar_portales(),
            "version": os.environ.get("APP_VERSION", "1.0.0"),
        }
    
    def save_config(self, clave, valor):
        config.establecer(clave, valor)
    
    def load_config(self, clave):
        return config.obtener(clave)
    
    # ── Scraping ───────────────────────────────────────────────
    
    def get_portales(self):
        """Lista los portales disponibles con su info."""
        return self._motor.listar_portales()
    
    def buscar_propiedades(self, portal_slug, filtros):
        """Ejecuta una búsqueda en un portal."""
        return self._motor.buscar(portal_slug, filtros)
    
    def buscar_propiedades_async(self, portal_slug, filtros):
        """Lanza una búsqueda en background."""
        return self._motor.buscar_async(portal_slug, filtros)
    
    def buscar_multi(self, portal_slugs, filtros):
        """Busca en múltiples portales."""
        return self._motor.buscar_multi(portal_slugs, filtros)
    
    def get_estado_scraping(self):
        """Estado actual del motor de scraping."""
        return self._motor.estado
    
    def detalle_propiedad(self, portal_slug, url):
        """Obtiene detalle completo de una propiedad."""
        return self._motor.detalle(portal_slug, url)
    
    # ── Exportación ────────────────────────────────────────────
    
    def exportar_resultados(self, propiedades, formato="csv", nombre=None):
        """Exporta propiedades a archivo."""
        return exportar(propiedades, formato=formato, nombre=nombre)
    
    # ── Sistema ────────────────────────────────────────────────
    
    def browse_folder(self):
        """Abre diálogo de selección de carpeta."""
        if webview.windows:
            res = webview.windows[0].create_file_dialog(webview.FOLDER_DIALOG)
            return res[0] if res else None
        return None
    
    def open_file(self, ruta):
        return abrir_ruta(ruta)
    
    def open_folder(self, ruta):
        return abrir_ruta(os.path.dirname(ruta))
    
    def get_system_metrics(self):
        return obtener_metricas()
    
    def get_recent_logs(self):
        return list(salida_log.historial)
    
    def get_username(self):
        return os.getlogin() or "Usuario"


# ================================================================
# Main
# ================================================================

if __name__ == '__main__':
    configurar_logs()
    iniciar_servidor()
    
    api = API()
    
    # Resolver ruta del frontend
    try:
        base_path = sys._MEIPASS  # PyInstaller bundle
    except AttributeError:
        base_path = os.path.abspath(".")
    
    html_path = os.path.join(base_path, 'frontend', 'out', 'index.html')
    
    if os.getenv("DEBUG") == "1":
        html_path = "http://localhost:3000"
        salida_log.info("Modo DEBUG — usando localhost:3000")
    elif not os.path.exists(html_path):
        salida_log.warn(f"Frontend no encontrado en: {html_path}")
        salida_log.info("Usa DEBUG=1 para desarrollo con Next.js dev server")
    
    # Crear ventana
    titulo = os.environ.get("WINDOW_TITLE", "PropHunter v1.0")
    
    window = webview.create_window(
        titulo,
        url=html_path,
        js_api=api,
        width=1400,
        height=900,
        min_size=(900, 600),
        background_color='#E2EDEB',
    )
    
    salida_log.ventana = window
    error_log.ventana = window
    
    salida_log.ok("PropHunter listo 🏠")
    
    webview.start(debug=True if os.getenv("DEBUG") else False)

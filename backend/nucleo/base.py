"""
██████  ██████   ██████  ██████  ██   ██ ██    ██ ███    ██ ████████ ███████ ██████
██   ██ ██   ██ ██    ██ ██   ██ ██   ██ ██    ██ ████   ██    ██    ██      ██   ██
██████  ██████  ██    ██ ██████  ███████ ██    ██ ██ ██  ██    ██    █████   ██████
██      ██   ██ ██    ██ ██      ██   ██ ██    ██ ██  ██ ██    ██    ██      ██   ██
██      ██   ██  ██████  ██      ██   ██  ██████  ██   ████    ██    ███████ ██   ██

nucleo/base.py — Gestión de rutas, datos y configuración global.
"""

import os
import json
from pathlib import Path
from dataclasses import dataclass, field


# ================================================================
# Rutas y Almacenamiento
# ================================================================

def obtener_ruta_datos():
    """Obtiene la ruta del contenedor de datos de PropHunter.
    Ubicación: AppData/Roaming/PropHunterData/
    """
    base = Path(os.environ.get("APPDATA", Path.home()))
    return base / "PropHunterData"


@dataclass
class GestorDatos:
    """Gestiona las rutas y la persistencia de datos de la aplicación."""
    
    raiz_datos: Path = field(default_factory=obtener_ruta_datos)
    
    def __post_init__(self):
        self.raiz_datos.mkdir(parents=True, exist_ok=True)
        
        # Subdirectorios principales
        self.dir_cache       = self.raiz_datos / "cache"
        self.dir_config      = self.raiz_datos / "config"
        self.dir_resultados  = self.raiz_datos / "resultados"
        self.dir_exportados  = self.raiz_datos / "exportados"
        self.dir_registros   = self.raiz_datos / "registros"
        
        # Archivos de configuración
        self.archivo_config  = self.dir_config / "config.json"
        self.archivo_puntero = self.raiz_datos / ".initialized"
        
        # Crear estructura
        for d in [self.dir_cache, self.dir_config, self.dir_resultados, 
                  self.dir_exportados, self.dir_registros]:
            d.mkdir(parents=True, exist_ok=True)
    
    def esta_inicializado(self) -> bool:
        """Chequea si la app ya fue configurada al menos una vez."""
        return self.archivo_puntero.exists()
    
    def marcar_inicializado(self):
        """Marca la app como configurada."""
        self.archivo_puntero.touch()
    
    def establecer_ruta_contenedor(self, nueva_ruta: str) -> bool:
        """Cambia la ubicación del contenedor de datos."""
        try:
            p = Path(nueva_ruta)
            p.mkdir(parents=True, exist_ok=True)
            self.raiz_datos = p
            self.__post_init__()
            return True
        except Exception as e:
            print(f"[NUCLEO] Error al cambiar ruta: {e}")
            return False


# ================================================================
# Configuración Global
# ================================================================

class GestorConfig:
    """Configuración persistente en JSON."""
    
    DEFAULTS = {
        "tema": "dark",
        "idioma": "es",
        "rate_limit_ms": 2000,
        "max_resultados_por_pagina": 50,
        "proxy_habilitado": False,
        "proxy_url": "",
        "user_agent_rotation": True,
        "exportar_formato_default": "csv",
        "notificaciones": True,
        "primera_vez": True,
    }
    
    def __init__(self, archivo: Path):
        self.archivo = archivo
        self.config = {}
        self._cargar()
    
    def _cargar(self):
        """Carga la configuración desde disco, o crea defaults."""
        if self.archivo.exists():
            try:
                with open(self.archivo, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.config = {}
        
        # Merge con defaults (no pisamos valores existentes)
        modificado = False
        for clave, default in self.DEFAULTS.items():
            if clave not in self.config:
                self.config[clave] = default
                modificado = True
        
        if modificado:
            self._guardar()
    
    def _guardar(self):
        """Persiste la configuración a disco."""
        self.archivo.parent.mkdir(parents=True, exist_ok=True)
        with open(self.archivo, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def obtener(self, clave: str, default=None):
        return self.config.get(clave, default)
    
    def establecer(self, clave: str, valor):
        self.config[clave] = valor
        self._guardar()
    
    def obtener_todo(self) -> dict:
        return dict(self.config)


# ================================================================
# Instancias Globales
# ================================================================

datos = GestorDatos()
config = GestorConfig(datos.archivo_config)

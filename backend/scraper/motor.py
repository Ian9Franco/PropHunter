"""
scraper/motor.py — Motor central de scraping.

Descubre modelos automáticamente de la carpeta /modelos/ y
orquesta búsquedas, detalle y estado en tiempo real.
"""

import os
import sys
import json
import importlib
import inspect
import threading
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

from backend.scraper.base_model import ModeloPortal, FiltrosBusqueda, Propiedad
from backend.nucleo.servicios import salida_log


# ================================================================
# Motor de Scraping
# ================================================================

class MotorScraping:
    """Orquestador central. Descubre modelos, ejecuta búsquedas y reporta estado."""
    
    def __init__(self):
        self._modelos: Dict[str, ModeloPortal] = {}
        self._estado = {
            "activo": False,
            "portal": "",
            "progreso": 0,
            "total": 0,
            "mensaje": "Inactivo",
            "resultados_parciales": [],
        }
        self._lock = threading.Lock()
        self._hilo_actual: Optional[threading.Thread] = None
        
        # Auto-discovery de modelos
        self._descubrir_modelos()
    
    # ── Discovery ──────────────────────────────────────────────
    
    def _descubrir_modelos(self):
        """Busca y registra automáticamente todos los modelos en /modelos/."""
        modelos_dir = self._obtener_dir_modelos()
        
        if not modelos_dir.exists():
            salida_log.warn(f"Directorio de modelos no encontrado: {modelos_dir}")
            return
        
        for archivo in modelos_dir.glob("*.py"):
            if archivo.name.startswith("_"):
                continue
            
            nombre_modulo = archivo.stem
            try:
                # Importar dinámicamente
                spec = importlib.util.spec_from_file_location(
                    f"modelos.{nombre_modulo}", str(archivo)
                )
                modulo = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(modulo)
                
                # Buscar clases que hereden de ModeloPortal
                for nombre, obj in inspect.getmembers(modulo, inspect.isclass):
                    if (issubclass(obj, ModeloPortal) and 
                        obj is not ModeloPortal and
                        not inspect.isabstract(obj)):
                        
                        instancia = obj()
                        self._modelos[instancia.slug] = instancia
                        salida_log.info(f"Modelo cargado: {instancia.nombre} ({instancia.slug})")
            
            except Exception as e:
                salida_log.error(f"Error cargando modelo '{nombre_modulo}': {e}")
    
    def _obtener_dir_modelos(self) -> Path:
        """Retorna la ruta del directorio de modelos."""
        try:
            base = Path(sys._MEIPASS)  # PyInstaller
        except AttributeError:
            base = Path(os.path.abspath("."))
        return base / "modelos"
    
    # ── API Pública ────────────────────────────────────────────
    
    def listar_portales(self) -> List[dict]:
        """Retorna la info de todos los portales disponibles."""
        return [m.info() for m in self._modelos.values()]
    
    def obtener_modelo(self, slug: str) -> Optional[ModeloPortal]:
        """Obtiene un modelo por su slug."""
        return self._modelos.get(slug)
    
    @property
    def estado(self) -> dict:
        """Estado actual del motor para el frontend."""
        with self._lock:
            return dict(self._estado)
    
    def buscar(self, portal_slug: str, filtros_dict: dict) -> List[dict]:
        """Ejecuta una búsqueda en un portal específico.
        
        Args:
            portal_slug: Slug del portal (ej: 'zonaprop')
            filtros_dict: Diccionario de filtros del frontend
        
        Returns:
            Lista de propiedades como diccionarios.
        """
        modelo = self._modelos.get(portal_slug)
        if not modelo:
            salida_log.error(f"Portal no encontrado: {portal_slug}")
            return []
        
        if not modelo.activo:
            salida_log.warn(f"Portal desactivado: {modelo.nombre}")
            return []
        
        # Convertir dict a FiltrosBusqueda
        filtros = FiltrosBusqueda(**{
            k: v for k, v in filtros_dict.items() 
            if hasattr(FiltrosBusqueda, k)
        })
        
        with self._lock:
            self._estado.update({
                "activo": True,
                "portal": modelo.nombre,
                "progreso": 0,
                "mensaje": f"Buscando en {modelo.nombre}...",
                "resultados_parciales": [],
            })
        
        salida_log.info(f"Iniciando búsqueda en {modelo.nombre}: {filtros.operacion} - {filtros.ubicacion}")
        
        try:
            resultados = modelo.buscar(filtros)
            resultado_dicts = [p.to_dict() for p in resultados]
            
            with self._lock:
                self._estado.update({
                    "activo": False,
                    "progreso": 100,
                    "mensaje": f"✅ {len(resultados)} resultados de {modelo.nombre}",
                    "resultados_parciales": resultado_dicts,
                })
            
            salida_log.ok(f"Búsqueda completada: {len(resultados)} propiedades")
            return resultado_dicts
        
        except Exception as e:
            with self._lock:
                self._estado.update({
                    "activo": False,
                    "progreso": 0,
                    "mensaje": f"❌ Error: {str(e)}",
                })
            salida_log.error(f"Error en búsqueda: {e}")
            return []
    
    def buscar_async(self, portal_slug: str, filtros_dict: dict):
        """Lanza una búsqueda en un hilo separado."""
        if self._hilo_actual and self._hilo_actual.is_alive():
            salida_log.warn("Ya hay una búsqueda en progreso.")
            return False
        
        self._hilo_actual = threading.Thread(
            target=self.buscar,
            args=(portal_slug, filtros_dict),
            daemon=True,
        )
        self._hilo_actual.start()
        return True
    
    def detalle(self, portal_slug: str, url: str) -> Optional[dict]:
        """Obtiene el detalle de una propiedad."""
        modelo = self._modelos.get(portal_slug)
        if not modelo:
            return None
        
        try:
            prop = modelo.detalle(url)
            return prop.to_dict() if prop else None
        except Exception as e:
            salida_log.error(f"Error obteniendo detalle: {e}")
            return None
    
    def buscar_multi(self, portal_slugs: List[str], filtros_dict: dict) -> List[dict]:
        """Busca en múltiples portales a la vez."""
        todos = []
        for slug in portal_slugs:
            resultados = self.buscar(slug, filtros_dict)
            todos.extend(resultados)
        return todos

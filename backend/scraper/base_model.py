"""
scraper/base_model.py — Clase base abstracta para modelos de portales inmobiliarios.

Cada portal (ZonaProp, ArgenProp, etc.) hereda de ModeloPortal e implementa
los métodos abstractos. El motor los descubre automáticamente.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


# ================================================================
# Dataclass normalizada de Propiedad
# ================================================================

@dataclass
class Propiedad:
    """Representa una propiedad inmobiliaria normalizada."""
    
    # Identificación
    id: str = ""                           # ID único (portal_slug + id_externo)
    url: str = ""                          # URL original en el portal
    portal: str = ""                       # Nombre del portal de origen
    
    # Datos principales
    titulo: str = ""
    descripcion: str = ""
    tipo: str = ""                         # Departamento, Casa, PH, Local, etc.
    operacion: str = ""                    # Venta, Alquiler, Temporal
    
    # Precio
    precio: float = 0.0
    moneda: str = "USD"                    # USD, ARS
    precio_m2: float = 0.0                 # Precio por metro cuadrado
    expensas: float = 0.0
    
    # Ubicación
    direccion: str = ""
    barrio: str = ""
    ciudad: str = ""
    provincia: str = ""
    latitud: float = 0.0
    longitud: float = 0.0
    
    # Características
    superficie_total: float = 0.0          # m²
    superficie_cubierta: float = 0.0       # m²
    ambientes: int = 0
    dormitorios: int = 0
    banos: int = 0
    cochera: bool = False
    pileta: bool = False
    antiguedad: int = -1                   # Años, -1 = desconocido
    pisos: int = 0
    
    # Media
    fotos: List[str] = field(default_factory=list)   # URLs de fotos
    video_url: str = ""
    tour_360_url: str = ""
    
    # Metadata
    fecha_publicacion: str = ""
    fecha_scraping: str = field(default_factory=lambda: datetime.now().isoformat())
    inmobiliaria: str = ""
    contacto: str = ""
    
    # Extra (datos crudos del portal)
    raw_data: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        """Convierte a diccionario para serialización."""
        return {
            "id": self.id,
            "url": self.url,
            "portal": self.portal,
            "titulo": self.titulo,
            "descripcion": self.descripcion,
            "tipo": self.tipo,
            "operacion": self.operacion,
            "precio": self.precio,
            "moneda": self.moneda,
            "precio_m2": self.precio_m2,
            "expensas": self.expensas,
            "direccion": self.direccion,
            "barrio": self.barrio,
            "ciudad": self.ciudad,
            "provincia": self.provincia,
            "latitud": self.latitud,
            "longitud": self.longitud,
            "superficie_total": self.superficie_total,
            "superficie_cubierta": self.superficie_cubierta,
            "ambientes": self.ambientes,
            "dormitorios": self.dormitorios,
            "banos": self.banos,
            "cochera": self.cochera,
            "pileta": self.pileta,
            "antiguedad": self.antiguedad,
            "pisos": self.pisos,
            "fotos": self.fotos,
            "video_url": self.video_url,
            "tour_360_url": self.tour_360_url,
            "fecha_publicacion": self.fecha_publicacion,
            "fecha_scraping": self.fecha_scraping,
            "inmobiliaria": self.inmobiliaria,
            "contacto": self.contacto,
        }


# ================================================================
# Filtros de Búsqueda
# ================================================================

@dataclass
class FiltrosBusqueda:
    """Filtros normalizados que el frontend envía al motor."""
    
    operacion: str = "venta"               # venta, alquiler, temporal
    tipo_propiedad: str = ""               # departamento, casa, ph, local, terreno
    ubicacion: str = ""                    # Texto libre (barrio, ciudad, etc.)
    
    precio_min: float = 0
    precio_max: float = 0
    moneda: str = "USD"
    
    superficie_min: float = 0
    superficie_max: float = 0
    
    ambientes_min: int = 0
    ambientes_max: int = 0
    dormitorios_min: int = 0
    
    cochera: Optional[bool] = None
    pileta: Optional[bool] = None
    
    pagina: int = 1
    resultados_por_pagina: int = 20
    
    orden: str = "relevancia"              # relevancia, precio_asc, precio_desc, fecha


# ================================================================
# Clase Base Abstracta
# ================================================================

class ModeloPortal(ABC):
    """Clase base que todo modelo de portal debe heredar.
    
    Para crear un nuevo modelo:
    1. Crear archivo en /modelos/mi_portal.py
    2. Heredar de ModeloPortal
    3. Implementar los métodos abstractos
    4. El motor lo descubre automáticamente
    """
    
    @property
    @abstractmethod
    def nombre(self) -> str:
        """Nombre legible del portal. Ej: 'ZonaProp'"""
        pass
    
    @property
    @abstractmethod
    def slug(self) -> str:
        """Identificador único del portal. Ej: 'zonaprop'"""
        pass
    
    @property
    @abstractmethod
    def url_base(self) -> str:
        """URL base del portal. Ej: 'https://www.zonaprop.com.ar'"""
        pass
    
    @property
    def icono(self) -> str:
        """Emoji o nombre de icono para la UI."""
        return "🏠"
    
    @property
    def pais(self) -> str:
        """País del portal."""
        return "Argentina"
    
    @property
    def activo(self) -> bool:
        """Si el modelo está habilitado y funcional."""
        return True
    
    @abstractmethod
    def buscar(self, filtros: FiltrosBusqueda) -> List[Propiedad]:
        """Ejecuta una búsqueda en el portal con los filtros dados.
        
        Returns:
            Lista de Propiedad con los resultados.
        """
        pass
    
    @abstractmethod
    def detalle(self, url: str) -> Optional[Propiedad]:
        """Obtiene el detalle completo de una propiedad por su URL.
        
        Returns:
            Propiedad con todos los campos posibles, o None si falla.
        """
        pass
    
    def info(self) -> dict:
        """Retorna metadata del portal para el frontend."""
        return {
            "nombre": self.nombre,
            "slug": self.slug,
            "url_base": self.url_base,
            "icono": self.icono,
            "pais": self.pais,
            "activo": self.activo,
        }

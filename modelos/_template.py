"""
_template.py — Template para crear un nuevo modelo de portal.

██████  CÓMO CREAR UN NUEVO MODELO  ██████

1. Copiar este archivo y renombrarlo al nombre del portal (ej: idealista.py)
2. Reemplazar la clase TemplatePortal con el nombre correcto
3. Implementar buscar() y detalle()
4. Reiniciar la app — el motor lo carga automáticamente

IMPORTANTE: El archivo NO debe empezar con _ (guión bajo) para ser auto-descubierto.
"""

import sys
import os

# Agregar root al path para imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from typing import List, Optional
from backend.scraper.base_model import ModeloPortal, FiltrosBusqueda, Propiedad
from backend.scraper.utilidades import cliente, parsear_html, extraer_texto, extraer_numero


class TemplatePortal(ModeloPortal):
    """⚠️ TEMPLATE — No renombrar este archivo. Copialo para crear tu modelo."""
    
    @property
    def nombre(self) -> str:
        return "Portal Template"
    
    @property
    def slug(self) -> str:
        return "template"
    
    @property
    def url_base(self) -> str:
        return "https://www.ejemplo.com"
    
    @property
    def icono(self) -> str:
        return "🏗️"
    
    @property
    def activo(self) -> bool:
        # Desactivado por default — el template no debe usarse real
        return False
    
    def _construir_url(self, filtros: FiltrosBusqueda) -> str:
        """Construye la URL de búsqueda del portal según los filtros."""
        # Ejemplo:
        # base = f"{self.url_base}/{filtros.operacion}s/{filtros.tipo_propiedad}"
        # params = []
        # if filtros.precio_min: params.append(f"precio-desde-{filtros.precio_min}")
        # ...
        raise NotImplementedError("Implementar la construcción de URL para este portal")
    
    def _parsear_listado(self, html: str) -> List[Propiedad]:
        """Parsea la página de resultados y extrae propiedades."""
        soup = parsear_html(html)
        propiedades = []
        
        # Ejemplo genérico:
        # for card in soup.select(".listing-item"):
        #     prop = Propiedad(
        #         portal=self.slug,
        #         titulo=extraer_texto(card.select_one(".title")),
        #         precio=extraer_numero(extraer_texto(card.select_one(".price"))),
        #         ...
        #     )
        #     propiedades.append(prop)
        
        return propiedades
    
    def buscar(self, filtros: FiltrosBusqueda) -> List[Propiedad]:
        """Busca propiedades en el portal."""
        url = self._construir_url(filtros)
        resp = cliente.get(url)
        if not resp:
            return []
        return self._parsear_listado(resp.text)
    
    def detalle(self, url: str) -> Optional[Propiedad]:
        """Obtiene el detalle completo de una propiedad."""
        resp = cliente.get(url)
        if not resp:
            return None
        
        soup = parsear_html(resp.text)
        # Parsear detalle completo...
        return None

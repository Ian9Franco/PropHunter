"""
modelos/argenprop.py — Scraper para ArgenProp (Argentina).
https://www.argenprop.com

Portal inmobiliario argentino con URLs basadas en slugs de ubicación.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from typing import List, Optional
from backend.scraper.base_model import ModeloPortal, FiltrosBusqueda, Propiedad
from backend.scraper.utilidades import cliente, parsear_html, extraer_texto, extraer_numero, extraer_entero


class ModeloArgenProp(ModeloPortal):
    
    @property
    def nombre(self) -> str:
        return "ArgenProp"
    
    @property
    def slug(self) -> str:
        return "argenprop"
    
    @property
    def url_base(self) -> str:
        return "https://www.argenprop.com"
    
    @property
    def icono(self) -> str:
        return "🔵"
    
    @property
    def pais(self) -> str:
        return "Argentina"
    
    def _construir_url(self, filtros: FiltrosBusqueda) -> str:
        """Construye URL de búsqueda ArgenProp.
        
        Formato: /departamento-venta-barrio-palermo
        """
        partes = []
        
        tipo_map = {
            "departamento": "departamento",
            "casa": "casa",
            "ph": "ph",
            "local": "local",
            "terreno": "terreno",
            "oficina": "oficina",
        }
        tipo = tipo_map.get(filtros.tipo_propiedad, "departamento")
        partes.append(tipo)
        
        op_map = {"venta": "venta", "alquiler": "alquiler", "temporal": "alquiler-temporario"}
        operacion = op_map.get(filtros.operacion, "venta")
        partes.append(operacion)
        
        if filtros.ubicacion:
            ubicacion_slug = filtros.ubicacion.lower().replace(" ", "-").replace(",", "")
            partes.append(ubicacion_slug)
        
        url = f"{self.url_base}/{'-'.join(partes)}"
        
        # Query params
        params = []
        if filtros.precio_min:
            params.append(f"precioMinimo={int(filtros.precio_min)}")
        if filtros.precio_max:
            params.append(f"precioMaximo={int(filtros.precio_max)}")
        if filtros.ambientes_min:
            params.append(f"ambientesMinimo={filtros.ambientes_min}")
        if filtros.pagina > 1:
            params.append(f"pagina={filtros.pagina}")
        
        if params:
            url += "?" + "&".join(params)
        
        return url
    
    def _parsear_listado(self, html: str) -> List[Propiedad]:
        """Parsea resultados de ArgenProp."""
        soup = parsear_html(html)
        propiedades = []
        
        cards = soup.select(".listing__item, .card, [data-item-type='posting']")
        
        for card in cards:
            try:
                prop = Propiedad(portal=self.slug)
                
                link = card.select_one("a[href]")
                if link:
                    href = link.get("href", "")
                    prop.url = href if href.startswith("http") else f"{self.url_base}{href}"
                    prop.titulo = extraer_texto(link.select_one(".card__title, h2")) or extraer_texto(link)
                
                precio_elem = card.select_one(".card__price, .price")
                if precio_elem:
                    texto = extraer_texto(precio_elem)
                    prop.moneda = "USD" if "USD" in texto or "U$S" in texto else "ARS"
                    prop.precio = extraer_numero(texto)
                
                ubicacion = card.select_one(".card__address, .address")
                if ubicacion:
                    prop.direccion = extraer_texto(ubicacion)
                
                features = card.select(".card__main-features li, .cardFeatures span")
                for feat in features:
                    texto = extraer_texto(feat).lower()
                    if "m²" in texto or "m2" in texto:
                        num = extraer_numero(texto)
                        if not prop.superficie_total:
                            prop.superficie_total = num
                    elif "amb" in texto:
                        prop.ambientes = extraer_entero(texto)
                    elif "dorm" in texto:
                        prop.dormitorios = extraer_entero(texto)
                    elif "baño" in texto:
                        prop.banos = extraer_entero(texto)
                
                imgs = card.select("img[src], img[data-src]")
                for img in imgs:
                    src = img.get("data-src") or img.get("src", "")
                    if src and "logo" not in src.lower():
                        prop.fotos.append(src)
                
                if prop.url:
                    prop.id = f"argenprop_{hash(prop.url) % 10**8}"
                
                if prop.titulo:
                    propiedades.append(prop)
            except Exception:
                continue
        
        return propiedades
    
    def buscar(self, filtros: FiltrosBusqueda) -> List[Propiedad]:
        url = self._construir_url(filtros)
        print(f"[ArgenProp] Buscando: {url}")
        resp = cliente.get(url)
        if not resp:
            return []
        return self._parsear_listado(resp.text)
    
    def detalle(self, url: str) -> Optional[Propiedad]:
        resp = cliente.get(url)
        if not resp:
            return None
        
        soup = parsear_html(resp.text)
        prop = Propiedad(portal=self.slug, url=url)
        
        h1 = soup.select_one("h1")
        prop.titulo = extraer_texto(h1)
        
        desc = soup.select_one(".section-description, .description")
        prop.descripcion = extraer_texto(desc)
        
        return prop

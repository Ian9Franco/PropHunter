"""
modelos/zonaprop.py — Scraper para ZonaProp (Argentina).
https://www.zonaprop.com.ar

Portal líder de inmuebles en Argentina con estructura de URLs SEO-friendly.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from typing import List, Optional
from backend.scraper.base_model import ModeloPortal, FiltrosBusqueda, Propiedad
from backend.scraper.utilidades import cliente, parsear_html, extraer_texto, extraer_numero, extraer_entero


class ModeloZonaProp(ModeloPortal):
    
    @property
    def nombre(self) -> str:
        return "ZonaProp"
    
    @property
    def slug(self) -> str:
        return "zonaprop"
    
    @property
    def url_base(self) -> str:
        return "https://www.zonaprop.com.ar"
    
    @property
    def icono(self) -> str:
        return "🟠"
    
    @property
    def pais(self) -> str:
        return "Argentina"
    
    # ── URL Builder ────────────────────────────────────────────
    
    def _construir_url(self, filtros: FiltrosBusqueda) -> str:
        """Construye URL de búsqueda ZonaProp.
        
        Formato: /departamentos-venta-palermo.html
        """
        partes = []
        
        # Tipo de propiedad
        tipo_map = {
            "departamento": "departamentos",
            "casa": "casas",
            "ph": "ph",
            "local": "locales-comerciales",
            "terreno": "terrenos",
            "oficina": "oficinas",
            "cochera": "cocheras",
        }
        tipo = tipo_map.get(filtros.tipo_propiedad, "inmuebles")
        partes.append(tipo)
        
        # Operación
        op_map = {"venta": "venta", "alquiler": "alquiler", "temporal": "alquiler-temporal"}
        operacion = op_map.get(filtros.operacion, "venta")
        partes.append(operacion)
        
        # Ubicación
        if filtros.ubicacion:
            ubicacion_slug = filtros.ubicacion.lower().replace(" ", "-").replace(",", "")
            partes.append(ubicacion_slug)
        
        url = f"{self.url_base}/{'-'.join(partes)}.html"
        
        # Parámetros GET
        params = []
        if filtros.precio_min:
            params.append(f"precio-desde-{int(filtros.precio_min)}")
        if filtros.precio_max:
            params.append(f"precio-hasta-{int(filtros.precio_max)}")
        if filtros.superficie_min:
            params.append(f"superficie-desde-{int(filtros.superficie_min)}")
        if filtros.superficie_max:
            params.append(f"superficie-hasta-{int(filtros.superficie_max)}")
        if filtros.ambientes_min:
            params.append(f"ambientes-desde-{filtros.ambientes_min}")
        if filtros.pagina > 1:
            params.append(f"pagina-{filtros.pagina}")
        
        if params:
            url = url.replace(".html", f"-{'-'.join(params)}.html")
        
        return url
    
    # ── Parsers ────────────────────────────────────────────────
    
    def _parsear_listado(self, html: str) -> List[Propiedad]:
        """Parsea la página de resultados de ZonaProp."""
        soup = parsear_html(html)
        propiedades = []
        
        # ZonaProp usa cards con data attributes
        cards = soup.select("[data-posting-type]")
        if not cards:
            cards = soup.select(".postingCard, .CardContainer, [data-qa='posting']")
        
        for card in cards:
            try:
                prop = self._parsear_card(card)
                if prop:
                    propiedades.append(prop)
            except Exception as e:
                print(f"[ZonaProp] Error parseando card: {e}")
                continue
        
        return propiedades
    
    def _parsear_card(self, card) -> Optional[Propiedad]:
        """Parsea una card individual de resultado."""
        prop = Propiedad(portal=self.slug)
        
        # Título y URL
        link = card.select_one("a[href]")
        if link:
            href = link.get("href", "")
            prop.url = href if href.startswith("http") else f"{self.url_base}{href}"
            prop.titulo = extraer_texto(link)
        
        # Precio
        precio_elem = card.select_one("[data-qa='POSTING_CARD_PRICE'], .firstPrice, .price")
        if precio_elem:
            texto_precio = extraer_texto(precio_elem)
            prop.moneda = "USD" if "USD" in texto_precio or "U$S" in texto_precio else "ARS"
            prop.precio = extraer_numero(texto_precio)
        
        # Expensas
        expensas_elem = card.select_one("[data-qa='expensas'], .expensas")
        if expensas_elem:
            prop.expensas = extraer_numero(extraer_texto(expensas_elem))
        
        # Ubicación
        ubicacion_elem = card.select_one("[data-qa='POSTING_CARD_LOCATION'], .postingAddress, .location")
        if ubicacion_elem:
            texto = extraer_texto(ubicacion_elem)
            partes = texto.split(",")
            prop.direccion = partes[0].strip() if partes else texto
            prop.barrio = partes[1].strip() if len(partes) > 1 else ""
            prop.ciudad = partes[2].strip() if len(partes) > 2 else ""
        
        # Características (superficie, ambientes, etc.)
        features = card.select("[data-qa='POSTING_CARD_FEATURES'] li, .postingMainFeatures span, .mainFeatures span")
        for feat in features:
            texto = extraer_texto(feat).lower()
            if "m²" in texto or "m2" in texto:
                num = extraer_numero(texto)
                if "cub" in texto:
                    prop.superficie_cubierta = num
                elif not prop.superficie_total:
                    prop.superficie_total = num
            elif "amb" in texto:
                prop.ambientes = extraer_entero(texto)
            elif "dorm" in texto or "hab" in texto:
                prop.dormitorios = extraer_entero(texto)
            elif "baño" in texto or "bano" in texto:
                prop.banos = extraer_entero(texto)
            elif "cochera" in texto or "garage" in texto:
                prop.cochera = True
        
        # Fotos
        imgs = card.select("img[src], img[data-src]")
        for img in imgs:
            src = img.get("data-src") or img.get("src", "")
            if src and "logo" not in src.lower() and "icon" not in src.lower():
                prop.fotos.append(src)
        
        # Generar ID único
        if prop.url:
            prop.id = f"zonaprop_{prop.url.split('-')[-1].replace('.html', '')}"
        
        return prop if prop.titulo else None
    
    # ── API ────────────────────────────────────────────────────
    
    def buscar(self, filtros: FiltrosBusqueda) -> List[Propiedad]:
        url = self._construir_url(filtros)
        from backend.nucleo.servicios import salida_log
        salida_log.info(f"[ZonaProp] Solicitando URL: {url}")
        
        resp = cliente.get(url)
        if not resp:
            salida_log.error(f"[ZonaProp] Falló la conexión (timeout o error de red)")
            return []
        
        salida_log.info(f"[ZonaProp] STATUS {resp.status_code}")
        
        if resp.status_code != 200:
            salida_log.error(f"[ZonaProp] HTTP Error {resp.status_code}. El portal pudo haber bloqueado la llamada.")
            return []
            
        return self._parsear_listado(resp.text)
    
    def detalle(self, url: str) -> Optional[Propiedad]:
        resp = cliente.get(url)
        if not resp:
            return None
        
        soup = parsear_html(resp.text)
        prop = Propiedad(portal=self.slug, url=url)
        
        # Título
        h1 = soup.select_one("h1")
        prop.titulo = extraer_texto(h1)
        
        # Descripción
        desc = soup.select_one("[data-qa='POSTING_DESCRIPTION'], .section-description--content")
        prop.descripcion = extraer_texto(desc)
        
        # Precio
        precio = soup.select_one("[data-qa='POSTING_PRICE'], .price-value")
        if precio:
            texto = extraer_texto(precio)
            prop.moneda = "USD" if "USD" in texto or "U$S" in texto else "ARS"
            prop.precio = extraer_numero(texto)
        
        # Fotos
        for img in soup.select("[data-qa='POSTING_PHOTOS'] img, .gallery img"):
            src = img.get("data-src") or img.get("src", "")
            if src:
                prop.fotos.append(src)
        
        return prop

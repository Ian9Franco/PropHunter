"""
modelos/mercadolibre.py — Scraper para MercadoLibre Inmuebles (Argentina).
https://inmuebles.mercadolibre.com.ar

ML Inmuebles usa una estructura API-friendly con JSON embebido en las páginas.
"""

import sys
import os
import json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from typing import List, Optional
from backend.scraper.base_model import ModeloPortal, FiltrosBusqueda, Propiedad
from backend.scraper.utilidades import cliente, parsear_html, extraer_texto, extraer_numero, extraer_entero


class ModeloMercadoLibre(ModeloPortal):
    
    @property
    def nombre(self) -> str:
        return "MercadoLibre Inmuebles"
    
    @property
    def slug(self) -> str:
        return "mercadolibre"
    
    @property
    def url_base(self) -> str:
        return "https://inmuebles.mercadolibre.com.ar"
    
    @property
    def icono(self) -> str:
        return "🟡"
    
    @property
    def pais(self) -> str:
        return "Argentina"
    
    def _construir_url(self, filtros: FiltrosBusqueda) -> str:
        """Construye URL de búsqueda ML Inmuebles.
        
        Formato: /departamentos/venta/capital-federal/
        """
        partes = [self.url_base]
        
        tipo_map = {
            "departamento": "departamentos",
            "casa": "casas",
            "ph": "ph",
            "local": "locales",
            "terreno": "terrenos",
            "oficina": "oficinas",
        }
        tipo = tipo_map.get(filtros.tipo_propiedad, "departamentos")
        partes.append(tipo)
        
        op_map = {"venta": "venta", "alquiler": "alquiler", "temporal": "alquiler-temporal"}
        operacion = op_map.get(filtros.operacion, "venta")
        partes.append(operacion)
        
        if filtros.ubicacion:
            ubicacion_slug = filtros.ubicacion.lower().replace(" ", "-").replace(",", "")
            partes.append(ubicacion_slug)
        
        url = "/".join(partes) + "/"
        
        # Filtros ML
        params = []
        if filtros.precio_min:
            params.append(f"_PriceRange_{int(filtros.precio_min)}USD")
        if filtros.precio_max:
            params.append(f"-{int(filtros.precio_max)}USD")
        if filtros.pagina > 1:
            offset = (filtros.pagina - 1) * 48 + 1
            params.append(f"_Desde_{offset}")
        
        if params:
            url += "".join(params)
        
        return url
    
    def _parsear_listado(self, html: str) -> List[Propiedad]:
        """Parsea resultados de ML Inmuebles."""
        soup = parsear_html(html)
        propiedades = []
        
        # ML usa cards con clase específica
        cards = soup.select(".ui-search-result, .results-item, [class*='ui-search-layout__item']")
        
        for card in cards:
            try:
                prop = Propiedad(portal=self.slug)
                
                # URL y título
                link = card.select_one("a.ui-search-link, a[href*='MLA-']")
                if link:
                    prop.url = link.get("href", "")
                    titulo_elem = link.select_one("h2, .ui-search-item__title")
                    prop.titulo = extraer_texto(titulo_elem) if titulo_elem else extraer_texto(link)
                
                # Precio
                precio_container = card.select_one(".ui-search-price, .price-tag")
                if precio_container:
                    moneda_elem = precio_container.select_one(".ui-search-price__currency-symbol, .price-tag-symbol")
                    monto_elem = precio_container.select_one(".ui-search-price__part, .price-tag-amount")
                    
                    if moneda_elem:
                        prop.moneda = "USD" if "U$S" in extraer_texto(moneda_elem) or "USD" in extraer_texto(moneda_elem) else "ARS"
                    if monto_elem:
                        prop.precio = extraer_numero(extraer_texto(monto_elem))
                
                # Ubicación
                ubicacion = card.select_one(".ui-search-item__location, .ui-search-item__group--location")
                if ubicacion:
                    texto = extraer_texto(ubicacion)
                    partes = texto.split(",")
                    if partes:
                        prop.barrio = partes[0].strip()
                        prop.ciudad = partes[1].strip() if len(partes) > 1 else ""
                
                # Atributos
                attrs = card.select(".ui-search-card-attributes__attribute, .ui-search-item__group--attributes li")
                for attr in attrs:
                    texto = extraer_texto(attr).lower()
                    if "m²" in texto or "m2" in texto:
                        num = extraer_numero(texto)
                        if "total" in texto or not prop.superficie_total:
                            prop.superficie_total = num
                        else:
                            prop.superficie_cubierta = num
                    elif "amb" in texto:
                        prop.ambientes = extraer_entero(texto)
                    elif "dorm" in texto or "hab" in texto:
                        prop.dormitorios = extraer_entero(texto)
                    elif "baño" in texto:
                        prop.banos = extraer_entero(texto)
                
                # Fotos
                imgs = card.select("img[src], img[data-src]")
                for img in imgs:
                    src = img.get("data-src") or img.get("src", "")
                    if src and "logo" not in src.lower() and src.startswith("http"):
                        prop.fotos.append(src)
                
                if prop.url:
                    # Extraer ID de ML (MLA-XXXXXXX)
                    import re
                    match = re.search(r'MLA-?\d+', prop.url)
                    prop.id = f"ml_{match.group()}" if match else f"ml_{hash(prop.url) % 10**8}"
                
                if prop.titulo:
                    propiedades.append(prop)
            except Exception:
                continue
        
        return propiedades
    
    def buscar(self, filtros: FiltrosBusqueda) -> List[Propiedad]:
        url = self._construir_url(filtros)
        print(f"[MercadoLibre] Buscando: {url}")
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
        
        desc = soup.select_one(".ui-pdp-description__content, .item-description")
        prop.descripcion = extraer_texto(desc)
        
        # ML suele tener JSON-LD con datos estructurados
        for script in soup.select('script[type="application/ld+json"]'):
            try:
                data = json.loads(script.string)
                if isinstance(data, dict) and data.get("@type") == "Product":
                    offer = data.get("offers", {})
                    prop.precio = float(offer.get("price", 0))
                    prop.moneda = offer.get("priceCurrency", "ARS")
            except (json.JSONDecodeError, ValueError):
                continue
        
        return prop

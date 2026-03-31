"""
scraper/utilidades.py — Helpers para scraping: HTTP, parsing, rate-limiting.
"""

import time
import random
import threading
from typing import Optional, Dict

import requests
from bs4 import BeautifulSoup


# ================================================================
# User Agents
# ================================================================

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
]


def obtener_user_agent() -> str:
    """Retorna un User-Agent aleatorio."""
    return random.choice(USER_AGENTS)


# ================================================================
# Cliente HTTP con Rate Limiting
# ================================================================

class ClienteHTTP:
    """Cliente HTTP con rate limiting, reintentos y UA rotation."""
    
    def __init__(self, rate_limit_ms: int = 2000, max_reintentos: int = 3):
        self.rate_limit_s = rate_limit_ms / 1000
        self.max_reintentos = max_reintentos
        self._ultimo_request = 0.0
        self._lock = threading.Lock()
        self.session = requests.Session()
        self._proxy = None
    
    def configurar_proxy(self, proxy_url: str):
        """Configura un proxy para todas las requests."""
        if proxy_url:
            self._proxy = {"http": proxy_url, "https": proxy_url}
            self.session.proxies.update(self._proxy)
        else:
            self._proxy = None
            self.session.proxies.clear()
    
    def _esperar_rate_limit(self):
        """Espera el tiempo necesario entre requests."""
        with self._lock:
            ahora = time.time()
            espera = self.rate_limit_s - (ahora - self._ultimo_request)
            if espera > 0:
                time.sleep(espera)
            self._ultimo_request = time.time()
    
    def get(self, url: str, headers: Optional[Dict] = None, params: Optional[Dict] = None) -> Optional[requests.Response]:
        """GET con rate limiting, UA rotation y reintentos."""
        self._esperar_rate_limit()
        
        _headers = {
            "User-Agent": obtener_user_agent(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "es-AR,es;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }
        if headers:
            _headers.update(headers)
        
        for intento in range(self.max_reintentos):
            try:
                resp = self.session.get(url, headers=_headers, params=params, timeout=15)
                resp.raise_for_status()
                return resp
            except requests.exceptions.HTTPError as e:
                if resp.status_code == 429:
                    # Rate limited por el servidor — backoff exponencial
                    espera = (2 ** intento) + random.uniform(0.5, 2.0)
                    print(f"[HTTP] Rate limited, esperando {espera:.1f}s...")
                    time.sleep(espera)
                    continue
                elif resp.status_code >= 500:
                    time.sleep(1)
                    continue
                else:
                    print(f"[HTTP] Error {resp.status_code}: {url}")
                    return None
            except requests.exceptions.RequestException as e:
                print(f"[HTTP] Error de conexión (intento {intento+1}): {e}")
                time.sleep(1)
                continue
        
        print(f"[HTTP] Falló después de {self.max_reintentos} intentos: {url}")
        return None


# ================================================================
# Parser HTML
# ================================================================

def parsear_html(html: str, parser: str = "lxml") -> BeautifulSoup:
    """Parsea HTML con BeautifulSoup."""
    return BeautifulSoup(html, parser)


def extraer_texto(elemento, default: str = "") -> str:
    """Extrae texto limpio de un elemento BS4."""
    if elemento is None:
        return default
    return elemento.get_text(strip=True)


def extraer_numero(texto: str, default: float = 0.0) -> float:
    """Extrae un número de un texto (ignora puntos de miles, acepta comas decimales)."""
    if not texto:
        return default
    try:
        # Limpiar: quitar todo excepto dígitos, puntos y comas
        limpio = ""
        for c in texto:
            if c.isdigit() or c in ".,":
                limpio += c
        
        if not limpio:
            return default
        
        # Detectar formato: si hay coma seguida de 1-2 dígitos al final, es decimal
        if "," in limpio and limpio.index(",") > limpio.rfind("."):
            # Formato: 1.234.567,89 → 1234567.89
            limpio = limpio.replace(".", "").replace(",", ".")
        else:
            # Formato: 1,234,567.89 → 1234567.89
            limpio = limpio.replace(",", "")
        
        return float(limpio)
    except (ValueError, IndexError):
        return default


def extraer_entero(texto: str, default: int = 0) -> int:
    """Extrae un entero de un texto."""
    return int(extraer_numero(texto, float(default)))


# ================================================================
# Instancia Global del Cliente HTTP
# ================================================================

cliente = ClienteHTTP()

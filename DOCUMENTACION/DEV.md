# 🛠️ DEV — Guía de Desarrollo

Guía técnica completa para desarrolladores que trabajan en PropHunter.

---

## 📦 Instalación y Setup

### 1. Backend (Python)

```bash
# Crear entorno virtual
python -m venv venv

# Activar (Windows)
.\venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 2. Frontend (Next.js)

```bash
cd frontend
npm install
cd ..
```

### 3. Ejecución en Desarrollo

```bash
# Terminal 1: Frontend (dev server)
cd frontend
npm run dev
# → http://localhost:3000

# Terminal 2: Backend (modo debug)
set DEBUG=1
python app.py
```

En modo `DEBUG=1`, la ventana pywebview apunta a `localhost:3000` para hot-reload.

### 4. Build Production

```bash
# Compilar frontend estático
cd frontend && npm run build && cd ..

# Lanzar sin debug
python app.py
```

---

## 🏗 Arquitectura del Sistema

### Backend (Python)

```text
/backend
├── /nucleo                  # 🧩 Base del sistema
│   ├── base.py              # Rutas, datos, config JSON persistente
│   └── servicios.py         # Logger, métricas, servidor Bottle
│
├── /scraper                 # 🕷️ Motor de scraping
│   ├── motor.py             # Orquestador + auto-discovery de modelos
│   ├── base_model.py        # Clase abstracta ModeloPortal + Propiedad
│   └── utilidades.py        # HTTP client, parser HTML, rate limiting
│
└── /exportador              # 📤 Exportación
    └── exportar.py          # CSV, JSON, Excel con estilos
```

### Modelos (Plug-and-Play)

```text
/modelos
├── _template.py             # Template para nuevos modelos
├── zonaprop.py              # ZonaProp (Argentina)
├── argenprop.py             # ArgenProp (Argentina)
└── mercadolibre.py          # MercadoLibre Inmuebles (Argentina)
```

### Frontend (Next.js)

```text
/frontend
├── /app                     # App Router
│   ├── layout.tsx           # Layout base con metadata
│   ├── page.tsx             # Todas las vistas (Dashboard, Scraper, Results, Settings)
│   └── globals.css          # Design system completo
├── /hooks
│   └── usePywebview.ts      # Bridge hook con pywebview
└── /types
    └── property.ts          # TypeScript types
```

> **Filosofía**: `nucleo` es la base estable. `scraper` es el motor. `modelos` son los proveedores de datos. `exportador` genera los outputs. `app.py` une todo.

---

## 🔌 Cómo Crear un Nuevo Modelo de Portal

Es **extremadamente simple**. Seguí estos 4 pasos:

### 1. Copiar el template

```bash
cp modelos/_template.py modelos/mi_portal.py
```

### 2. Implementar la clase

```python
from backend.scraper.base_model import ModeloPortal, FiltrosBusqueda, Propiedad
from backend.scraper.utilidades import cliente, parsear_html, extraer_texto, extraer_numero

class ModeloMiPortal(ModeloPortal):
    
    @property
    def nombre(self) -> str:
        return "Mi Portal"
    
    @property
    def slug(self) -> str:
        return "mi_portal"
    
    @property
    def url_base(self) -> str:
        return "https://www.miportal.com"
    
    def buscar(self, filtros: FiltrosBusqueda) -> list[Propiedad]:
        url = f"{self.url_base}/buscar?q={filtros.ubicacion}"
        resp = cliente.get(url)
        if not resp:
            return []
        
        soup = parsear_html(resp.text)
        propiedades = []
        
        for card in soup.select(".property-card"):
            prop = Propiedad(
                portal=self.slug,
                titulo=extraer_texto(card.select_one("h2")),
                precio=extraer_numero(extraer_texto(card.select_one(".price"))),
                # ... más campos
            )
            propiedades.append(prop)
        
        return propiedades
    
    def detalle(self, url: str):
        # Implementar el parsing de la página de detalle
        return None
```

### 3. Reiniciar la app

El motor los descubre automáticamente de `/modelos/`. No hay que registrar nada manualmente.

### 4. Testear

```bash
python -c "
from modelos.mi_portal import ModeloMiPortal
m = ModeloMiPortal()
print(m.info())
"
```

---

## 📊 Dataclass Propiedad — Campos

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | str | ID único (portal_slug + id_externo) |
| `url` | str | URL original |
| `portal` | str | Slug del portal |
| `titulo` | str | Título de la publicación |
| `tipo` | str | departamento, casa, ph, local, terreno, oficina |
| `operacion` | str | venta, alquiler, temporal |
| `precio` | float | Precio numérico |
| `moneda` | str | USD, ARS |
| `precio_m2` | float | Precio por m² |
| `expensas` | float | Expensas mensuales |
| `direccion` | str | Dirección |
| `barrio` | str | Barrio |
| `ciudad` | str | Ciudad |
| `provincia` | str | Provincia |
| `latitud` / `longitud` | float | Coordenadas |
| `superficie_total` | float | m² totales |
| `superficie_cubierta` | float | m² cubiertos |
| `ambientes` | int | Cantidad de ambientes |
| `dormitorios` | int | Cantidad de dormitorios |
| `banos` | int | Cantidad de baños |
| `cochera` | bool | Tiene cochera |
| `pileta` | bool | Tiene pileta |
| `antiguedad` | int | Años (-1 = desconocido) |
| `fotos` | list[str] | URLs de fotos |
| `inmobiliaria` | str | Nombre de la inmobiliaria |

---

## 🔧 API Bridge (Python ↔ Frontend)

La clase `API` en `app.py` expone estos métodos al frontend:

| Método | Descripción |
|---|---|
| `get_initial_setup()` | Setup inicial (portales, config, version) |
| `get_portales()` | Lista portales disponibles |
| `buscar_propiedades(slug, filtros)` | Búsqueda sincrónica |
| `buscar_propiedades_async(slug, filtros)` | Búsqueda async |
| `buscar_multi(slugs, filtros)` | Búsqueda multi-portal |
| `get_estado_scraping()` | Estado del motor |
| `detalle_propiedad(slug, url)` | Detalle completo |
| `exportar_resultados(props, formato)` | Exportar a archivo |
| `save_config(clave, valor)` | Guardar config |
| `load_config(clave)` | Leer config |
| `get_system_metrics()` | CPU, RAM, disco |
| `get_recent_logs()` | Historial de logs |

---

## 📁 Almacenamiento

PropHunter guarda datos en:

```text
AppData/Roaming/PropHunterData/
├── config/
│   └── config.json         ← Configuración persistente
├── cache/                   ← Caché temporal
├── resultados/              ← Resultados guardados
├── exportados/              ← Archivos exportados (CSV, JSON, Excel)
└── registros/               ← Logs
```

---

## 🚀 Compilar a .exe

```bash
python build_release.py
```

El script:
1. Compila el frontend Next.js → `frontend/out/`
2. Incrementa el build number en el `.spec`
3. Ejecuta PyInstaller → `.exe` en `dist/`
4. Renombra al nombre público

---

© 2026 PropHunter. Desarrollado por [Ian Pontorno](https://ian-pontorno-portfolio.vercel.app/).

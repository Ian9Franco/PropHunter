# 📝 CHANGELOG — PropHunter

Todos los cambios notables del proyecto se documentan acá.

Formato basado en [Keep a Changelog](https://keepachangelog.com/es/1.0.0/).

---

## [1.0.0] — 2026-03-31

### 🚀 Añadido
- **Estructura modular completa**: backend Python + frontend Next.js + modelos separados + build system
- **Motor de scraping** con auto-discovery de modelos en `/modelos/`
- **3 modelos iniciales**: ZonaProp, ArgenProp, MercadoLibre Inmuebles
- **Dataclass `Propiedad`** normalizada con 30+ campos (precio, ubicación, features, media, metadata)
- **Sistema de filtros**: operación, tipo, ubicación, precio, ambientes, superficie
- **Exportación** a CSV, JSON y Excel con formato profesional
- **Frontend premium**: Dashboard, Panel de búsqueda, Vista Grid/Tabla, Preloader
- **Design system**: Dark mode glassmorphism con paleta indigo/violeta
- **pywebview** desktop app con ventana nativa
- **Build system** (`build_release.py`) para compilar a `.exe` distribuible
- **Rate limiting** con backoff exponencial y User-Agent rotation
- **Logging** con historial en memoria y push al frontend
- **Documentación**: README, ROADMAP, CHANGELOG, DEV

### 🏗️ Arquitectura
- `app.py` → Punto de entrada con clase API bridge
- `backend/nucleo/` → Gestión de rutas, config y servicios
- `backend/scraper/` → Motor central con auto-discovery
- `backend/exportador/` → Pipeline de exportación multi-formato
- `modelos/` → Scrapers plug-and-play por portal
- `frontend/` → Next.js con export estático para pywebview
- `DOCUMENTACION/` → Docs del producto

# 🏠 PropHunter

**Scraper inteligente de propiedades inmobiliarias.**

Buscá, compará y exportá propiedades de múltiples portales en una sola aplicación. Diseñado para inmobiliarias, inversores y compradores que necesitan datos centralizados.

---

## ✨ Features

- 🕷️ **Multi-Portal** — Scrapea ZonaProp, ArgenProp y MercadoLibre desde un solo panel
- 📊 **Dashboard** — Vista unificada con métricas y estado de portales
- 🔍 **Búsqueda Inteligente** — Filtros por operación, tipo, ubicación, precio y más
- 📤 **Exportación flexible** — CSV, JSON y Excel con formato profesional
- 🔌 **Modular** — Agregá nuevos portales en minutos copiando un template
- 🖥️ **Desktop App** — Aplicación nativa con ventana propia (pywebview)
- 📦 **Distribuible** — Compilable a `.exe` con un solo comando

---

## 🚀 Quick Start

### Requisitos
- Python 3.10+
- Node.js 18+

### Instalación

```bash
# 1. Clonar
git clone <repo-url>
cd SCRAPER

# 2. Backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# 3. Frontend
cd frontend
npm install
cd ..

# 4. Ejecutar
set DEBUG=1
python app.py
```

### Compilar a .exe

```bash
python build_release.py
```

El ejecutable se genera en `dist/PropHunter-v1.0.exe`.

---

## 📂 Estructura

```
SCRAPER/
├── app.py                  ← Punto de entrada
├── build_release.py        ← Compilador a .exe
├── backend/
│   ├── nucleo/             ← Base del sistema
│   ├── scraper/            ← Motor de scraping
│   └── exportador/         ← Exportación de datos
├── modelos/                ← Modelos de portales (plug-and-play)
├── frontend/               ← Next.js (React + TypeScript)
└── DOCUMENTACION/          ← Docs del proyecto
```

---

## 📚 Documentación

- [📋 Roadmap](DOCUMENTACION/ROADMAP.md)
- [📝 Changelog](DOCUMENTACION/CHANGELOG.md)
- [🛠️ Guía de Desarrollo](DOCUMENTACION/DEV.md)

---

© 2026 PropHunter. Built with 🧠 by Ian Pontorno.

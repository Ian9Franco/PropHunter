# 🗺️ ROADMAP — PropHunter

Evolución del producto orientada a valor comercial, escalabilidad y facilidad de uso.

---

## 🟢 v1.0 — Foundation (Current)

### Core
- [✅] Estructura modular (backend / frontend / modelos / build)
- [✅] Motor de scraping con auto-discovery de modelos
- [✅] Modelos: ZonaProp, ArgenProp, MercadoLibre
- [✅] Dataclass `Propiedad` normalizada (30+ campos)
- [✅] Exportación: CSV, JSON, Excel
- [✅] Build system → `.exe` distribuible

### Frontend
- [✅] Dashboard con resumen de portales y métricas
- [✅] Panel de búsqueda con filtros dinámicos
- [✅] Vista Grid + Tabla para resultados
- [✅] Preloader animado
- [✅] Dark mode glassmorphism premium

### Infraestructura
- [✅] pywebview desktop app
- [✅] Rate limiting con backoff exponencial
- [✅] User-Agent rotation
- [✅] Logging con historial en memoria

---

## 🟡 v1.5 — Data Intelligence (Q2 2026)

### Búsqueda
- [ ] Paginación automática (scraping multi-página)
- [ ] Búsqueda en múltiples portales simultánea con merge de resultados
- [ ] Deduplicación inteligente (propiedades publicadas en varios portales)

### Datos
- [ ] Historial de búsquedas persistente
- [ ] Favoritos / watchlist de propiedades
- [ ] Comparador lado a lado (hasta 4 propiedades)
- [ ] Descarga automática de fotos

### UI
- [ ] Filtros avanzados (cochera, pileta, antigüedad, pisos)
- [ ] Ordenamiento por múltiples criterios
- [ ] Mapa interactivo con pins por ubicación
- [ ] Detalle de propiedad en modal expandible

---

## 🟠 v2.0 — Alert System (Q3 2026)

### Alertas
- [ ] Sistema de alertas configurables por criterio
- [ ] Scraping programado (cada X horas)
- [ ] Notificaciones de nuevas propiedades que matchean
- [ ] Changelog de precios (tracking de cambios)

### Portales
- [ ] Properati (LATAM)
- [ ] Inmuebles24 (México)
- [ ] Idealista (España)
- [ ] Template wizard para crear modelos desde la UI

### Exportación Pro
- [ ] PDF con diseño profesional (reportes para clientes)
- [ ] Google Sheets sync automático
- [ ] Webhook / API para integración con CRM

---

## 🔴 v3.0 — AI Engine (Q4 2026)

### Inteligencia Artificial
- [ ] Análisis de valor: ¿está caro o barato respecto al mercado?
- [ ] Predicción de precio basada en zona + m² + antigüedad
- [ ] Detección de oportunidades (precio por debajo del mercado)
- [ ] NLP para búsqueda en lenguaje natural ("quiero un depto con balcón en palermo por menos de 150k")

### Datos Avanzados
- [ ] Heatmap de precios por zona
- [ ] Índice de precios histórico
- [ ] Análisis de tendencias del mercado

---

## 🟣 v4.0 — Platform (2027)

- [ ] Multi-usuario con cuentas
- [ ] SaaS web (además de desktop)
- [ ] API pública para integraciones
- [ ] Marketplace de modelos (la comunidad crea scrapers)
- [ ] App móvil companion

---

**Modular. Rápido. Inteligente. Vendible.** 🏠🔮

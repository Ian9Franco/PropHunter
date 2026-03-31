'use client'

import { useState, useEffect, createContext, useContext } from 'react'
import { usePywebview } from '@/hooks/usePywebview'
import type { Portal, Propiedad, FiltrosBusqueda } from '@/types/property'
import FilterSidebar from '@/components/dashboard/FilterSidebar'
import PropertiesGrid from '@/components/properties/PropertiesGrid'
import DashboardPanel from '@/components/dashboard/DashboardPanel'
import ConsolePanel from '@/components/dashboard/ConsolePanel'

// ── Context para compartir estado entre componentes ──────────────
export interface AppState {
  portales: Portal[]
  resultados: Propiedad[]
  isSearching: boolean
  totalPropiedades: number
  lastUpdate: string
  activeView: 'search' | 'dashboard'
  setActiveView: (v: 'search' | 'dashboard') => void
  search: (filtros: Partial<FiltrosBusqueda>, portalSlugs?: string[]) => Promise<void>
  exportar: (formato: string) => Promise<void>
}

const AppContext = createContext<AppState | null>(null)
export const useApp = () => useContext(AppContext)!

// ── Portales por defecto ─────────────────────────────────────────
const DEFAULT_PORTALES: Portal[] = [
  { nombre: 'ZonaProp', slug: 'zonaprop', url_base: 'https://www.zonaprop.com.ar', icono: '🟠', pais: 'Argentina', activo: true },
  { nombre: 'ArgenProp', slug: 'argenprop', url_base: 'https://www.argenprop.com', icono: '🔵', pais: 'Argentina', activo: true },
  { nombre: 'MercadoLibre', slug: 'mercadolibre', url_base: 'https://inmuebles.mercadolibre.com.ar', icono: '🟡', pais: 'Argentina', activo: true },
]

// ── Mock data para preview sin backend ───────────────────────────
const MOCK_RESULTADOS: Propiedad[] = [
  {
    id: 'demo_1', url: '#', portal: 'zonaprop', titulo: 'Departamento 3 ambientes con balcón terraza en Palermo',
    descripcion: '', tipo: 'departamento', operacion: 'venta', precio: 185000, moneda: 'USD', precio_m2: 2571,
    expensas: 45000, direccion: 'Thames 2100', barrio: 'Palermo', ciudad: 'Capital Federal', provincia: 'Buenos Aires',
    latitud: 0, longitud: 0, superficie_total: 72, superficie_cubierta: 65, ambientes: 3, dormitorios: 2,
    banos: 1, cochera: false, pileta: false, antiguedad: 15, pisos: 7, fotos: ['/images/prop-1.jpg'], video_url: '', tour_360_url: '',
    fecha_publicacion: '2026-03-28', fecha_scraping: '', inmobiliaria: 'RE/MAX Premium', contacto: '',
  },
  {
    id: 'demo_2', url: '#', portal: 'argenprop', titulo: 'Casa 4 ambientes con jardín y pileta en Olivos',
    descripcion: '', tipo: 'casa', operacion: 'venta', precio: 320000, moneda: 'USD', precio_m2: 1777,
    expensas: 0, direccion: 'Av. del Libertador 3200', barrio: 'Olivos', ciudad: 'Vicente López', provincia: 'Buenos Aires',
    latitud: 0, longitud: 0, superficie_total: 180, superficie_cubierta: 150, ambientes: 4, dormitorios: 3,
    banos: 2, cochera: true, pileta: true, antiguedad: 25, pisos: 2, fotos: ['/images/prop-2.jpg'], video_url: '', tour_360_url: '',
    fecha_publicacion: '2026-03-25', fecha_scraping: '', inmobiliaria: 'Tizado', contacto: '',
  },
  {
    id: 'demo_3', url: '#', portal: 'mercadolibre', titulo: 'Monoambiente luminoso a estrenar en Belgrano',
    descripcion: '', tipo: 'departamento', operacion: 'alquiler', precio: 450000, moneda: 'ARS', precio_m2: 0,
    expensas: 35000, direccion: 'Cabildo 2800', barrio: 'Belgrano', ciudad: 'Capital Federal', provincia: 'Buenos Aires',
    latitud: 0, longitud: 0, superficie_total: 35, superficie_cubierta: 35, ambientes: 1, dormitorios: 0,
    banos: 1, cochera: false, pileta: false, antiguedad: 0, pisos: 12, fotos: ['/images/prop-3.jpg'], video_url: '', tour_360_url: '',
    fecha_publicacion: '2026-03-30', fecha_scraping: '', inmobiliaria: 'Toribio Achaval', contacto: '',
  },
  {
    id: 'demo_4', url: '#', portal: 'zonaprop', titulo: 'PH reciclado 2 ambientes con patio en Villa Crespo',
    descripcion: '', tipo: 'ph', operacion: 'venta', precio: 125000, moneda: 'USD', precio_m2: 2500,
    expensas: 15000, direccion: 'Loyola 600', barrio: 'Villa Crespo', ciudad: 'Capital Federal', provincia: 'Buenos Aires',
    latitud: 0, longitud: 0, superficie_total: 50, superficie_cubierta: 42, ambientes: 2, dormitorios: 1,
    banos: 1, cochera: false, pileta: false, antiguedad: 60, pisos: 1, fotos: ['/images/prop-4.jpg'], video_url: '', tour_360_url: '',
    fecha_publicacion: '2026-03-27', fecha_scraping: '', inmobiliaria: 'ZonaProp', contacto: '',
  },
  {
    id: 'demo_5', url: '#', portal: 'argenprop', titulo: 'Oficina premium en microcentro con vista al obelisco',
    descripcion: '', tipo: 'oficina', operacion: 'alquiler', precio: 2800, moneda: 'USD', precio_m2: 28,
    expensas: 120000, direccion: 'Av. Corrientes 1100', barrio: 'Microcentro', ciudad: 'Capital Federal', provincia: 'Buenos Aires',
    latitud: 0, longitud: 0, superficie_total: 100, superficie_cubierta: 100, ambientes: 3, dormitorios: 0,
    banos: 2, cochera: true, pileta: false, antiguedad: 10, pisos: 15, fotos: ['/images/prop-5.jpg'], video_url: '', tour_360_url: '',
    fecha_publicacion: '2026-03-29', fecha_scraping: '', inmobiliaria: 'Cushman & Wakefield', contacto: '',
  },
  {
    id: 'demo_6', url: '#', portal: 'mercadolibre', titulo: 'Terreno 800m² en barrio cerrado Nordelta',
    descripcion: '', tipo: 'terreno', operacion: 'venta', precio: 210000, moneda: 'USD', precio_m2: 262,
    expensas: 85000, direccion: 'Nordelta', barrio: 'Nordelta', ciudad: 'Tigre', provincia: 'Buenos Aires',
    latitud: 0, longitud: 0, superficie_total: 800, superficie_cubierta: 0, ambientes: 0, dormitorios: 0,
    banos: 0, cochera: false, pileta: false, antiguedad: -1, pisos: 0, fotos: ['/images/prop-6.jpg'], video_url: '', tour_360_url: '',
    fecha_publicacion: '2026-03-26', fecha_scraping: '', inmobiliaria: 'Castex', contacto: '',
  },
]

export default function HomePage() {
  const { ready, call } = usePywebview()
  const [portales, setPortales] = useState<Portal[]>(DEFAULT_PORTALES)
  const [resultados, setResultados] = useState<Propiedad[]>(MOCK_RESULTADOS)
  const [isSearching, setIsSearching] = useState(false)
  const [lastUpdate, setLastUpdate] = useState('Ahora')
  const [activeView, setActiveView] = useState<'search' | 'dashboard'>('search')
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)

  // ── Init: cargar setup del backend ──────────────────────────
  useEffect(() => {
    async function init() {
      if (!ready) return
      const setup = await call<{
        portales: Portal[]
        config: Record<string, unknown>
        version: string
      }>('get_initial_setup')
      if (setup?.portales?.length) {
        setPortales(setup.portales)
      }
    }
    init()
  }, [ready, call])

  // ── Búsqueda conectada al motor de Python ───────────────────
  const search = async (filtros: Partial<FiltrosBusqueda>, portalSlugs?: string[]) => {
    setIsSearching(true)
    setActiveView('search')
    try {
      let results: Propiedad[] | null = null
      if (portalSlugs && portalSlugs.length > 1) {
        results = await call<Propiedad[]>('buscar_multi', portalSlugs, filtros)
      } else {
        const slug = portalSlugs?.[0] || portales.find(p => p.activo)?.slug || 'zonaprop'
        results = await call<Propiedad[]>('buscar_propiedades', slug, filtros)
      }
      if (results && results.length > 0) {
        setResultados(results)
        setLastUpdate('Hace un momento')
      }
    } catch (err) {
      console.error('Error en búsqueda:', err)
    } finally {
      setIsSearching(false)
    }
  }

  // ── Exportar resultados ─────────────────────────────────────
  const exportar = async (formato: string) => {
    const propsDicts = resultados.map(p => ({ ...p }))
    const result = await call<string>('exportar_resultados', propsDicts, formato)
    if (result) console.log('Exportado a:', result)
  }

  const appState: AppState = {
    portales, resultados, isSearching,
    totalPropiedades: resultados.length,
    lastUpdate, activeView, setActiveView,
    search, exportar,
  }

  const activePortales = portales.filter(p => p.activo)

  return (
    <AppContext.Provider value={appState}>
      <div className="h-screen flex flex-col overflow-hidden select-none">
        {/* ── App Header ─────────────────────────────────────── */}
        <header className="h-12 min-h-12 flex items-center justify-between px-4 glass-strong border-b border-[rgba(162,183,181,0.3)] z-50">
          <div className="flex items-center gap-3">
            {/* Sidebar toggle */}
            <button
              onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
              className="w-8 h-8 rounded-lg flex items-center justify-center hover:bg-[rgba(72,102,104,0.08)] transition-all duration-200"
              aria-label="Toggle sidebar"
            >
              <i className="fi fi-rr-menu-burger text-sm text-[#486668] leading-none" />
            </button>

            {/* Logo */}
            <div className="flex items-center gap-2">
              <div className="w-7 h-7 rounded-lg bg-[#486668] flex items-center justify-center shadow-sm">
                <i className="fi fi-br-home text-[#E2EDEB] text-xs leading-none" />
              </div>
              <span className="font-serif font-bold text-base text-[#486668] tracking-tight">
                Prop<span className="text-[#DD795C]">Hunter</span>
              </span>
            </div>

            {/* View tabs */}
            <div className="ml-6 flex items-center gap-1 bg-[rgba(162,183,181,0.15)] rounded-lg p-0.5">
              <button
                onClick={() => setActiveView('search')}
                className={`px-3 py-1.5 rounded-md text-xs font-semibold transition-all duration-200 ${
                  activeView === 'search'
                    ? 'bg-white text-[#486668] shadow-sm'
                    : 'text-[#A2B7B5] hover:text-[#486668]'
                }`}
              >
                <i className="fi fi-rr-search text-xs leading-none mr-1.5" />
                Búsqueda
              </button>
              <button
                onClick={() => setActiveView('dashboard')}
                className={`px-3 py-1.5 rounded-md text-xs font-semibold transition-all duration-200 ${
                  activeView === 'dashboard'
                    ? 'bg-white text-[#486668] shadow-sm'
                    : 'text-[#A2B7B5] hover:text-[#486668]'
                }`}
              >
                <i className="fi fi-rr-chart-pie text-xs leading-none mr-1.5" />
                Dashboard
              </button>
            </div>
          </div>

          {/* Right side */}
          <div className="flex items-center gap-3">
            {/* Status indicator */}
            <div className="flex items-center gap-2 text-xs text-[#A2B7B5]">
              <div className={`w-2 h-2 rounded-full ${isSearching ? 'bg-[#DD795C] animate-pulse' : 'bg-emerald-500'}`} />
              <span className="font-medium">
                {isSearching ? 'Scrapeando...' : `${resultados.length} propiedades`}
              </span>
            </div>

            {/* Portal pills */}
            <div className="hidden md:flex items-center gap-1">
              {activePortales.map(p => (
                <span key={p.slug} className="text-xs px-2 py-0.5 rounded-full bg-[rgba(72,102,104,0.06)] text-[#486668] font-medium">
                  {p.icono} {p.nombre}
                </span>
              ))}
            </div>

            {/* Quick actions */}
            <button
              onClick={() => exportar('csv')}
              className="w-8 h-8 rounded-lg flex items-center justify-center hover:bg-[rgba(72,102,104,0.08)] transition-all duration-200"
              title="Exportar CSV"
            >
              <i className="fi fi-rr-download text-sm text-[#486668] leading-none" />
            </button>

            <span className="text-[10px] font-mono text-[#A2B7B5]">v1.0</span>
          </div>
        </header>

        {/* ── Main Content ───────────────────────────────────── */}
        <div className="flex-1 flex overflow-hidden">

          {/* Sidebar — filters */}
          <aside
            className={`border-r border-[rgba(162,183,181,0.25)] overflow-y-auto transition-all duration-300 ease-out ${
              sidebarCollapsed ? 'w-0 min-w-0 opacity-0' : 'w-72 min-w-72 opacity-100'
            }`}
          >
            <div className="p-4">
              <FilterSidebar />
            </div>
          </aside>

          {/* Content area */}
          <main className="flex-1 overflow-y-auto">
            {activeView === 'search' && <PropertiesGrid />}
            {activeView === 'dashboard' && <DashboardPanel />}
          </main>
        </div>

        {/* ── Status Bar ─────────────────────────────────────── */}
        <footer className="h-7 min-h-7 flex items-center justify-between px-4 bg-[rgba(72,102,104,0.04)] border-t border-[rgba(162,183,181,0.2)] text-[10px] text-[#A2B7B5]">
          <div className="flex items-center gap-4">
            <span>Motor: <strong className="text-[#486668]">{isSearching ? 'Activo' : 'Listo'}</strong></span>
            <span>{activePortales.length} portales conectados</span>
            <span>Última: {lastUpdate}</span>
          </div>
          <div className="flex items-center gap-4">
            <span>{resultados.length} resultados</span>
            <span>PropHunter v1.0.0</span>
          </div>
        </footer>

        {/* ── Console overlay ────────────────────────────────── */}
        <ConsolePanel />
      </div>
    </AppContext.Provider>
  )
}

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

export default function HomePage() {
  const { ready, call } = usePywebview()
  const [portales, setPortales] = useState<Portal[]>(DEFAULT_PORTALES)
  const [resultados, setResultados] = useState<Propiedad[]>([])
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
        // Ya no es necesario limpiar los mocks porque arrancan vacíos.
        setLastUpdate('Esperando búsqueda')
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
      if (results) {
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

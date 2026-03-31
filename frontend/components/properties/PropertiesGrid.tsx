'use client'

import { useState } from 'react'
import { useApp } from '@/app/page'
import PropertyCard from './PropertyCard'

const SORT_OPTIONS = ['Más recientes', 'Precio: menor a mayor', 'Precio: mayor a menor', 'Mayor m²']

export default function PropertiesGrid() {
  const app = useApp()
  const [activeSort, setActiveSort] = useState('Más recientes')
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid')

  // Sort results
  const sortedResults = [...app.resultados].sort((a, b) => {
    switch (activeSort) {
      case 'Precio: menor a mayor':
        return a.precio - b.precio
      case 'Precio: mayor a menor':
        return b.precio - a.precio
      case 'Mayor m²':
        return b.superficie_total - a.superficie_total
      default:
        return new Date(b.fecha_publicacion || 0).getTime() - new Date(a.fecha_publicacion || 0).getTime()
    }
  })

  return (
    <div className="p-5 h-full">
      {/* Toolbar */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <h2 className="text-sm font-semibold text-[#486668]">
            Propiedades
          </h2>
          <span className="text-xs px-2 py-0.5 rounded-full bg-[rgba(221,121,92,0.1)] text-[#DD795C] font-semibold">
            {sortedResults.length}
          </span>
          {app.isSearching && (
            <div className="flex items-center gap-1.5 text-xs text-[#DD795C]">
              <div className="w-3 h-3 border-[1.5px] border-[#DD795C]/30 border-t-[#DD795C] rounded-full animate-spin" />
              Scrapeando...
            </div>
          )}
        </div>

        <div className="flex items-center gap-2">
          {/* Sort */}
          <div className="relative">
            <select
              value={activeSort}
              onChange={(e) => setActiveSort(e.target.value)}
              className="appearance-none bg-[rgba(162,183,181,0.12)] pl-3 pr-7 py-1.5 rounded-lg text-xs font-medium text-[#486668] focus:outline-none focus:ring-2 focus:ring-[#DD795C]/30 cursor-pointer border border-[rgba(162,183,181,0.25)]"
            >
              {SORT_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>{opt}</option>
              ))}
            </select>
            <i className="fi fi-rr-angle-small-down absolute right-2 top-1/2 -translate-y-1/2 text-[#A2B7B5] text-xs leading-none pointer-events-none" />
          </div>

          {/* Export */}
          <button
            onClick={() => app.exportar('csv')}
            className="px-3 py-1.5 rounded-lg text-xs font-medium text-[#486668] bg-[rgba(162,183,181,0.12)] border border-[rgba(162,183,181,0.25)] hover:bg-[rgba(72,102,104,0.08)] transition-all duration-200 flex items-center gap-1.5"
          >
            <i className="fi fi-rr-download text-xs leading-none" />
            Exportar
          </button>

          {/* View toggle */}
          <div className="flex rounded-lg overflow-hidden border border-[rgba(162,183,181,0.25)]">
            <button
              onClick={() => setViewMode('grid')}
              className={`px-2.5 py-1.5 transition-all duration-200 ${
                viewMode === 'grid' ? 'bg-[#486668] text-[#E2EDEB]' : 'bg-[rgba(162,183,181,0.12)] text-[#A2B7B5] hover:text-[#486668]'
              }`}
              aria-label="Vista cuadrícula"
            >
              <i className="fi fi-rr-apps text-xs leading-none" />
            </button>
            <button
              onClick={() => setViewMode('list')}
              className={`px-2.5 py-1.5 transition-all duration-200 ${
                viewMode === 'list' ? 'bg-[#486668] text-[#E2EDEB]' : 'bg-[rgba(162,183,181,0.12)] text-[#A2B7B5] hover:text-[#486668]'
              }`}
              aria-label="Vista lista"
            >
              <i className="fi fi-rr-list text-xs leading-none" />
            </button>
          </div>
        </div>
      </div>

      {/* Grid */}
      {sortedResults.length > 0 && (
        <div
          className={`grid gap-4 ${
            viewMode === 'grid'
              ? 'grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4'
              : 'grid-cols-1'
          }`}
        >
          {sortedResults.map((propiedad, i) => (
            <div
              key={propiedad.id}
              className="fade-up"
              style={{ animationDelay: `${Math.min(i * 0.04, 0.5)}s` }}
            >
              <PropertyCard propiedad={propiedad} />
            </div>
          ))}
        </div>
      )}

      {/* Empty state */}
      {sortedResults.length === 0 && !app.isSearching && (
        <div className="flex flex-col items-center justify-center py-24">
          <div className="w-16 h-16 rounded-2xl bg-[rgba(162,183,181,0.15)] flex items-center justify-center mb-4">
            <i className="fi fi-rr-search text-2xl text-[#A2B7B5] leading-none" />
          </div>
          <h3 className="font-semibold text-sm text-[#486668] mb-1">
            Sin resultados
          </h3>
          <p className="text-xs text-[#A2B7B5] text-center max-w-xs">
            Configurá los filtros en la barra lateral y hacé click en "Buscar" para encontrar propiedades.
          </p>
        </div>
      )}
    </div>
  )
}

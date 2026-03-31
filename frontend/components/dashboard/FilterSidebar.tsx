'use client'

import { useState } from 'react'
import { useApp } from '@/app/page'

const propertyTypes = ['Departamento', 'Casa', 'PH', 'Local', 'Terreno', 'Oficina', 'Cochera']
const bedOptions = ['—', '1+', '2+', '3+', '4+']

export default function FilterSidebar() {
  const app = useApp()

  const [operacion, setOperacion] = useState('venta')
  const [precioMin, setPrecioMin] = useState('')
  const [precioMax, setPrecioMax] = useState('')
  const [selectedTypes, setSelectedTypes] = useState<string[]>([])
  const [selectedPortals, setSelectedPortals] = useState<string[]>([])
  const [beds, setBeds] = useState('—')
  const [minArea, setMinArea] = useState('')
  const [ubicacion, setUbicacion] = useState('')

  const toggle = (arr: string[], val: string) =>
    arr.includes(val) ? arr.filter((x) => x !== val) : [...arr, val]

  const activeFiltersCount =
    selectedTypes.length + selectedPortals.length +
    (beds !== '—' ? 1 : 0) + (precioMin ? 1 : 0) +
    (precioMax ? 1 : 0) + (minArea ? 1 : 0) + (ubicacion ? 1 : 0)

  const clearAll = () => {
    setSelectedTypes([]); setSelectedPortals([]); setBeds('—')
    setPrecioMin(''); setPrecioMax(''); setMinArea(''); setUbicacion('')
  }

  const handleSearch = async () => {
    const slugs = selectedPortals.length > 0
      ? selectedPortals
      : app.portales.filter(p => p.activo).map(p => p.slug)
    const bedsMin = beds === '—' ? 0 : parseInt(beds)

    await app.search({
      operacion,
      tipo_propiedad: selectedTypes.length === 1 ? selectedTypes[0].toLowerCase() : '',
      ubicacion,
      precio_min: precioMin ? Number(precioMin) * 1000 : 0,
      precio_max: precioMax ? Number(precioMax) * 1000 : 0,
      superficie_min: minArea ? Number(minArea) : 0,
      ambientes_min: bedsMin,
    }, slugs)
  }

  return (
    <div className="flex flex-col gap-5">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h3 className="text-xs font-bold text-[#486668] uppercase tracking-widest">Filtros</h3>
        {activeFiltersCount > 0 && (
          <button onClick={clearAll} className="text-[10px] text-[#DD795C] hover:underline font-medium">
            Limpiar ({activeFiltersCount})
          </button>
        )}
      </div>

      {/* Operación */}
      <div>
        <Label>Operación</Label>
        <div className="flex gap-1 mt-1.5">
          {['venta', 'alquiler'].map(op => (
            <button
              key={op}
              onClick={() => setOperacion(op)}
              className={`flex-1 py-1.5 rounded-lg text-xs font-semibold transition-all duration-200 capitalize ${
                operacion === op
                  ? 'bg-[#486668] text-[#E2EDEB] shadow-sm'
                  : 'bg-[rgba(162,183,181,0.15)] text-[#486668] hover:bg-[rgba(162,183,181,0.3)]'
              }`}
            >
              {op}
            </button>
          ))}
        </div>
      </div>

      {/* Ubicación */}
      <div>
        <Label>Ubicación</Label>
        <div className="relative mt-1.5">
          <i className="fi fi-rr-marker absolute left-2.5 top-1/2 -translate-y-1/2 text-[10px] text-[#A2B7B5] leading-none" />
          <input
            type="text"
            placeholder="Barrio, ciudad..."
            value={ubicacion}
            onChange={(e) => setUbicacion(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSearch()}
            className="w-full pl-7 pr-3 py-2 rounded-lg bg-[rgba(226,237,235,0.5)] border border-[rgba(162,183,181,0.35)] text-xs text-[#486668] font-medium focus:outline-none focus:ring-2 focus:ring-[#DD795C]/30 placeholder-[#A2B7B5]"
          />
        </div>
      </div>

      {/* Precio */}
      <div>
        <Label>Precio (miles USD)</Label>
        <div className="flex items-center gap-2 mt-1.5">
          <input
            type="number"
            placeholder="Mín"
            value={precioMin}
            onChange={(e) => setPrecioMin(e.target.value)}
            className="flex-1 w-0 px-2.5 py-2 rounded-lg bg-[rgba(226,237,235,0.5)] border border-[rgba(162,183,181,0.35)] text-xs text-[#486668] font-medium focus:outline-none focus:ring-2 focus:ring-[#DD795C]/30 placeholder-[#A2B7B5]"
          />
          <span className="text-[#A2B7B5] text-xs">–</span>
          <input
            type="number"
            placeholder="Máx"
            value={precioMax}
            onChange={(e) => setPrecioMax(e.target.value)}
            className="flex-1 w-0 px-2.5 py-2 rounded-lg bg-[rgba(226,237,235,0.5)] border border-[rgba(162,183,181,0.35)] text-xs text-[#486668] font-medium focus:outline-none focus:ring-2 focus:ring-[#DD795C]/30 placeholder-[#A2B7B5]"
          />
        </div>
      </div>

      {/* Superficie */}
      <div>
        <Label>Superficie mín. (m²)</Label>
        <input
          type="number"
          placeholder="ej. 60"
          value={minArea}
          onChange={(e) => setMinArea(e.target.value)}
          className="w-full mt-1.5 px-2.5 py-2 rounded-lg bg-[rgba(226,237,235,0.5)] border border-[rgba(162,183,181,0.35)] text-xs text-[#486668] font-medium focus:outline-none focus:ring-2 focus:ring-[#DD795C]/30 placeholder-[#A2B7B5]"
        />
      </div>

      {/* Ambientes */}
      <div>
        <Label>Ambientes</Label>
        <div className="flex gap-1 mt-1.5">
          {bedOptions.map(opt => (
            <button
              key={opt}
              onClick={() => setBeds(opt)}
              className={`flex-1 py-1.5 rounded-md text-xs font-medium transition-all duration-200 ${
                beds === opt
                  ? 'bg-[#486668] text-[#E2EDEB]'
                  : 'bg-[rgba(162,183,181,0.15)] text-[#486668] hover:bg-[rgba(162,183,181,0.3)]'
              }`}
            >
              {opt}
            </button>
          ))}
        </div>
      </div>

      {/* Tipo */}
      <div>
        <Label>Tipo</Label>
        <div className="flex flex-wrap gap-1 mt-1.5">
          {propertyTypes.map(type => (
            <button
              key={type}
              onClick={() => setSelectedTypes(toggle(selectedTypes, type))}
              className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition-all duration-200 ${
                selectedTypes.includes(type)
                  ? 'bg-[#DD795C] text-white'
                  : 'bg-[rgba(162,183,181,0.15)] text-[#486668] hover:bg-[rgba(162,183,181,0.3)]'
              }`}
            >
              {type}
            </button>
          ))}
        </div>
      </div>

      {/* Portales */}
      <div>
        <Label>Portales</Label>
        <div className="flex flex-wrap gap-1 mt-1.5">
          {app.portales.filter(p => p.activo).map(portal => (
            <button
              key={portal.slug}
              onClick={() => setSelectedPortals(toggle(selectedPortals, portal.slug))}
              className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition-all duration-200 flex items-center gap-1 ${
                selectedPortals.includes(portal.slug)
                  ? 'bg-[#DD795C] text-white'
                  : 'bg-[rgba(162,183,181,0.15)] text-[#486668] hover:bg-[rgba(162,183,181,0.3)]'
              }`}
            >
              {portal.icono} {portal.nombre}
            </button>
          ))}
        </div>
      </div>

      {/* Search button */}
      <button
        onClick={handleSearch}
        disabled={app.isSearching}
        className="w-full py-2.5 rounded-xl bg-[#DD795C] text-white text-xs font-semibold shadow-md hover:bg-[#c96a4d] hover:shadow-lg transition-all duration-300 flex items-center justify-center gap-2 disabled:opacity-60 disabled:cursor-not-allowed"
      >
        {app.isSearching ? (
          <>
            <div className="w-3.5 h-3.5 border-[1.5px] border-white/30 border-t-white rounded-full animate-spin" />
            Buscando…
          </>
        ) : (
          <>
            <i className="fi fi-br-search text-xs leading-none" />
            Buscar propiedades
          </>
        )}
      </button>
    </div>
  )
}

function Label({ children }: { children: React.ReactNode }) {
  return (
    <label className="block text-[10px] font-bold text-[#A2B7B5] uppercase tracking-widest">
      {children}
    </label>
  )
}

'use client'

import { useApp } from '@/app/page'

export default function DashboardPanel() {
  const app = useApp()

  const activePortales = app.portales.filter(p => p.activo)
  const totalResults = app.resultados.length

  // Portal breakdown
  const portalCounts = app.portales.map(portal => {
    const count = app.resultados.filter(r => r.portal === portal.slug).length
    return { ...portal, count }
  }).sort((a, b) => b.count - a.count)

  const portalColors: Record<string, string> = {
    zonaprop: 'bg-[#DD795C]',
    argenprop: 'bg-[#486668]',
    mercadolibre: 'bg-[#A2B7B5]',
  }

  // Stats
  const ventaCount = app.resultados.filter(r => r.operacion === 'venta').length
  const alquilerCount = app.resultados.filter(r => r.operacion === 'alquiler').length
  const avgPrecioUSD = app.resultados.filter(r => r.moneda === 'USD' && r.precio > 0)
  const avgPrice = avgPrecioUSD.length > 0
    ? Math.round(avgPrecioUSD.reduce((s, r) => s + r.precio, 0) / avgPrecioUSD.length)
    : 0
  const barrios = new Set(app.resultados.map(r => r.barrio).filter(Boolean)).size
  const tipos = new Set(app.resultados.map(r => r.tipo).filter(Boolean))

  return (
    <div className="p-5 h-full">
      {/* Title */}
      <div className="flex items-center justify-between mb-5">
        <h2 className="text-sm font-semibold text-[#486668]">Dashboard</h2>
        <span className="text-xs text-[#A2B7B5]">Última actualización: {app.lastUpdate}</span>
      </div>

      {/* Stats cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-6">
        {[
          { label: 'Propiedades', value: totalResults, icon: 'fi-rr-home', color: 'text-[#DD795C]' },
          { label: 'En venta', value: ventaCount, icon: 'fi-rr-badge-dollar', color: 'text-[#486668]' },
          { label: 'En alquiler', value: alquilerCount, icon: 'fi-rr-key', color: 'text-[#A2B7B5]' },
          { label: 'Precio prom. USD', value: avgPrice > 0 ? `$${avgPrice.toLocaleString()}` : '—', icon: 'fi-rr-chart-line-up', color: 'text-[#DD795C]' },
        ].map(stat => (
          <div key={stat.label} className="rounded-xl border border-[rgba(162,183,181,0.3)] bg-[rgba(226,237,235,0.3)] p-4">
            <div className="flex items-center gap-2 mb-2">
              <i className={`fi ${stat.icon} text-sm leading-none ${stat.color}`} />
              <span className="text-[10px] font-bold text-[#A2B7B5] uppercase tracking-widest">{stat.label}</span>
            </div>
            <p className="font-serif font-bold text-2xl text-[#486668]">
              {typeof stat.value === 'number' ? stat.value.toLocaleString() : stat.value}
            </p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Portal breakdown */}
        <div className="rounded-xl border border-[rgba(162,183,181,0.3)] bg-[rgba(226,237,235,0.3)] p-5">
          <div className="flex items-center gap-2 mb-4">
            <i className="fi fi-rr-browser text-sm text-[#DD795C] leading-none" />
            <h3 className="text-xs font-bold text-[#486668] uppercase tracking-widest">Por portal</h3>
          </div>
          <div className="flex flex-col gap-3">
            {portalCounts.map(portal => {
              const pct = totalResults > 0 ? Math.round((portal.count / totalResults) * 100) : 0
              return (
                <div key={portal.slug}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs font-medium text-[#486668] flex items-center gap-1.5">
                      {portal.icono} {portal.nombre}
                    </span>
                    <span className="text-[10px] text-[#A2B7B5] font-medium">
                      {portal.count} <span className="text-[#486668]/40">({pct}%)</span>
                    </span>
                  </div>
                  <div className="h-1.5 rounded-full bg-[rgba(162,183,181,0.2)] overflow-hidden">
                    <div
                      className={`h-full rounded-full ${portalColors[portal.slug] || 'bg-[#C0D1D2]'} transition-all duration-700`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              )
            })}
          </div>
          {totalResults === 0 && (
            <p className="text-xs text-[#A2B7B5] text-center mt-4">Realizá una búsqueda primero.</p>
          )}
        </div>

        {/* Summary + Export */}
        <div className="rounded-xl border border-[rgba(162,183,181,0.3)] bg-[rgba(226,237,235,0.3)] p-5">
          <div className="flex items-center gap-2 mb-4">
            <i className="fi fi-rr-chart-pie text-sm text-[#DD795C] leading-none" />
            <h3 className="text-xs font-bold text-[#486668] uppercase tracking-widest">Resumen</h3>
          </div>
          <div className="flex flex-col gap-2.5">
            {[
              { label: 'Barrios/zonas', value: barrios },
              { label: 'Tipos de inmueble', value: tipos.size },
              { label: 'Portales activos', value: activePortales.length },
              { label: 'Con cochera', value: app.resultados.filter(r => r.cochera).length },
              { label: 'Con pileta', value: app.resultados.filter(r => r.pileta).length },
            ].map(item => (
              <div key={item.label} className="flex items-center justify-between py-1 border-b border-[rgba(162,183,181,0.15)] last:border-0">
                <span className="text-xs text-[#A2B7B5]">{item.label}</span>
                <span className="text-xs font-semibold text-[#486668]">{item.value}</span>
              </div>
            ))}
          </div>

          <div className="flex gap-2 mt-5">
            <button
              onClick={() => app.exportar('csv')}
              className="flex-1 py-2 rounded-lg text-xs font-medium text-[#486668] border border-[rgba(162,183,181,0.35)] hover:bg-[rgba(72,102,104,0.05)] transition-all duration-200 flex items-center justify-center gap-1.5"
            >
              <i className="fi fi-rr-document text-xs leading-none" /> CSV
            </button>
            <button
              onClick={() => app.exportar('json')}
              className="flex-1 py-2 rounded-lg text-xs font-medium text-[#486668] border border-[rgba(162,183,181,0.35)] hover:bg-[rgba(72,102,104,0.05)] transition-all duration-200 flex items-center justify-center gap-1.5"
            >
              <i className="fi fi-rr-code-simple text-xs leading-none" /> JSON
            </button>
            <button
              onClick={() => app.exportar('excel')}
              className="flex-1 py-2 rounded-lg text-xs font-medium text-[#486668] border border-[rgba(162,183,181,0.35)] hover:bg-[rgba(72,102,104,0.05)] transition-all duration-200 flex items-center justify-center gap-1.5"
            >
              <i className="fi fi-rr-table text-xs leading-none" /> Excel
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

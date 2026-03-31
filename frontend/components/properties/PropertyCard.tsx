'use client'

import { useState } from 'react'
import Image from 'next/image'
import type { Propiedad } from '@/types/property'

interface PropertyCardProps {
  propiedad: Propiedad
}

// Portal icons mapping
const PORTAL_ICONS: Record<string, string> = {
  zonaprop: '🟠',
  argenprop: '🔵',
  mercadolibre: '🟡',
}

function formatPrecio(precio: number, moneda: string): string {
  if (moneda === 'USD') {
    return `USD ${precio.toLocaleString('en-US')}`
  }
  return `$ ${precio.toLocaleString('es-AR')}`
}

function getDaysAgo(fecha: string): string {
  if (!fecha) return ''
  const d = new Date(fecha)
  const now = new Date()
  const days = Math.floor((now.getTime() - d.getTime()) / 86400000)
  if (days === 0) return 'Hoy'
  if (days === 1) return 'Ayer'
  return `Hace ${days}d`
}

export default function PropertyCard({ propiedad }: PropertyCardProps) {
  const [liked, setLiked] = useState(false)
  const [imgError, setImgError] = useState(false)

  const hasImage = propiedad.fotos && propiedad.fotos.length > 0 && !imgError
  const daysAgo = getDaysAgo(propiedad.fecha_publicacion)
  const isNew = daysAgo === 'Hoy' || daysAgo === 'Ayer'

  return (
    <article className="glass rounded-3xl overflow-hidden hover-lift group cursor-pointer">
      {/* Image wrapper */}
      <div className="relative h-52 overflow-hidden bg-[rgba(162,183,181,0.15)] flex items-center justify-center">
        {hasImage ? (
          <Image
            src={propiedad.fotos[0]}
            alt={propiedad.titulo || 'Propiedad'}
            fill
            className="object-cover transition-transform duration-700 group-hover:scale-105"
            onError={() => setImgError(true)}
            sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
          />
        ) : (
          <div className="text-center opacity-40">
            <span className="text-4xl block mb-2">{PORTAL_ICONS[propiedad.portal] || '🏠'}</span>
            <span className="text-xs font-semibold uppercase tracking-widest text-[#486668]">Sin Foto</span>
          </div>
        )}

        {/* Top badges */}
        <div className="absolute top-3 left-3 flex gap-2">
          <span
            className={`px-2.5 py-1 rounded-lg text-xs font-bold tracking-wide ${
              propiedad.operacion === 'venta'
                ? 'bg-[#486668] text-[#E2EDEB]'
                : 'bg-[#DD795C] text-white'
            }`}
          >
            {propiedad.operacion === 'venta' ? 'Venta' : 'Alquiler'}
          </span>
          {isNew && (
            <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-[#E2EDEB] text-[#DD795C]">
              Nuevo
            </span>
          )}
        </div>

        {/* Favorite button */}
        <button
          onClick={(e) => { e.stopPropagation(); setLiked(!liked) }}
          aria-label="Guardar en favoritos"
          className="absolute top-3 right-3 w-9 h-9 rounded-xl glass flex items-center justify-center transition-all duration-200 hover:scale-110"
        >
          <i
            className={`fi ${liked ? 'fi-br-heart' : 'fi-rr-heart'} text-base leading-none transition-colors duration-200 ${
              liked ? 'text-[#DD795C]' : 'text-[#486668]'
            }`}
          />
        </button>

        {/* Source badge */}
        <div className="absolute bottom-3 right-3">
          <span className="glass px-2.5 py-1 rounded-lg text-xs font-medium text-[#486668] flex items-center gap-1">
            <span>{PORTAL_ICONS[propiedad.portal] || '🏠'}</span>
            {propiedad.portal}
          </span>
        </div>
      </div>

      {/* Card body */}
      <div className="p-5">
        {/* Price */}
        <div className="flex items-baseline justify-between mb-2">
          <p className="font-serif font-bold text-2xl text-[#486668]">
            {formatPrecio(propiedad.precio, propiedad.moneda)}
          </p>
          {propiedad.precio_m2 > 0 && (
            <span className="text-xs text-[#A2B7B5] font-medium">
              {propiedad.moneda === 'USD' ? 'USD' : '$'} {propiedad.precio_m2.toLocaleString()}/m²
            </span>
          )}
        </div>

        {/* Expensas */}
        {propiedad.expensas > 0 && (
          <p className="text-xs text-[#A2B7B5] mb-1">
            + ${propiedad.expensas.toLocaleString()} expensas
          </p>
        )}

        {/* Title */}
        <h3 className="font-semibold text-[#486668] text-sm leading-snug mb-1 line-clamp-2">
          {propiedad.titulo}
        </h3>

        {/* Location */}
        <p className="flex items-center gap-1.5 text-xs text-[#A2B7B5] mb-4">
          <i className="fi fi-rr-marker text-sm leading-none" />
          {propiedad.barrio}{propiedad.ciudad ? `, ${propiedad.ciudad}` : ''}
        </p>

        {/* Specs row */}
        <div className="flex items-center gap-4 pt-3 border-t border-[rgba(162,183,181,0.3)]">
          {propiedad.superficie_total > 0 && (
            <span className="flex items-center gap-1.5 text-xs font-medium text-[#486668]">
              <i className="fi fi-rr-expand text-sm leading-none text-[#A2B7B5]" />
              {propiedad.superficie_total} m²
            </span>
          )}
          {propiedad.ambientes > 0 && (
            <span className="flex items-center gap-1.5 text-xs font-medium text-[#486668]">
              <i className="fi fi-rr-home text-sm leading-none text-[#A2B7B5]" />
              {propiedad.ambientes} amb.
            </span>
          )}
          {propiedad.dormitorios > 0 && (
            <span className="flex items-center gap-1.5 text-xs font-medium text-[#486668]">
              <i className="fi fi-rr-bed text-sm leading-none text-[#A2B7B5]" />
              {propiedad.dormitorios} dorm.
            </span>
          )}
          {propiedad.banos > 0 && (
            <span className="flex items-center gap-1.5 text-xs font-medium text-[#486668]">
              <i className="fi fi-rr-bath text-sm leading-none text-[#A2B7B5]" />
              {propiedad.banos} baños
            </span>
          )}
          {daysAgo && (
            <span className="ml-auto text-xs text-[#A2B7B5]">
              {daysAgo}
            </span>
          )}
        </div>

        {/* Inmobiliaria */}
        {propiedad.inmobiliaria && (
          <p className="text-xs text-[#A2B7B5]/70 mt-2 truncate">
            {propiedad.inmobiliaria}
          </p>
        )}
      </div>
    </article>
  )
}

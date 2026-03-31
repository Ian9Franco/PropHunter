// types/property.ts — Tipos compartidos que mapean a los dataclasses de Python

export interface Portal {
  nombre: string
  slug: string
  url_base: string
  icono: string
  pais: string
  activo: boolean
}

export interface Propiedad {
  id: string
  url: string
  portal: string
  titulo: string
  descripcion: string
  tipo: string
  operacion: string
  precio: number
  moneda: string
  precio_m2: number
  expensas: number
  direccion: string
  barrio: string
  ciudad: string
  provincia: string
  latitud: number
  longitud: number
  superficie_total: number
  superficie_cubierta: number
  ambientes: number
  dormitorios: number
  banos: number
  cochera: boolean
  pileta: boolean
  antiguedad: number
  pisos: number
  fotos: string[]
  video_url: string
  tour_360_url: string
  fecha_publicacion: string
  fecha_scraping: string
  inmobiliaria: string
  contacto: string
}

export interface FiltrosBusqueda {
  operacion: string
  tipo_propiedad: string
  ubicacion: string
  precio_min: number
  precio_max: number
  moneda: string
  superficie_min: number
  superficie_max: number
  ambientes_min: number
  ambientes_max: number
  dormitorios_min: number
  cochera: boolean | null
  pileta: boolean | null
  pagina: number
  resultados_por_pagina: number
  orden: string
}

export interface EstadoScraping {
  activo: boolean
  portal: string
  progreso: number
  total: number
  mensaje: string
  resultados_parciales: Propiedad[]
}

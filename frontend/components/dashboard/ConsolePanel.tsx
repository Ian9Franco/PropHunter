'use client'

import { useState, useEffect, useRef } from 'react'
import { usePywebview } from '@/hooks/usePywebview'

interface LogEntry {
  ts: string
  nivel: string
  mensaje: string
}

const NIVEL_COLORS: Record<string, string> = {
  info: 'text-[#A2B7B5]',
  warn: 'text-amber-500',
  error: 'text-red-400',
  ok: 'text-emerald-500',
}

const NIVEL_ICONS: Record<string, string> = {
  info: 'ℹ️',
  warn: '⚠️',
  error: '❌',
  ok: '✅',
}

export default function ConsolePanel() {
  const { ready, call } = usePywebview()
  const [logs, setLogs] = useState<LogEntry[]>([])
  const [isOpen, setIsOpen] = useState(false)
  const [height, setHeight] = useState(240)
  const scrollRef = useRef<HTMLDivElement>(null)
  const isDragging = useRef(false)

  // Load existing logs from backend on init
  useEffect(() => {
    async function loadLogs() {
      if (!ready) return
      const existing = await call<LogEntry[]>('get_recent_logs')
      if (existing && existing.length > 0) {
        setLogs(existing)
      }
    }
    loadLogs()
  }, [ready, call])

  // Listen for real-time log events from pywebview
  useEffect(() => {
    const handler = (e: CustomEvent<LogEntry>) => {
      setLogs(prev => [...prev.slice(-199), e.detail])
    }
    window.addEventListener('log', handler as EventListener)
    return () => window.removeEventListener('log', handler as EventListener)
  }, [])

  // Demo logs when no backend connected
  useEffect(() => {
    if (ready) return // Backend connected, don't show demo
    
    const demoLogs: LogEntry[] = [
      { ts: new Date().toISOString(), nivel: 'info', mensaje: 'PropHunter inicializando...' },
      { ts: new Date().toISOString(), nivel: 'ok', mensaje: 'Motor de scraping listo' },
      { ts: new Date().toISOString(), nivel: 'info', mensaje: 'Portales cargados: zonaprop, argenprop, mercadolibre' },
      { ts: new Date().toISOString(), nivel: 'info', mensaje: 'Servidor de assets en http://127.0.0.1:8770' },
      { ts: new Date().toISOString(), nivel: 'warn', mensaje: 'Modo standalone — sin conexión a pywebview. Los datos mostrados son de preview.' },
      { ts: new Date().toISOString(), nivel: 'info', mensaje: 'Para scraping real, ejecutar: python app.py' },
    ]
    setLogs(demoLogs)
  }, [ready])

  // Auto-scroll
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [logs])

  // Resize handling
  const handleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault()
    isDragging.current = true
    const startY = e.clientY
    const startHeight = height

    const handleMouseMove = (e: MouseEvent) => {
      if (!isDragging.current) return
      const diff = startY - e.clientY
      setHeight(Math.max(120, Math.min(500, startHeight + diff)))
    }

    const handleMouseUp = () => {
      isDragging.current = false
      document.removeEventListener('mousemove', handleMouseMove)
      document.removeEventListener('mouseup', handleMouseUp)
    }

    document.addEventListener('mousemove', handleMouseMove)
    document.addEventListener('mouseup', handleMouseUp)
  }

  const formatTime = (ts: string) => {
    try {
      const d = new Date(ts)
      return d.toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
    } catch {
      return ''
    }
  }

  const clearLogs = () => setLogs([])

  return (
    <>
      {/* Console toggle button — always visible in bottom-right */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={`fixed bottom-8 right-4 z-50 w-9 h-9 rounded-xl flex items-center justify-center shadow-lg transition-all duration-300 ${
          isOpen
            ? 'bg-[#486668] text-[#E2EDEB]'
            : 'bg-[rgba(72,102,104,0.9)] text-[#E2EDEB] hover:bg-[#486668]'
        }`}
        title="Consola de scraping"
      >
        <i className="fi fi-rr-terminal text-sm leading-none" />
        {logs.filter(l => l.nivel === 'error').length > 0 && (
          <span className="absolute -top-1 -right-1 w-3.5 h-3.5 rounded-full bg-red-500 text-[8px] font-bold text-white flex items-center justify-center">
            {logs.filter(l => l.nivel === 'error').length}
          </span>
        )}
      </button>

      {/* Console panel */}
      {isOpen && (
        <div
          className="fixed bottom-7 left-0 right-0 z-40 flex flex-col"
          style={{ height: `${height}px` }}
        >
          {/* Resize handle */}
          <div
            onMouseDown={handleMouseDown}
            className="h-1.5 bg-[rgba(72,102,104,0.15)] hover:bg-[#DD795C]/50 cursor-ns-resize transition-colors duration-200 flex-shrink-0"
          />

          {/* Header */}
          <div className="h-8 min-h-8 flex items-center justify-between px-3 bg-[#3a5456] border-b border-[rgba(255,255,255,0.08)]">
            <div className="flex items-center gap-2">
              <i className="fi fi-rr-terminal text-[10px] text-[#A2B7B5] leading-none" />
              <span className="text-[10px] font-bold text-[#A2B7B5] uppercase tracking-widest">Consola</span>
              <span className="text-[9px] text-[#A2B7B5]/50 font-mono">{logs.length} entradas</span>
            </div>
            <div className="flex items-center gap-1">
              <button
                onClick={clearLogs}
                className="px-2 py-0.5 rounded text-[9px] font-medium text-[#A2B7B5] hover:text-white hover:bg-[rgba(255,255,255,0.08)] transition-all duration-150"
                title="Limpiar"
              >
                <i className="fi fi-rr-trash text-[9px] leading-none" />
              </button>
              <button
                onClick={() => setIsOpen(false)}
                className="px-2 py-0.5 rounded text-[9px] font-medium text-[#A2B7B5] hover:text-white hover:bg-[rgba(255,255,255,0.08)] transition-all duration-150"
              >
                <i className="fi fi-rr-cross-small text-xs leading-none" />
              </button>
            </div>
          </div>

          {/* Log content */}
          <div
            ref={scrollRef}
            className="flex-1 overflow-y-auto bg-[#2d4446] font-mono text-[11px] leading-relaxed"
          >
            {logs.length === 0 && (
              <div className="flex items-center justify-center h-full text-[#A2B7B5]/40 text-xs">
                Esperando actividad del motor...
              </div>
            )}
            {logs.map((log, i) => (
              <div
                key={i}
                className="flex items-start gap-2 px-3 py-0.5 hover:bg-[rgba(255,255,255,0.03)] border-b border-[rgba(255,255,255,0.03)]"
              >
                <span className="text-[9px] text-[#A2B7B5]/40 font-mono flex-shrink-0 pt-px w-14">
                  {formatTime(log.ts)}
                </span>
                <span className="flex-shrink-0 w-4 text-center">
                  {NIVEL_ICONS[log.nivel] || '📋'}
                </span>
                <span className={`${NIVEL_COLORS[log.nivel] || 'text-[#A2B7B5]'} break-all`}>
                  {log.mensaje}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </>
  )
}

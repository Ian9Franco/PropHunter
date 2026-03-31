// hooks/usePywebview.ts — Bridge hook con pywebview js_api

import { useState, useEffect, useCallback } from 'react'

// Tipo global de pywebview
declare global {
  interface Window {
    pywebview?: {
      api: Record<string, (...args: unknown[]) => Promise<unknown>>
    }
  }
}

/**
 * Hook que espera a que pywebview esté disponible y expone la API.
 * En dev sin pywebview, retorna métodos mock.
 */
export function usePywebview() {
  const [ready, setReady] = useState(false)
  const [api, setApi] = useState<Record<string, (...args: unknown[]) => Promise<unknown>> | null>(null)

  useEffect(() => {
    const check = () => {
      if (window.pywebview?.api) {
        setApi(window.pywebview.api)
        setReady(true)
        return true
      }
      return false
    }

    if (check()) return

    const handler = () => check()
    window.addEventListener('pywebviewready', handler)

    const interval = setInterval(() => {
      if (check()) clearInterval(interval)
    }, 200)

    const timeout = setTimeout(() => {
      clearInterval(interval)
      if (!window.pywebview?.api) {
        console.warn('[PropHunter] pywebview no disponible — modo standalone')
        setReady(true)
      }
    }, 5000)

    return () => {
      window.removeEventListener('pywebviewready', handler)
      clearInterval(interval)
      clearTimeout(timeout)
    }
  }, [])

  const call = useCallback(async <T = unknown>(method: string, ...args: unknown[]): Promise<T | null> => {
    if (!api || !api[method]) {
      console.warn(`[API] Método no disponible: ${method}`)
      return null
    }
    try {
      const result = await api[method](...args)
      return result as T
    } catch (err) {
      console.error(`[API] Error en ${method}:`, err)
      return null
    }
  }, [api])

  return { ready, api, call }
}

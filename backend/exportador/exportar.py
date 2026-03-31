"""
exportador/exportar.py — Exporta resultados a CSV, JSON y Excel.
"""

import csv
import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

from backend.nucleo.base import datos
from backend.nucleo.servicios import salida_log


# ================================================================
# Columnas disponibles
# ================================================================

COLUMNAS_DEFAULT = [
    "titulo", "operacion", "tipo", "precio", "moneda", "precio_m2",
    "expensas", "direccion", "barrio", "ciudad", "provincia",
    "superficie_total", "superficie_cubierta", "ambientes", "dormitorios",
    "banos", "cochera", "pileta", "antiguedad", "inmobiliaria",
    "url", "portal", "fecha_publicacion",
]

COLUMNAS_COMPLETAS = COLUMNAS_DEFAULT + [
    "descripcion", "latitud", "longitud", "pisos",
    "fotos", "video_url", "tour_360_url", "contacto",
    "fecha_scraping", "id",
]


# ================================================================
# Exportadores
# ================================================================

def exportar_csv(propiedades: List[Dict], nombre: str = None, 
                 columnas: List[str] = None, ruta_destino: str = None) -> str:
    """Exporta propiedades a CSV.
    
    Returns:
        Ruta del archivo generado.
    """
    columnas = columnas or COLUMNAS_DEFAULT
    nombre = nombre or f"propiedades_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    destino = Path(ruta_destino) if ruta_destino else datos.dir_exportados
    destino.mkdir(parents=True, exist_ok=True)
    
    archivo = destino / f"{nombre}.csv"
    
    with open(archivo, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=columnas, extrasaction='ignore')
        writer.writeheader()
        
        for prop in propiedades:
            # Convertir listas a string
            fila = {}
            for col in columnas:
                valor = prop.get(col, "")
                if isinstance(valor, list):
                    valor = " | ".join(str(v) for v in valor)
                elif isinstance(valor, bool):
                    valor = "Sí" if valor else "No"
                fila[col] = valor
            writer.writerow(fila)
    
    salida_log.ok(f"CSV exportado: {archivo.name} ({len(propiedades)} propiedades)")
    return str(archivo)


def exportar_json(propiedades: List[Dict], nombre: str = None,
                  ruta_destino: str = None) -> str:
    """Exporta propiedades a JSON."""
    nombre = nombre or f"propiedades_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    destino = Path(ruta_destino) if ruta_destino else datos.dir_exportados
    destino.mkdir(parents=True, exist_ok=True)
    
    archivo = destino / f"{nombre}.json"
    
    with open(archivo, 'w', encoding='utf-8') as f:
        json.dump({
            "meta": {
                "exportado": datetime.now().isoformat(),
                "total": len(propiedades),
                "app": "PropHunter",
            },
            "propiedades": propiedades,
        }, f, indent=2, ensure_ascii=False)
    
    salida_log.ok(f"JSON exportado: {archivo.name} ({len(propiedades)} propiedades)")
    return str(archivo)


def exportar_excel(propiedades: List[Dict], nombre: str = None,
                   columnas: List[str] = None, ruta_destino: str = None) -> str:
    """Exporta propiedades a Excel (.xlsx)."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    except ImportError:
        salida_log.error("openpyxl no instalado. Instalá con: pip install openpyxl")
        return ""
    
    columnas = columnas or COLUMNAS_DEFAULT
    nombre = nombre or f"propiedades_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    destino = Path(ruta_destino) if ruta_destino else datos.dir_exportados
    destino.mkdir(parents=True, exist_ok=True)
    
    archivo = destino / f"{nombre}.xlsx"
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Propiedades"
    
    # Estilos
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="6366F1", end_color="6366F1", fill_type="solid")
    header_align = Alignment(horizontal="center", vertical="center")
    border = Border(
        left=Side(style="thin", color="DDDDDD"),
        right=Side(style="thin", color="DDDDDD"),
        top=Side(style="thin", color="DDDDDD"),
        bottom=Side(style="thin", color="DDDDDD"),
    )
    
    # Headers
    for col_idx, col_name in enumerate(columnas, 1):
        cell = ws.cell(row=1, column=col_idx, value=col_name.replace("_", " ").title())
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = border
    
    # Datos
    for row_idx, prop in enumerate(propiedades, 2):
        for col_idx, col_name in enumerate(columnas, 1):
            valor = prop.get(col_name, "")
            if isinstance(valor, list):
                valor = " | ".join(str(v) for v in valor)
            elif isinstance(valor, bool):
                valor = "Sí" if valor else "No"
            
            cell = ws.cell(row=row_idx, column=col_idx, value=valor)
            cell.border = border
    
    # Auto-ancho de columnas
    for col_idx, col_name in enumerate(columnas, 1):
        max_len = len(col_name)
        for row in ws.iter_rows(min_row=2, min_col=col_idx, max_col=col_idx):
            for cell in row:
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[ws.cell(row=1, column=col_idx).column_letter].width = min(max_len + 2, 50)
    
    # Filtros
    ws.auto_filter.ref = ws.dimensions
    
    wb.save(archivo)
    salida_log.ok(f"Excel exportado: {archivo.name} ({len(propiedades)} propiedades)")
    return str(archivo)


def exportar(propiedades: List[Dict], formato: str = "csv", **kwargs) -> str:
    """Wrapper principal. Formato: 'csv', 'json', 'excel'."""
    exportadores = {
        "csv": exportar_csv,
        "json": exportar_json,
        "excel": exportar_excel,
        "xlsx": exportar_excel,
    }
    
    fn = exportadores.get(formato.lower())
    if not fn:
        salida_log.error(f"Formato no soportado: {formato}")
        return ""
    
    return fn(propiedades, **kwargs)

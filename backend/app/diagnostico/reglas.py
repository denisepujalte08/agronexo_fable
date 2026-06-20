"""Motor de reglas agronómicas (RFDR-01).

Cruza: índice + clase de severidad + cultivo + estadio fenológico
y devuelve un diagnóstico estructurado con acción recomendada.

Los umbrales y textos son iniciales y deben validarse con criterio
agronómico profesional antes del uso productivo.
"""

REGLAS = {
    ("ndvi", "critico"): {
        "soja": {
            "diagnostico": "Zona con vigor vegetativo críticamente bajo. Posibles causas: estrés hídrico severo, daño por plaga o falla de implantación.",
            "accion": "Inspección a campo prioritaria. Si se confirma plaga, aplicación dirigida con dosis plena en zona delimitada.",
            "dosis_relativa": 1.0,
        },
        "default": {
            "diagnostico": "Zona con vigor críticamente bajo respecto del lote.",
            "accion": "Verificación a campo antes de cualquier aplicación.",
            "dosis_relativa": 1.0,
        },
    },
    ("ndvi", "bajo"): {
        "soja": {
            "diagnostico": "Vigor por debajo del promedio del lote. Compatible con enmalezamiento incipiente o deficiencia nutricional localizada.",
            "accion": "Aplicación con dosis reducida en zona delimitada. Monitoreo en próximo vuelo.",
            "dosis_relativa": 0.7,
        },
        "default": {
            "diagnostico": "Vigor por debajo del promedio del lote.",
            "accion": "Aplicación con dosis reducida. Monitorear evolución.",
            "dosis_relativa": 0.7,
        },
    },
    ("ndvi", "normal"): {
        "default": {
            "diagnostico": "Desarrollo dentro de parámetros normales.",
            "accion": "Sin intervención necesaria.",
            "dosis_relativa": 0.0,
        },
    },
    ("ndvi", "alto"): {
        "default": {
            "diagnostico": "Vigor superior al promedio. En contexto de barbecho puede indicar malezas activas.",
            "accion": "Verificar según etapa del cultivo: en barbecho considerar aplicación; en cultivo activo, sin acción.",
            "dosis_relativa": 0.5,
        },
    },
}


def diagnosticar(indice: str, clase: str, cultivo: str | None, estadio: str | None) -> dict:
    regla_clase = REGLAS.get((indice, clase))
    if regla_clase is None:
        return {
            "diagnostico": f"Zona clasificada como '{clase}' según {indice.upper()}.",
            "accion": "Sin regla definida para esta combinación. Requiere criterio profesional.",
            "dosis_relativa": 0.0,
        }
    regla = regla_clase.get(cultivo or "default", regla_clase["default"])
    resultado = dict(regla)
    resultado["contexto"] = {
        "indice": indice,
        "clase": clase,
        "cultivo": cultivo,
        "estadio_fenologico": estadio,
    }
    return resultado

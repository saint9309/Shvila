# Taxonomía mínima (v0.1)

Solo cuatro dimensiones estables para evitar hiperorganización:

| Propiedad | Valores esperados | Regla |
|---|---|---|
| `tipo` | `idea`, `reflexion`, `recurso`, `tarea_potencial`, `captura` | Una categoría principal |
| `area` | `creatividad`, `negocios`, `carrera`, `aprendizaje`, `relaciones`, `bienestar`, `finanzas`, `hogar`, `personal`, `sin_clasificar` | Elegir una principal |
| `estado` | `sin_procesar`, `para_revisar`, `procesado`, `activo`, `archivado` | Separar conocimiento de ejecución |
| `proyecto` | Nombre de proyecto existente o vacío | No inventar proyectos |

Otros campos: `id`, `capturado_en`, `fuente`, `texto_original`, `resumen`, `etiquetas`, `confianza`, `requiere_revision`, `proximo_paso_sugerido`.

**Principios:**
- Una nota = una referencia canónica. Sin duplicados por área.
- Carpetas simples; enlaces y propiedades hacen la navegación.
- No asignar prioridad o fechas si no fueron expresadas.
- Si falta confianza, quedarse en Entrada.
- `texto_original` no se edita ni se descarta en enriquecimientos automáticos.

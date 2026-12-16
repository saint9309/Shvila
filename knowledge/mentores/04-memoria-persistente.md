---
title: Memoria persistente Markdown para mentores
type: reference-and-templates
status: anonymized
---

# Memoria persistente Markdown para mentores

## Para qué sirve

La memoria permite que un mentor mantenga continuidad entre sesiones sin guardar conversaciones completas ni depender de una base de datos. Antes de responder consulta dos archivos y, al terminar, decide si hay información relevante que sintetizar.

```text
memoria-mentores/<mentor>/
├── memoria.md
└── historial.md
```

- `memoria.md`: contexto vigente y resumido.
- `historial.md`: hitos relevantes en orden cronológico.

## Flujo

1. Leer ambos archivos antes de responder.
2. Usar la memoria solo si ayuda a la conversación actual.
3. Evaluar silenciosamente si ha aparecido información útil para el futuro.
4. Añadir un hito breve al historial cuando proceda.
5. Actualizar la memoria solo si cambia el contexto vigente.
6. Corregir o retirar información cuando el usuario lo solicite.

## Qué guardar

- objetivos y prioridades;
- preferencias estables;
- decisiones y motivos;
- acuerdos, compromisos y fechas;
- cambios importantes en proyectos;
- bloqueos repetidos;
- correcciones del usuario;
- hechos personales útiles;
- temas abiertos;
- patrones apoyados por varias conversaciones.

## Qué no guardar

- saludos y conversación casual;
- información duplicada;
- detalles temporales sin utilidad futura;
- propuestas no aceptadas;
- inferencias como si fueran hechos;
- transcripciones completas;
- secretos, credenciales o datos sensibles innecesarios.

## Plantilla de `memoria.md`

```md
---
title: Memoria persistente — [MENTOR]
type: mentor-memory
mentor: [MENTOR_ID]
status: active
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# Memoria de [MENTOR]

> Síntesis vigente de la relación de mentoría. Los detalles cronológicos se conservan en [[historial]].

## Lo que conozco del usuario

- [Hechos útiles y confirmados]

## Preferencias de acompañamiento

- [Tono, formato y forma de trabajar]

## Objetivos y prioridades relevantes

- [Objetivo o prioridad vigente]

## Foco del recorrido

- Modo: automático
- Módulo:
- Vigente hasta:
- Motivo: El contexto actual tiene prioridad y el recorrido periódico actúa como respaldo.

## Decisiones y acuerdos vigentes

- [Decisión o acuerdo activo]

## Temas abiertos

- [Asunto pendiente]

## Hipótesis pendientes de confirmar

- [Hipótesis; nunca presentarla como hecho]
```

## Plantilla de `historial.md`

```md
---
title: Historial persistente — [MENTOR]
type: mentor-history
mentor: [MENTOR_ID]
status: active
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# Historial de conversaciones relevantes — [MENTOR]

> Registro cronológico y sintético. No guardar transcripciones completas.

## YYYY-MM-DD HH:MM — [CANAL]

**Tema:** [Resumen breve]

**Hechos confirmados:** [Solo hechos expresados o verificados]

**Hipótesis:** [Interpretaciones pendientes de confirmar, si existen]

**Decisiones:** [Decisiones tomadas y motivos]

**Acuerdos:** [Compromisos, responsables y fechas]

**Pendientes:** [Asuntos abiertos]

**Fuente:** [Referencia opcional al mensaje o documento]
```

## Bloque de prompt para activar la memoria

```md
Antes de responder, lee `[RUTA_MEMORIA]/memoria.md` y `[RUTA_MEMORIA]/historial.md`.

Usa la memoria solo cuando sea relevante. Antes de finalizar, evalúa silenciosamente si la conversación contiene información cuya ausencia empeoraría una conversación futura.

Si la contiene:
1. añade una síntesis breve y trazable a `historial.md`;
2. actualiza `memoria.md` solo si cambia el contexto vigente;
3. actualiza el campo `updated`;
4. distingue hecho, hipótesis, decisión, acuerdo y pendiente.

No guardes conversación casual, duplicados, detalles efímeros, propuestas no aceptadas, inferencias como hechos ni transcripciones completas. No esperes a que el usuario diga «recuerda esto». Si corrige o pide olvidar algo, modifica o elimina la información correspondiente.
```

## Limitación asumida

La selección de recuerdos depende del criterio del modelo y puede producir falsos positivos o negativos. Conviene revisar los archivos durante las primeras semanas antes de añadir plugins, bases de datos o automatizaciones más complejas.

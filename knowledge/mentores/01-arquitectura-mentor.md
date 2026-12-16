---
title: Arquitectura de un mentor personal con IA
type: reference
status: example
---

# Arquitectura de un mentor personal con IA

## Idea principal

Este sistema no intenta crear un personaje que imite a un autor. Construye un mentor con seis piezas independientes: instrucciones, conocimiento, contexto actual, recorrido temático, memoria y automatización.

## Las seis capas

El mentor vive en un canal temático de Discord, Telegram o cualquier otra interfaz de chat. Separarlo del asistente general reduce el ruido y permite mantener una identidad clara.

### 1. Instrucciones conversacionales

Un prompt específico define:

- área de especialidad;
- tono y límites;
- estructura recomendada de las respuestas;
- criterio de honestidad;
- fuentes que debe priorizar;
- forma de consultar y actualizar la memoria.

Este prompt se aplica cuando el usuario conversa directamente con el mentor.

### 2. Corpus curado

El mentor no depende únicamente del conocimiento general del modelo. Usa una fuente seleccionada, por ejemplo:

- un notebook de NotebookLM;
- documentos o transcripciones en Markdown;
- libros o PDF;
- una base RAG;
- una wiki privada.

En el ejemplo de Tracy, el corpus procede de una selección de vídeos oficiales, organizada por temas. El mentor extrae una enseñanza respaldada por esas fuentes y evita inventar citas.

### 3. Contexto vivo del usuario

Antes de generar un mensaje automático se incorporan señales recientes, como:

- notas del diario;
- tareas y proyectos;
- capturas rápidas;
- compromisos abiertos;
- actividad o métricas relevantes.

El objetivo es conectar la enseñanza con la situación real del usuario, no ofrecer consejos genéricos. La ausencia de datos no debe interpretarse como inacción.

### 4. Recorrido temático adaptativo

Para evitar mensajes aleatorios se puede definir un recorrido de módulos. La selección del tema sigue esta prioridad:

1. foco manual vigente elegido por el usuario;
2. acuerdos, compromisos, objetivos o temas abiertos;
3. señales recientes claras;
4. módulo periódico de respaldo.

El calendario aporta continuidad, pero no debe imponerse sobre una necesidad actual mejor fundamentada.

### 5. Memoria persistente

Cada mentor mantiene dos archivos Markdown:

```text
memoria-mentores/<mentor>/
├── memoria.md
└── historial.md
```

- `memoria.md` contiene el contexto vigente y resumido.
- `historial.md` conserva hitos relevantes con fecha.

El mentor los consulta antes de responder y los actualiza automáticamente cuando una conversación aporta información útil para el futuro.

### 6. Automatización programada

Un cron genera un mensaje periódico con su propio prompt. Es una capa distinta de la conversación normal:

- **Conversación:** respuesta natural cuando escribe el usuario.
- **Cron:** mensaje estructurado y proactivo en un horario determinado.

El cron puede recibir un contexto preparado previamente y consultar el corpus antes de redactar.

## Flujo completo

```text
Usuario conversa ──> prompt del canal ──> corpus + memoria ──> respuesta

Cron programado ──> contexto reciente ──> selección del foco
                 ──> consulta al corpus ──> mensaje estructurado
                 ──> entrega en el canal
```

## Principios de diseño

- Empezar por una versión sencilla y observable.
- Mantener prompts, memoria y documentación en formatos editables.
- Separar conversación y automatización.
- No guardar conversaciones completas si basta con una síntesis.
- Distinguir hechos, hipótesis, decisiones, acuerdos y pendientes.
- No inventar citas ni presentar inferencias como hechos.
- Evitar depender de un modelo o proveedor concreto.

## Piezas que hay que adaptar

Estas son **todas** las variables del sistema. Aparecen con el mismo nombre en los
cuatro documentos, así que un buscar-y-reemplazar por cada una deja el conjunto listo.

| Variable | Qué es | Ejemplo |
|---|---|---|
| `[MENTOR]` | Nombre visible del mentor | Tracy |
| `[MENTOR_ID]` | Identificador para carpetas y frontmatter | `tracy` |
| `[USUARIO]` | Persona que lo utiliza | Alberto |
| `[CORPUS]` | Fuente primaria de conocimiento | notebook de NotebookLM, base RAG, carpeta Markdown |
| `[RUTA_MEMORIA]` | Carpeta con `memoria.md` e `historial.md` | `memoria-mentores/tracy` |
| `[FUENTES_CONTEXTO]` | Dónde vive tu actividad reciente | diario, capturas, tareas, proyectos |
| `[CANAL]` | Dónde conversa y recibe los mensajes | un canal de Discord o Telegram |
| `[HORARIO]` | Frecuencia del mensaje programado | cada día a las 8:00 |

### Cómo distinguirlas del resto de corchetes

- Un corchete **en mayúsculas** es configuración: se sustituye una vez y vale para
  todo el sistema. Son las ocho de la tabla y ninguna más.
- Un corchete **en minúsculas**, como `[una idea respaldada por la fuente]`, es
  contenido: lo rellena el modelo o tú al escribir, y cambia en cada uso.

Si al terminar queda algún corchete en mayúsculas sin sustituir, falta configurar algo.

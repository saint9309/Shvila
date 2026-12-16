# Arquitectura de automatización

## Dos despliegues alternativos (elegir **uno** para sincronización)

### Opción A — GitHub privado (MVP económico)
Telegram -> n8n -> GitHub node (crear Markdown en repositorio privado) -> Obsidian Windows/Android con **un** plugin de Git Sync compatible.

- Ventajas: PC puede estar apagada; Markdown versionado; sin servidor local encendido.
- Limitaciones: la sincronización móvil depende de plugins, que pueden fallar o tener conflictos; GitHub privado no es cifrado de extremo a extremo.
- No mezclar simultáneamente métodos de sincronización sobre la misma bóveda.

### Opción B — Obsidian Sync + Headless (más robusta, de pago)
Telegram -> n8n self-hosted -> vault Markdown montada como volumen -> cliente Obsidian Headless Sync en el servidor -> Obsidian Sync a Windows/Android.

- Requiere suscripción activa de Obsidian Sync y un servicio encendido 24/7.
- `ob sync --continuous` escucha cambios en el servidor.
- No usar la app de escritorio con Sync y Headless Sync sobre el mismo directorio en el mismo dispositivo.
- Hacer backups fuera del flujo de sincronización.

## Flujo MVP incluido
`Telegram Trigger` → `Normalizar captura` (filtra usuario, solo texto, metadatos y Markdown) → `GitHub: crear nota` → `Telegram: confirmar guardado`.

Este flujo **no transcribe audio ni clasifica con IA**. Es la primera capa segura y observable.

## Fase 2 — voz e IA (diseño)
1. Router de tipo de mensaje: texto / audio / enlace / documento.
2. Para audio: Telegram Get File con descarga, transcribir, almacenar texto original y enlace al adjunto; verificar tamaño y formato.
3. Guardar un registro crudo durable antes del procesamiento.
4. Clasificador con JSON validado y confianza; enriquecer YAML en nota sin sobrescribir contenido original.
5. Conectar notas a proyectos existentes usando nombres/catálogos explícitos; no crear proyectos desde inferencias.
6. Enviar confirmación con título, categoría propuesta y botón para revisar si la clasificación es incierta.
7. Ruta de error con reintento, alerta y deduplicación por `chat_id:message_id`.
8. Resumen semanal de capturas y proyectos, con aprobación humana para acciones externas.

## Fase 3 — agentes
Leer búsqueda de archivos Markdown, FTS y luego, cuando haya volumen suficiente, índice semántico/RAG reconstruible. Hermes guarda convenciones en su memoria breve; **la bóveda es conocimiento duradero, no memoria de prompt**. Acciones sobre archivos o terceros requieren permisos delimitados y aprobaciones.

## Seguridad
- Restringir Telegram Trigger a tu `user_id` y chats permitidos. El Code node también valida.
- Token de GitHub fine-grained, solo repo privado; no publicar token en notas ni commits.
- Excluir `.obsidian/`, credenciales y archivos privados del repositorio cuando corresponda.
- Telegram bots y GitHub privado no dan cifrado extremo a extremo de las notas.
- Mantener ideas confidenciales fuera de proveedores externos hasta definir la política de privacidad.
- No guardar secretos de empresa/cliente en un sistema personal.

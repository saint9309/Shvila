# Mission Control · contrato funcional y técnico
Versión documental 1.0 propuesta · 29/10/2026
Destinatario: gestor de agentes Hermes y equipo implementador.
## 0. Estado y lectura
Este archivo consolida el proyecto operativo. Es una especificación para implementación; no acredita despliegue, pruebas ni acceso al repositorio.
El estado histórico del worker, servidor y pruebas aportado en los documentos originales no se considera verificado actualmente. Las rutas, stack, esquema, versiones y comandos reales deben identificarse antes de modificar código. No se autoriza exposición pública ni acceso a datos corporativos.
## 1. Propósito
Ver qué trabajo existe, qué puede avanzar, qué falta y qué está bloqueado. Mantener registro propio y trazabilidad futura del trabajo de Hermes.
Dos usos de Hermes son distintos: puede implementar este proyecto mediante un encargo externo; el tablero no puede despachar Hermes hasta verificar su integración.
## 2. Entregas y frontera
M1: registro manual persistente, Kanban/lista, historial, migración y recuperación probada.
M1R: acceso privado PC/Android, independiente de integración del worker.
M2 opcional: importación Notion tras exportación real y mapeo aprobado.
M3: planes y despacho de agentes, después de verificar contrato instalado y recuperación.
Objetivo de publicación: entrega privada lo antes posible, con meta original de hoy; no garantía de plazo ni autorización para omitir pruebas.
Fuera de M1: planificación de vida, agenda, IA asesora, recomendaciones personales, sincronización Notion, nuevo ejecutor, cloud nuevo, cambio de stack, multiusuario, aplicación móvil nativa y edición offline.
## 3. Reglas funcionales M1
F01 Capturar tarea con título obligatorio; descripción y proyecto opcionales. Predeterminados: Pendiente, Media, Santi.
F02 Proyecto: nombre obligatorio, descripción opcional, Activo/Archivado. Archivar no borra tareas; permitir desarchivar. Sin borrado físico inicial.
F03 Tarea: editar, completar y reabrir. Hecha registra fecha de finalización; reabrir la limpia. Bloqueada permite motivo opcional.
F04 Asignar Hermes es informativo. Completar manualmente cualquier tarea no crea una ejecución ni certifica resultado de agente.
F05 Kanban y lista usan mismo conjunto y filtros: proyecto, estado, prioridad, responsable. Cambio de vista conserva filtros.
F06 Cuatro columnas de estado; selector/botones suficientes. Drag-and-drop sólo si ya existe y no amplía el alcance.
F07 Orden inicial por actualización descendente, desempate por ID. Títulos duplicados permitidos.
F08 Error de guardado conserva entrada y muestra fallo; no simula éxito. Conflicto de revisión rechaza sobrescritura silenciosa.
F09 Backend desconectado muestra desconexión; no promete sincronización offline. Worker/Notion desconectados no bloquean operaciones manuales.
F10 Acción Ejecutar ausente o deshabilitada en M1. Arranque del backend no relanza trabajos previos.
## 4. Modelo técnico propuesto
Proyecto: id, name, description, status, created_at, updated_at, revision.
Tarea: id, project_id nullable, title, description, status, priority, assignee, blocked_reason nullable, completed_at nullable, created_at, updated_at, revision.
Evento de historial: id, entity_type, entity_id, action, actor, timestamp, changed_fields. Cambio y evento en una transacción.
Migración: version, applied_at, resultado registrado sin secretos.
SQLite es fuente principal local. Elegir tablas compatibles o base de dominio separada tras inspección; conservar journal histórico. No duplicar fuente editable.
Validación de enum, campos obligatorios, referencias y revisión en backend; no confiar sólo en frontend. Fechas con zona/UTC normalizado y visualización local; evitar fechas sin zona para eventos técnicos.
No fijar framework ni nombres de endpoints sin conocer implementación. Reutilizar convenciones y dependencias existentes. Los adaptadores son contratos de diseño, no capacidades instaladas.
## 5. Persistencia, backup y rollback
Snapshot consistente mediante mecanismo SQLite validado; copia previa a migración y prueba sobre instancia aislada.
Política propuesta: copia diaria cuando servicio disponible, siete copias diarias exitosas y snapshot previo a migración actual. Destino externo pendiente de elección del propietario; no fingir protección frente a pérdida del equipo con backup sólo local.
Manifiesto identifica esquema, bases necesarias y versión de aplicación sin secretos. No sincronizar archivo activo.
Restaurar en instancia aislada; verificar integridad, IDs, relaciones, valores, historial y escritura. Fallo de migración impide modo escritura y no crea base vacía silenciosa.
Rollback usa snapshot y versión compatible; no ejecutar rollback destructivo sin preservar estado posterior y autorización. Restauración no inicia agentes.
## 6. Seguridad y operación privada
Candidato: infraestructura Tailscale existente, sólo tras verificar instalación, identidad y permisos. Backend en loopback, HTTPS por canal privado, sin puerto público ni Funnel.
Autorizar propietario, rechazar ajenos y acceso sin canal; probar revocación. No confiar en cabeceras de identidad falsificables ni habilitar CORS indiscriminado. Proteger escrituras frente a origen no autorizado.
No exponer SQLite, snapshots, configuración ni secretos. Servicio debe recuperar operación tras reinicio sin worker; documentar arranque/parada reales.
Online privado no significa 24/7: depende de PC encendida, red y backend. Ensayo Android fuera de Wi-Fi requiere intervención del propietario.
## 7. Integración futura de ejecución M3
Plan: Borrador, Pendiente de aprobación, Aprobado, Rechazado, Reemplazado. Aprobación de versión inmutable; cambio material genera nueva versión.
Ejecución: Solicitada, Aceptada/En cola, En ejecución, Éxito, Fallo, Cancelada, Desconocida/Pendiente de conciliación.
Ejecutar referencia versión aprobada y crea solicitud durable idempotente. Doble clic/refresco/repetición reutilizan solicitud. No prometer exactly-once externo sin soporte probado.
Aceptación no es arranque; heartbeat ausente no demuestra fallo/éxito. Respuesta perdida exige conciliación, no reenvío automático.
Reintento explícito tras fallo crea nueva ejecución vinculada. Cancelación sólo confirmada por ejecutor. Éxito exige evidencia acordada y verificación registrada.
Evento terminal duplicado no crea segundo resultado; contradicción tardía queda como anomalía. Restaurar snapshot exige conciliación externa antes de rehabilitar despacho.
No escribir base interna de Hermes; usar interfaz soportada de versión instalada. Si no existe mecanismo confiable, mantener integración bloqueada.
## 8. Importación futura M2
Inspeccionar exportación real; previsualizar campos, conteos, omitidos, errores, relaciones y adjuntos disponibles. Conservar original y huella.
Mismo lote no duplica; IDs externos son referencias; no unir por título. Exportación distinta con registros locales editados produce conflictos, no sobrescritura silenciosa.
Sin ID estable, omitir candidatos ambiguos y reportar. Importación no aprueba ni ejecuta agentes ni acredita historia.
## Contrato compartido de integración · versión 1
Estado: diseño propuesto, no API existente. Las rutas reales se resuelven al inspeccionar el repositorio.
- Mission Control es dueño de proyectos operativos, tareas y ejecuciones. El dashboard no mantiene otra copia editable de esas tareas.
- El dashboard es dueño de objetivos personales, motivos, propuestas de planificación y feedback.
- Obsidian conserva las notas originales. El calendario conserva los eventos confirmados.
- Cada entidad tiene ID estable propio; títulos y rutas de notas no sustituyen IDs de tarea.
- Una asociación personal referencia task_id y goal_id; no modifica la tarea. Si una tarea desaparece o no puede consultarse, conservar la referencia y mostrarla no disponible.
- Contrato inicial de lectura de tareas: id, project_id opcional, title, status, priority, assignee, updated_at y revision. Sin secretos, logs ni prompts del ejecutor.
- Valores de tarea: Pendiente, En curso, Hecha, Bloqueada. Prioridad: Baja, Media, Alta. Responsable: Santi, Hermes.
- Operaciones conceptuales: listar tareas con filtros/paginación; consultar tarea por ID; consultar proyectos. Se implementan mediante adaptador al backend real, no leyendo SQLite desde el navegador.
- Respuesta de integración distingue disponible, desconectado y error. Datos cacheados muestran fecha de última actualización; no se presentan como actuales.
- Primer contrato entre proyectos: sólo lectura. Cambios de tarea se hacen en Mission Control. Escritura desde el dashboard es una ampliación posterior con revisión concurrente y autorización explícita.
- Separación de permisos: asesor personal no puede despachar agentes, modificar código ni alterar calendario por disponer de lectura de tareas.
- Un backend modular puede servir ambos productos; no son obligatorios dos repositorios, servidores o bases. La inspección determina el despliegue mínimo. La propiedad lógica de los datos no cambia.
- Un único backend coordina escrituras. Nunca compartir la base activa como archivo con el celular.
- Sin dependencia circular: Mission Control funciona sin dashboard; dashboard funciona sin agente y muestra integración no disponible si Mission Control está apagado.

## 9. Paquetes ejecutables
Cada paquete reporta estado, archivos reales cambiados, pruebas/evidencia, bloqueos y siguiente dependencia. Un único escritor del repo.
MC00 Diagnóstico: inspeccionar stack, arranque, esquema, UI, contratos y estado; salida IMPLEMENTATION-MAP con rutas/versiones reales y delta mínimo. No despachar agentes de producto.
MC01 Resguardo/desacople [MC00]: snapshot verificable y backend sin Notion/worker; parar ante riesgo destructivo.
MC02 Dominio/backend [MC01]: modelo, migración, operaciones manuales, historial transaccional y revisión concurrente; pruebas de conservación.
MC03 UI [MC02]: Kanban/lista, captura, filtros, estados y errores; adaptación móvil mínima; no rediseño completo.
MC04 Recuperación/revisión [MC03]: pruebas locales y restauración aislada; evidencia reproducible. Fallo de persistencia bloquea publicación.
MC05 Canal privado [MC04]: verificar identidad/HTTPS/revocación y operación del servicio; no ampliar exposición sin permiso.
MC06 Ensayo móvil [MC05]: propietario prueba fuera de Wi-Fi crear/editar/completar/recargar; reporte de cierre real.
MC07 Importación [diferido, MC04 + exportación validada]: preview, conflictos e idempotencia.
MC08 Ejecutor [diferido, contrato instalado verificado]: aprobación, despacho, conciliación, fallos y piloto autorizado separado.
## 10. Aceptación
AC01 Crear proyecto/tarea, recargar/reiniciar: mismos IDs y campos.
AC02 Captura sólo título: defaults y proyecto opcional correctos.
AC03 Editar/completar/reabrir sin Notion/Hermes: persiste e historial; cero solicitudes de agente.
AC04 Kanban/lista: mismos registros/filtros; selector usable en móvil.
AC05 Guardado fallido conserva texto; conflicto concurrente no sobrescribe.
AC06 Migración sobre copia conserva datos; fallo no crea base vacía.
AC07 Restauración aislada verifica integridad, valores, historial y escritura.
AC08 Reinicio recupera backend sin relanzar solicitudes.
AC09 Propietario permitido, ajeno y canal ausente rechazados; revocación comprobada.
AC10 Android externo: CRUD manual y persistencia verificados.
AC11 Integración compartida sólo lectura no filtra secretos ni permite despacho.
Cierre: LOCAL-READY con AC01-08; ONLINE-PRIVATE-VERIFIED requiere además AC09-10. Casos no probados se marcan pendientes, no aprobados.
## 11. Tokens y condiciones de parada
Inspeccionar una vez; contexto por paquete: contrato relevante + mapa + archivos afectados + evidencia. No repetir documentos originales ni indexar repo completo.
Un gestor, un implementador reutilizable y revisión focalizada; roles no obligan tres procesos. Sin LLM en CRUD manual.
Dos intentos correctivos por mismo fallo como límite propuesto; luego bloqueo específico. Medir tokens/coste si proveedor los informa; no inventar ahorro.
Parar ante datos inciertos, snapshot inválido, acceso público, contrato de ejecutor no soportado o permisos ausentes. No reconstruir para evadir bloqueo.
## 12. Fuentes y pendientes
Base: textos funcional v0.2, contrapropuesta v0.3 y decisiones del usuario en esta conversación. Contratos técnicos aquí son propuestas.
Referencias de verificación: [SQLite Backup](https://sqlite.org/backup.html); [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve); [Hermes](https://hermes-agent.nousresearch.com/docs).
Pendientes de inspección: repo/stack/versiones, esquema real, canal/identidad y comandos. Destino externo y ensayo Android requieren propietario. Ningún pendiente autoriza suponer evidencia.

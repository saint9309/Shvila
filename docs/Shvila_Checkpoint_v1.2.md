# Shvila | Checkpoint de producto

**Versión 1.2 · 15 de diciembre de 2026**  
**Nombre elegido** · Shvila  
**Estado** · Base técnica local y preparación para VPS. Validación de voz pendiente.

> La tecnología al servicio de tu vida, no tu vida al servicio de la tecnología.

## Propósito

Shvila es un asistente de reflexión y un segundo cerebro personal. Permite contar algo desde Android, elegir qué conservar y volver a encontrarlo después. Una experiencia puede quedar como recuerdo sin convertirse en tarea, métrica o proyecto. El segundo objetivo es practicar diseño de agentes y desarrollo guiado por especificaciones con un caso real.

## Decisiones vigentes

1. Codex y Hermes trabajan con reglas comunes en AGENTS.md, habilidades del proyecto y un registro técnico breve. La sesión de chat de cada aplicación es independiente.
2. El código de referencia es público. La sincronización de trabajo entre equipos requiere un origen independiente y privado. El contexto privado abarca identidad, objetivos, decisiones, ideas, reflexiones, proyectos, vida personal, finanzas y salud. El usuario decide qué categorías llenar.
3. La bóveda personal se mantiene fuera de Git y de equipos administrados por terceros. El asistente solicita permiso antes de escribir. Los datos sensibles requieren confirmar el texto exacto.
4. El equipo personal conserva la instalación actual durante la transición. Para el uso continuo se prevé una única instancia de Hermes en un VPS, con el equipo personal como alternativa de recuperación. Se habilitará cada integración por separado.
5. Los datos privados permanecen inicialmente en casa. Una vez configurado el servidor se podrá elegir una carpeta acotada de capturas autorizadas disponible con la PC apagada. Trasladar la bóveda completa requiere otra decisión.
6. La prioridad de producto sigue siendo una conversación móvil natural. Telegram queda como canal de respaldo. Una prueba con audios sueltos no acredita conversación interrumpible.

## Pruebas que definen el primer uso real

| Caso | Criterio para darlo por hecho |
|---|---|
| Voz | Desde Android iniciar una charla de cinco minutos con pocos pasos, interrumpir al menos dos respuestas y retomar el hilo. |
| Consentimiento | Conversar sin crear notas. Pedir guardar una idea de prueba, revisar el texto y comprobar que apareció una sola nota. |
| Recuperación | Desde otra sesión encontrar esa nota, identificar su origen y distinguir el texto guardado de una inferencia. |
| Control | Modificar y eliminar la nota de prueba desde Obsidian. Comprobar que la búsqueda deja de devolverla. Revisar la retención de copias por separado. |
| Continuidad | Tras actualizar la segunda copia, Codex y Hermes coinciden en la decisión y el siguiente paso. |
| Disponibilidad | Desde datos móviles con la PC apagada, contactar al Hermes del VPS, comprobar que responde una sola vez y verificar qué información tiene disponible. |
| Recuperación del servicio | Restaurar una copia en un entorno aislado sin duplicar el bot de producción. |

## Privacidad y límites

La utilidad local de memoria escribe Markdown sin cifrar. La protección del disco y los respaldos se configura por separado. Un modelo externo puede recibir texto, audio o herramientas según el cliente. Revisar ese recorrido antes de introducir datos personales. Las políticas de memoria interna de Hermes, Codex y del proveedor deben revisarse independientemente de la bóveda.

Quedan fuera del primer lanzamiento el monitoreo pasivo, los puntajes personales, la publicación de servicios sin autenticación y la automatización de decisiones sensibles.

## Próximo hito

Validar el traspaso de un cambio técnico entre dos copias y probar la conversación móvil con la instalación existente. Luego ensayar el traslado del gateway. El estado operativo actualizado se registra en ESTADO.md.

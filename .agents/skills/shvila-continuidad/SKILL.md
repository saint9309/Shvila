---
name: shvila-continuidad
description: Retomar un proyecto de Shvila o dejar un traspaso técnico explícito entre Codex, Hermes y otro equipo.
---

1. Leé AGENTS.md y docs/ESTADO.md. Verificá el estado local con `python shvila.py status`.
2. En el repositorio público no guardes estado personal ni intentes subirlo. Para actualizar una copia pública limpia, revisá el remoto y usá `git pull --ff-only` solo a pedido. Reservá `python shvila.py start` y la sincronización para un origen privado verificado. Si no hay remoto, decí que la referencia es local. Una sesión ya iniciada podría requerir releer las instrucciones.
3. Exponé en pocas líneas el último resultado comprobado, el bloqueo y el paso siguiente. No inventes contexto de otras máquinas.
4. Al cerrar, actualizá exclusivamente el estado técnico del proyecto. Evitá nombres propios, cuentas, rutas de usuario, adjuntos, mensajes y datos de terceros.
5. Revisá el diff y los tests. Para sincronizar, usá `python shvila.py save --push` solo si el usuario quiere compartir esos cambios y puede revisar las confirmaciones. Verificá el resultado remoto antes de anunciarlo.

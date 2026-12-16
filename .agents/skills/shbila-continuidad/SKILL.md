---
name: shbila-continuidad
description: Retomar un proyecto de Shbila o dejar un traspaso técnico explícito entre Codex, Hermes y otro equipo.
---

1. Leé AGENTS.md y docs/ESTADO.md. Verificá el estado local con `python shbila.py status`.
2. Si el usuario quiere actualizar la copia y el árbol está limpio, usá `python shbila.py start`. Si no hay remoto, decí que la referencia es local. Una sesión ya iniciada podría requerir releer las instrucciones.
3. Exponé en pocas líneas el último resultado comprobado, el bloqueo y el paso siguiente. No inventes contexto de otras máquinas.
4. Al cerrar, actualizá exclusivamente el estado técnico del proyecto. Evitá nombres propios, cuentas, rutas de usuario, adjuntos, mensajes y datos de terceros.
5. Revisá el diff y los tests. Para sincronizar, usá `python shbila.py save --push` solo si el usuario quiere compartir esos cambios y puede revisar las confirmaciones. Verificá el resultado remoto antes de anunciarlo.

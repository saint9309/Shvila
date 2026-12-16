---
name: shbila-memoria
description: Registrar o recuperar una nota personal en Shbila cuando el usuario lo solicita expresamente desde un entorno personal.
---

1. Verificá que sea la PC personal o el servidor autorizado para esa memoria. En una PC de trabajo no abras la bóveda ni reproduzcas notas.
2. Preguntá qué conservar solo si el alcance es ambiguo. Si hay información sensible, mostrá primero el texto exacto y esperá consentimiento. Evitá incluir datos de terceros.
3. Usá `python scripts/memoria.py guardar --area ideas` con la categoría correspondiente. El texto se ingresa por entrada estándar. Sin una entrada interactiva y consentimiento verificable, dejá el resultado como propuesta, nunca como guardado. No uses la memoria automática del agente como sustituto.
4. Para recuperar una nota con autorización, usá `python scripts/memoria.py buscar`. Las coincidencias son rutas relativas. Consultá solo las notas necesarias, sin enviarlas a servicios externos sin autorización. Si el modelo es remoto, explicá el tratamiento antes de pasarle datos privados.
5. Al corregir o borrar, identificá el archivo preciso y usá Obsidian con el usuario. Las copias de respaldo y los historiales del proveedor se administran por separado.

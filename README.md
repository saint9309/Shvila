# Shvila · Memoria local para retomar una idea

Una conversación puede servir para pensar sin convertirse en un registro permanente. Shvila es un prototipo en Python para quienes quieren elegir **qué guardar**, ver el texto exacto y recuperarlo en otra sesión. La memoria personal se guarda en archivos Markdown fuera de Git.

[**Ver una captura de principio a fin**](docs/EJEMPLO.md) · [Propuesta comercial](docs/PROPUESTA.md) · [Criterios de producto](docs/Shvila_Checkpoint_v1.2.md) · [Estado técnico](docs/ESTADO.md)

## Qué se puede comprobar

| Decisión | Implementación | Alcance |
| --- | --- | --- |
| Una idea no es una tarea | [Guardado voluntario](scripts/memoria.py) | El texto solo se guarda al confirmar. Una búsqueda devuelve rutas de notas, no respuestas inventadas. |
| Separar memoria y proyecto | [Controles y pruebas](tests/test_shvila.py) | La utilidad rechaza una bóveda dentro de Git. Los archivos locales son texto sin cifrar. |
| Retomar el trabajo con otro agente | [Registro técnico](docs/ESTADO.md) y [herramienta de continuidad](shvila.py) | Se ensaya el intercambio entre copias temporales, no el traslado automático de chats. |

La conversación por voz desde Android, la disponibilidad permanente y el acceso desde un servidor son objetivos de diseño. No necesitás una API de IA, un bot ni una cuenta de pago para probar las notas.

## Probá las reglas sin crear una bóveda personal

Necesitás Python 3.11 o posterior. Descargá el ZIP desde **Code → Download ZIP**, extraelo y abrí una terminal en la carpeta que contiene `shvila.py`. Ejecutá las cuatro pruebas de memoria con datos temporales:

```sh
python -B -m unittest discover -s tests -k TestMemory -v
```

El resultado esperado es `OK`. Para probar el flujo manualmente, seguí el [ejemplo de captura y recuperación](docs/EJEMPLO.md). Para ejecutar también las pruebas de continuidad, instalá Git y corré la batería completa:

```sh
python -B -m unittest discover -s tests -v
```

## Código público y trabajo privado

Este repositorio distribuye código y ejemplos. No lo uses para sincronizar tu información personal. Si tenés un clon del proyecto público, revisá los cambios locales antes de actualizarlo. En una copia limpia sobre `main`, podés consultar el estado, actualizar por avance lineal y comprobar las rutas:

```sh
git status --short --branch
git pull --ff-only
python -B shvila.py check
```

Si hay cambios locales o historias divergentes, detenete y conservá ambas versiones. El comando `start` con un remoto configurado y las subidas de la utilidad exigen un **destino privado** del propietario. El rechazo de este origen público es intencional. No desactives ese control. Para el uso entre equipos, consultá la [guía de operación privada](docs/CONTINUIDAD.md).

## Mapa del proyecto

- [Código de memoria](scripts/memoria.py) y [pruebas](tests/test_shvila.py): consentimiento, recuperación y aislamiento.
- [Guía para agentes](AGENTS.md) y [habilidades del proyecto](.agents/skills/): contexto técnico de trabajo para Codex y Hermes.
- [Referencias de diseño](knowledge/): organización de notas, mentores y perfiles. No son funciones activas.
- [Preparación de servidor](docs/VPS.md), [flujo inactivo de n8n](workflows/telegram-referencia.json) y [optimizador opcional](tools/optimizer/): recursos independientes. No hace falta ejecutarlos para la demo.

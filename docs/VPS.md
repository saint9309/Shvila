# Shbila | Preparación del VPS

**Ventana propuesta** · 19 y 20 de diciembre de 2026. Esta guía no contrata recursos ni activa servicios.

## Qué contratar

Para una primera prueba con inferencia y voz por API, empezaría con Linux x86-64, 2 vCPU, 4 GB de RAM y 40 GB SSD ampliables. Es una estimación inicial para un usuario. Si se agregan n8n y procesos pesados de conversión, medir memoria antes de ampliar. Para modelos de voz o lenguaje ejecutados en el servidor hay que recalcular capacidad. Comparar precio de renovación, copias, tráfico, región y latencia desde el celular. La API de IA tiene un costo aparte.

## Antes de mover nada

1. En casa, ejecutar `python scripts/diagnostico.py`. Confirmar desde qué entorno corre Hermes, su versión, perfil activo, método de arranque, canal y si n8n también consume ese mismo bot. El diagnóstico no lee secretos.
2. Guardar un respaldo privado y cifrado de las configuraciones, los datos de Hermes, Obsidian y los volúmenes y clave de cifrado de n8n. Hacer una copia consistente con las bases en reposo. Probar recuperación en una ubicación separada. Nunca agregar estas copias a Git.
3. Elegir qué debe continuar disponible si la PC está apagada. Para empezar, limitar el servidor al agente y a una carpeta de prueba con datos ficticios. Mantener la bóveda personal existente en casa.

## Preparar el servidor

1. Elegir una distribución Linux mantenida, usuario sin privilegios de administrador para el agente, acceso de administración con clave SSH y acceso privado a las interfaces. Verificar un segundo acceso antes de modificar la autenticación. No publicar paneles, bases ni el editor de n8n en Internet.
2. Instalar Git y Python 3.11 o posterior con el sistema de paquetes de la distribución. Copiar la versión técnica revisada mediante un clon con acceso de solo lectura o transferir el paquete e inicializarlo con `python3 preparar.py`. No hace falta una sesión de GitHub con permisos de escritura en el VPS.
3. Ejecutar desde el clon `python3 scripts/diagnostico.py`, `python3 shbila.py check` y `python3 -B -m unittest discover -s tests`. El servidor usa una revisión conocida. Para actualizarlo desde un remoto de solo lectura, revisar el origen y usar `git pull --ff-only` sobre main limpia. No habilitar actualizaciones automáticas de instrucciones.
4. Instalar Hermes según su documentación oficial. Verificar la versión y el perfil. Configurar las credenciales en el propio servidor por un canal privado. No copiar el directorio completo de un agente que esté en ejecución.
5. Para una sesión de terminal, iniciar Hermes dentro de la raíz del clon. Para el gateway, integrar este ajuste en el perfil correcto y sustituir la ruta por la real. Conservar las demás claves existentes.

```yaml
terminal:
  cwd: /home/shbila/Shbila
```

6. Revisar las dos skills y ejecutar `hermes skills trust` desde el clon si la versión instalada lo admite. Verificar que el agente pueda leer ESTADO.md. Comprobar posibles instrucciones de mayor prioridad, como .hermes.md. El VPS no necesita datos personales para esta prueba.
7. Configurar un canal de prueba con acceso limitado a tu usuario. Verificar en esa versión `hermes gateway --help`, luego `hermes gateway install`, `hermes gateway start` y `hermes gateway status`. Comprobar el arranque tras reiniciar el VPS y cerrar la sesión SSH.

## Cambio de servicio y vuelta atrás

- Con un bot distinto para la prueba, validar el canal sin afectar el actual. Para usar el mismo bot, detener antes el consumidor de casa y comprobar que n8n no hace polling con el mismo token. Evitar dos procesos recibiendo las mismas entradas.
- Enviar una frase de prueba, verificar una sola respuesta, reiniciar el servidor y repetir desde la red móvil con la PC de casa apagada. Revisar el consumo y el comportamiento de los recordatorios.
- Si algo falla, detener el nuevo gateway antes de volver a iniciar el anterior. Revisar por separado las capturas creadas mientras estaba activo el VPS. No restaurar encima de una base en uso.
- Evaluar n8n después del primer éxito. El JSON de workflows es una referencia de una integración anterior. Mantenerla inactiva. Configurar almacenamiento persistente y validar el respaldo antes de trasladar automatizaciones.

## Memoria durante la transición

El agente remoto solo tiene acceso a archivos de su host y herramientas habilitadas. Con la PC de casa apagada, una nota que vive exclusivamente en ella no estará disponible. Probar primero con una bóveda temporal privada en el VPS y datos ficticios. Antes de elegir una ubicación definitiva, validar el acceso desde Android, la copia cifrada, la recuperación y la eliminación. Evitar dos escritores sincronizando la misma nota.

## Referencias

- [Instalación de Hermes](https://hermesagent.com/docs/getting-started/installation)
- [Configuración de Hermes](https://hermesagent.com/docs/user-guide/configuration)
- [Gateway de mensajería](https://hermesagent.com/docs/user-guide/messaging)
- [Skills de proyecto](https://hermesagent.com/docs/user-guide/features/skills)
- [Docker Compose para n8n](https://docs.n8n.io/deploy/host-n8n/install-options/install-using-docker-compose/)
- [Exportación de flujos de n8n](https://docs.n8n.io/workflows/export-import/)

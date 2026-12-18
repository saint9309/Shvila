# Una idea, dos decisiones de guardado

Un sábado en la feria se te ocurre probar otro envase. Querés poder pensar en voz alta sin que todo termine en tu archivo personal. Este ejemplo usa el programa local de Shvila y una frase ficticia. No requiere un modelo de IA ni una conexión a Internet.

> Probar el envase retornable en la feria del sábado

## Resultado de una prueba local

Cada fila corresponde a una ejecución distinta del programa con la misma carpeta de prueba:

| Acción | Resultado observado |
| --- | --- |
| Ingresar la frase y responder `NO` | `Cancelado. No se creó una nota.` |
| Buscar `envase` | `Coincidencias: 0` |
| Repetir la frase y confirmar con `GUARDAR` | Se creó un archivo Markdown en `ideas`. |
| Buscar `ENVASE` | `Coincidencias: 1` y la ruta de la nota. |

El programa encuentra texto literal sin distinguir mayúsculas y minúsculas. No deduce que «botella» significa «envase». La nota conserva el texto elegido y metadatos de fecha, área, origen y consentimiento. La búsqueda no consulta el historial de un chat.

## Repetí el caso en Windows

Necesitás Python 3.11 o posterior y una carpeta local nueva, fuera de Git y de carpetas sincronizadas. No uses información real. Abrí PowerShell en la raíz del proyecto.

1. Elegí una ubicación vacía. El ejemplo usa una carpeta bajo tu perfil. Si ya existe, elegí otro nombre. Inicializala con estos comandos y confirmá la ubicación con `PERSONAL`:

   ```powershell
   $env:SHVILA_VAULT = Join-Path $HOME "PruebaLocalShvila"
   python -B scripts/memoria.py init
   ```

2. Ejecutá el guardado, ingresá la frase de la feria y respondé `NO`:

   ```powershell
   python -B scripts/memoria.py guardar --area ideas
   ```

3. Ejecutá la búsqueda e ingresá `envase`. Comprobá que no haya coincidencias:

   ```powershell
   python -B scripts/memoria.py buscar
   ```

4. Repetí el guardado y confirmá con `GUARDAR` después de revisar la frase. Volvé a buscar con `ENVASE`. Abrí el único archivo encontrado dentro de `Shvila/ideas` y compará su contenido con la frase original.

La variable de entorno dura lo que dura esa sesión de PowerShell. Los archivos persisten en el disco. Al terminar, podés retirar la carpeta de prueba desde el explorador tras verificar que solo contiene tus ejemplos. La utilidad no cifra ni administra respaldos.

[Ver la implementación](../scripts/memoria.py) · [Volver al proyecto](../README.md) · [Evaluar el taller individual](PROPUESTA.md)

# AI Context Optimizer 2.0
## Instructivo de instalación y puesta en marcha — Windows 10/11

Esta guía corresponde al paquete `AI-Context-Optimizer-v2.zip`. La aplicación funciona localmente, sin claves API ni servicios de IA. La primera instalación requiere Internet.

## 1. Requisitos

| Componente | Función | Instalación |
| --- | --- | --- |
| Python 3.10 o superior (3.12 recomendado) | Ejecutar la aplicación | Manual, una sola vez |
| pip y Tkinter | Instalar librerías y mostrar la ventana | Normalmente incluidos con Python para Windows |
| MarkItDown con extras `[all]` | Convertir documentos | Automática o manual |
| Pillow >= 10 | Optimizar imágenes | Automática |
| PyMuPDF >= 1.24 | Detectar y renderizar páginas PDF escaneadas | Automática; necesario para OCR de PDF |
| tkinterdnd2 | Arrastrar y soltar | Automática; opcional si se usan los botones |
| tiktoken | Conteo de tokens textuales con `o200k_base` | Automática; opcional |
| Tesseract OCR + idiomas español e inglés | Extraer texto de imágenes y páginas escaneadas | Manual; opcional |

No es necesario instalar Node.js, Docker, Git, ni configurar Azure u OpenAI para las funciones locales de esta versión.

## 2. Comprobar o instalar Python

Si ya convertiste archivos con MarkItDown, probablemente puedas saltar la instalación de Python. Abrí PowerShell y verificá:

```powershell
python --version
python -m pip --version
python -m pip show markitdown
```

Si Python no está disponible, instalalo con:

```powershell
winget install -e --id Python.Python.3.12
```

Cerrá y reabrí PowerShell después de instalarlo. Repetí las verificaciones. Si no tenés Winget, descargá Python desde https://www.python.org/downloads/ y marcá la opción de agregar Python al PATH durante la instalación, si se ofrece.

Para verificar Tkinter:

```powershell
python -m tkinter
```

Debería aparecer una pequeña ventana de prueba. Cerrala para continuar. Si no se encuentra Tkinter, modificá o repará la instalación de Python incluyendo Tcl/Tk.

## 3. Descomprimir y abrir la aplicación

1. Descargá `AI-Context-Optimizer-v2.zip`.
2. Clic derecho sobre el ZIP → **Extraer todo**. Elegí una carpeta permanente de tu usuario.
3. Dentro de la carpeta extraída, conservá juntos los siguientes archivos:

```text
AI-Context-Optimizer/
├── Abrir_AI_Context_Optimizer.bat
├── app.pyw
├── core.py
└── LEEME.txt
```

4. Hacé doble clic en `Abrir_AI_Context_Optimizer.bat` **sin ejecutar como administrador**. El archivo BAT comprueba Python e instala las librerías que detecta como faltantes.
5. Debería abrirse la ventana AI Context Optimizer. Si una dependencia opcional falla, la aplicación puede seguir funcionando con menos funcionalidades.

### Instalación manual de las librerías (solo si hace falta)

Si el BAT falla al instalar paquetes, o si querés asegurarte de contar con los extras de conversión, ejecutá en PowerShell:

```powershell
python -m pip install "markitdown[all]" "Pillow>=10" "PyMuPDF>=1.24" tkinterdnd2 tiktoken
```

El BAT verifica que MarkItDown pueda importarse, pero no comprueba todos sus extras si ya estaba instalado. Este comando también sirve para completar esos extras.

Verificá las importaciones y la herramienta de conversión:

```powershell
python -c "import tkinter, markitdown, PIL, pymupdf, tkinterdnd2, tiktoken; print('Dependencias Python OK')"
python -m markitdown --help
python -m pip check
```

El primer comando verifica las importaciones, no todas las conversiones posibles. `pip check` comprueba las dependencias instaladas en ese entorno Python.

## 4. Instalar OCR local (recomendado para escaneos)

Tesseract es un programa independiente, no una librería que el BAT instale. Es necesario únicamente para leer texto de imágenes y páginas escaneadas. No lo necesitás para optimizar imágenes o convertir PDF con texto seleccionable.

En PowerShell:

```powershell
winget install -e --id UB-Mannheim.TesseractOCR
```

Si el instalador permite seleccionar paquetes de idiomas, elegí Spanish (`spa`) y English (`eng`). Cerrá y reabrí la aplicación después de instalarlo.

### Verificar Tesseract e idiomas

En una nueva ventana de PowerShell:

```powershell
tesseract --version
tesseract --list-langs
```

Si PowerShell no reconoce el comando, probá la ruta habitual de instalación:

```powershell
& "C:\Program Files\Tesseract-OCR\tesseract.exe" --version
& "C:\Program Files\Tesseract-OCR\tesseract.exe" --list-langs
```

La lista debe incluir `spa` y `eng` para disponer de OCR en ambos idiomas. La aplicación busca Tesseract tanto en el PATH como en ubicaciones habituales de instalación; no es imprescindible agregarlo al PATH si está en una de ellas.

### Si no aparece el idioma español

1. Entrá en https://github.com/tesseract-ocr/tessdata_fast y descargá el archivo `spa.traineddata`.
2. Copialo a la carpeta `tessdata` de tu instalación, por ejemplo `C:\Program Files\Tesseract-OCR\tessdata`. Si corresponde, repetí el procedimiento para `eng.traineddata`. Windows puede pedir permiso para copiar ahí.
3. Repetí `--list-langs` y reabrí la aplicación.

Documentación del motor: https://tesseract-ocr.github.io/tessdoc/Installation.html

## 5. Primera prueba funcional

Usá archivos de prueba no confidenciales. En la aplicación, elegí el perfil **Equilibrado**, dejá activado **OCR local (Tesseract)** si lo instalaste y arrastrá los archivos o elegilos mediante los botones.

| Prueba | Resultado esperado |
| --- | --- |
| PDF con texto seleccionable | Un `contenido.md` con texto extraído |
| Imagen JPG o PNG | Un `imagen.webp` optimizado |
| Imagen con texto legible | Un `contenido.md` de OCR si Tesseract está disponible y activado |
| PDF escaneado con poco texto seleccionable | OCR local de las páginas detectadas, si PyMuPDF y Tesseract están disponibles |
| Opción Tokens con tiktoken | Conteo textual según `o200k_base`; la primera activación puede descargar el vocabulario |
| Opción Crear ZIP de salida | Un `contexto.zip` con los resultados seleccionados por la aplicación |

La conversión comienza al soltar los archivos. Al finalizar, usá **Abrir salida** o **Abrir informe**. Por defecto, se crea `AI_Context` dentro de la primera carpeta elegida o junto al primer archivo. Los originales se conservan.

## 6. Configuración inicial sugerida

- Perfil de imagen: **Equilibrado**.
- OCR local: activado si instalaste Tesseract.
- Incluir subcarpetas y omitir duplicados idénticos: activados.
- Tokens con tiktoken: activalo si querés un conteo textual más preciso para ese vocabulario; el conteo efectivo depende del modelo.
- Fragmentos: desactivados para empezar; activalos cuando trabajes con documentos extensos.
- ZIP: opcional, útil para empaquetar resultados, no para reducir tokens por sí mismo.

Configurá las opciones antes de arrastrar los archivos. Para abrirla más rápido, podés crear un acceso directo al BAT y colocarlo en el Escritorio; mantené los archivos originales de la aplicación en su carpeta.

## 7. Solución de problemas

| Problema | Qué hacer |
| --- | --- |
| Python o pip no reconocido | Reabrí PowerShell; verificá Python y usá `python -m pip` |
| La aplicación no abre | Ejecutá el BAT desde PowerShell para leer el error; comprobá las importaciones del paso 3 |
| No funciona arrastrar y soltar | Ejecutá sin privilegios de administrador; instalá `tkinterdnd2` o usá los botones |
| PDF/Word/Excel no se convierte | Instalá los extras con `python -m pip install "markitdown[all]"` |
| OCR no disponible | Comprobá el ejecutable de Tesseract y sus idiomas |
| OCR de PDF no disponible | Comprobá PyMuPDF además de Tesseract |
| Conteo con tiktoken no disponible | Instalá `tiktoken` y permití la descarga inicial de su vocabulario; queda disponible la estimación simple |

Para ejecutar el BAT desde PowerShell, entrá a la carpeta extraída (ajustá la ruta) y ejecutá:

```powershell
cd "C:\ruta\AI-Context-Optimizer"
.\Abrir_AI_Context_Optimizer.bat
```

## 8. Privacidad y límites

La conversión convencional y el OCR funcionan localmente. Las instalaciones y la descarga opcional del vocabulario de tiktoken sí necesitan Internet. Los resultados e informes pueden contener información sensible y no están cifrados, incluido el ZIP. Verificá fechas, importes y tablas contra los originales antes de analizar resúmenes bancarios. El OCR no es infalible y la aplicación no estima tokens visuales ni garantiza una reducción fija de tokens.

Esta guía se preparó revisando el lanzador BAT, el código y el LEEME incluidos en la versión 2.0. No se ejecutó la instalación en tu computadora: las pruebas del paso 5 permiten confirmar su funcionamiento en tu entorno Windows.

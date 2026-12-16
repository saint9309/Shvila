@echo off
setlocal
cd /d "%~dp0"
python -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
if errorlevel 1 (
  echo Python no encontrado o incompatible. Usa Python 3.12 y vuelve a abrir.
  pause
  exit /b 1
)
python -c "import markitdown" >nul 2>&1
if errorlevel 1 (
  echo Instalando MarkItDown y sus formatos compatibles...
  python -m pip install "markitdown[all]"
  if errorlevel 1 goto fail
)
python -c "from PIL import Image; assert hasattr(Image,'Resampling')" >nul 2>&1
if errorlevel 1 (
  echo Instalando Pillow...
  python -m pip install "Pillow>=10"
  if errorlevel 1 goto fail
)
python -c "import pymupdf" >nul 2>&1
if errorlevel 1 (
  echo Instalando PyMuPDF para detectar y renderizar escaneos...
  python -m pip install "PyMuPDF>=1.24"
  if errorlevel 1 echo Aviso: deteccion de PDF escaneado no disponible.
)
python -c "import tkinterdnd2" >nul 2>&1
if errorlevel 1 (
  echo Instalando soporte de arrastrar y soltar...
  python -m pip install tkinterdnd2
  if errorlevel 1 echo Aviso: usa los botones si el arrastre no funciona.
)
python -c "import tiktoken" >nul 2>&1
if errorlevel 1 (
  echo Instalando contador opcional de tokens...
  python -m pip install tiktoken
  if errorlevel 1 echo Aviso: se puede usar el contador aproximado.
)
python "%~dp0app.pyw"
if errorlevel 1 goto fail
exit /b 0
:fail
echo No se pudo iniciar. Revisa los mensajes anteriores.
pause
exit /b 1

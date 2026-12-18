# Continuidad en un espacio privado

Esta guía es para quien administra un entorno personal de trabajo entre equipos. La demo pública y las notas locales funcionan sin sincronización. No uses este repositorio público como destino personal ni subas una bóveda a Git.

## Requisitos del flujo privado

El flujo requiere Git, Python 3.11 o posterior, GitHub CLI con la cuenta propietaria y una copia técnica independiente en un repositorio **privado** llamado `Shvila` bajo esa cuenta. Si ese nombre ya corresponde a un repositorio público, no se cumple el requisito: trabajá localmente. No se crea otro destino de forma automática. Para recibir solo actualizaciones públicas, seguí el [README](../README.md).

Antes de operar, comprobá el propietario, la visibilidad y el remoto de lectura y escritura en cada equipo autorizado. Los comandos siguientes son solo de diagnóstico desde la raíz del clon:

```sh
gh auth status
git remote -v
python -B shvila.py status
python -B shvila.py check
```

Usá únicamente cuentas y equipos permitidos. No copies datos del trabajo a una cuenta personal ni compartas credenciales. Las instrucciones de sesión presuponen un origen privado ya configurado. En Linux usá `python3 shvila.py` en lugar del lanzador de Windows.

## Si ya usabas la versión anterior

**Si ya tenías notas**, hacé una copia privada antes de cambiar nombres. Dentro de tu bóveda, renombrá la carpeta del proyecto como `Shvila` y su marcador oculto anterior como `.shvila-local`. Conservá las notas. Configurá `SHVILA_VAULT` con la carpeta que contiene a Shvila. Probá la búsqueda de una nota conocida antes de crear otras. Si ya existen ambas carpetas, comparalas primero sin sobrescribirlas.

## Una sesión de trabajo

1. Ejecutá `.\shvila.cmd start`. Con origin configurado, valida el destino y solo acepta una actualización lineal sobre main limpia. Sin origin lee el estado local.
2. Abrí Codex en la carpeta Shvila o iniciá Hermes desde ella. Pedile «Leé el estado de Shvila y decime dónde quedamos». Revisá las skills y usá `hermes skills trust` en versiones compatibles para habilitarlas en ese clon. No reemplaces la configuración global de ninguno de los agentes.
3. Actualizá docs/ESTADO.md con los avances útiles. `.\shvila.cmd save` muestra el diff y crea un commit local tras confirmación. `.\shvila.cmd save --push` agrega la subida revisada. Para subir commits ya guardados, usá `.\shvila.cmd push`. Los commits de la utilidad usan una identidad técnica local.
4. Antes de cambiar de PC, verificá que la subida haya terminado. En la otra PC ejecutá start y compará el último identificador con status. No se sincronizan conversaciones, credenciales, versiones de programas ni notas privadas.

La utilidad trabaja con archivos técnicos ya versionados. Para agregar una ruta nueva hay que revisar el contenido y las reglas de .gitignore y shvila.py. No se agregan directorios enteros por comodidad. Los controles por patrones pueden no detectar todos los datos sensibles. La revisión humana sigue siendo necesaria.

**Si ambas PC editaron el mismo archivo**, conservá los cambios locales y revisá `git log --graph --all --oneline`. La utilidad detiene la operación si las ramas divergieron. Prepará la conciliación en una rama aparte. Evitá reset destructivo y force push.

## Obsidian en el equipo personal

Usá una ruta absoluta de tu bóveda existente o una nueva. El ejemplo crea una subcarpeta Shvila en una bóveda independiente bajo tu perfil. La variable dura solo en la sesión actual. Usá siempre la misma ruta para recuperar las notas. Revisá la ubicación con el explorador antes de confirmar.

```powershell
$env:SHVILA_VAULT = Join-Path $HOME "BovedaPersonal"
python scripts/memoria.py init
python scripts/memoria.py guardar --area ideas
python scripts/memoria.py buscar
```

Para probar, ingresá una frase ficticia, confirmá y buscala desde otra ejecución. Abrí BovedaPersonal en Obsidian. Editá o eliminá la nota de prueba desde allí. La memoria usa archivos Markdown locales sin cifrar. No se suben a GitHub. La utilidad no cambia las preferencias de memoria de los agentes ni gestiona los respaldos. No usar esta función en el equipo laboral.

# Shvila

Contexto técnico compartido entre Codex y Hermes. La memoria personal permanece en una bóveda aparte.

**Primera lectura** · [Estado actual](docs/ESTADO.md) · [Checkpoint 1.2](docs/Shvila_Checkpoint_v1.2.md) · [Preparación del VPS](docs/VPS.md)

## Empezar en casa

Requisitos del núcleo · [Git](https://git-scm.com/downloads), [Python 3.11 o posterior](https://www.python.org/downloads/) y, para conectar el remoto desde la utilidad, [GitHub CLI](https://cli.github.com/). La instalación de la base prepara una copia local. No modifica el Hermes, n8n, Docker u Obsidian existentes.

Abrí PowerShell en esta carpeta y ejecutá lo siguiente.

```powershell
.\shvila.cmd status
.\shvila.cmd check
python scripts/diagnostico.py
.\shvila.cmd start
```

En Linux reemplazá `.\shvila.cmd` por `python3 shvila.py`. Si un equipo está administrado por una organización, usá únicamente las herramientas y cuentas permitidas en él. La configuración inicial de la memoria se hace en el equipo personal.

## Conectar las dos PC

El origen es [saint9309/Shvila](https://github.com/saint9309/Shvila), rama principal `main`. En cada equipo autorizado, abrí una terminal en una carpeta local fuera de OneDrive. Verificá primero `gh auth status`. Si falta tu sesión personal, usá `gh auth login --hostname github.com` y elegí HTTPS. Después cloná una sola vez.

```powershell
gh repo clone saint9309/Shvila
Set-Location .\Shvila
git remote -v
.\shvila.cmd check
.\shvila.cmd start
```

Si ya tenés el clon, entrá en él directamente. Evitá inicializar una nueva historia local, reutilizar un paquete anterior o compartir credenciales entre equipos. Las sesiones de GitHub CLI se configuran por separado. Si Git necesita autenticación HTTPS, podés usar `gh auth setup-git --hostname github.com` desde tu PC personal.

## Si ya usabas la versión anterior

Si tu copia es un clon de este mismo repo, comprobá que estés en la rama main y que no haya cambios locales sin guardar. Conservá el historial y actualizá el origen antes de usar el comando nuevo. Para un clon por HTTPS usá lo siguiente.

```powershell
git remote set-url origin https://github.com/saint9309/Shvila.git
git pull --ff-only
.\shvila.cmd check
```

Si usás SSH, la dirección es `git@github.com:saint9309/Shvila.git`. Si la copia proviene del primer paquete local con una historia independiente, cloná el repo en otra carpeta y revisá las diferencias antes de trasladar cambios propios.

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

## Qué se consolidó

| Ubicación | Uso |
|---|---|
| AGENTS.md y .agents/skills/ | Instrucciones, continuidad y memoria voluntaria |
| knowledge/hermes/ | Mission Control y perfiles, como propuestas de diseño |
| knowledge/mentores/ | Arquitectura, prompts de Tracy y diseño de memoria |
| knowledge/obsidian/ | Taxonomía, plantillas y referencias del segundo cerebro |
| tools/optimizer/ | Código y guía de AI Context Optimizer v2. Su iniciador puede instalar dependencias si lo ejecutás. |
| workflows/ | Flujo de Telegram para n8n inactivo, sin credenciales. No lo actives si Hermes usa el mismo bot. |

Las referencias heredadas describen diseños anteriores. Para la operación actual tienen prioridad estas instrucciones y el checkpoint vigente. Los originales y archivos históricos se conservan sin cambios en su ubicación anterior.

## Verificación

```powershell
python -B -m unittest discover -s tests
```

Las pruebas de continuidad usan dos copias temporales y paquetes Git locales. Las pruebas de voz, bot y sincronización entre equipos físicos se hacen por separado.

[Instrucciones de Codex](https://developers.openai.com/codex/guides/agents-md/) · [Contexto de Hermes](https://hermesagent.com/docs/user-guide/features/context-files) · [Clonar un repositorio](https://cli.github.com/manual/gh_repo_clone)

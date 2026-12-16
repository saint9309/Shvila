"""Notas privadas en Markdown. Sin servicios externos. Usar solo en un equipo personal."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import sys
import uuid

ROOT=Path(__file__).resolve().parents[1]
AREAS=("entrada","identidad","objetivos","decisiones","ideas","reflexiones","proyectos","vida","finanzas","salud")

def vault(base=None):
    raw=base or os.getenv("SHVILA_VAULT")
    if not raw or not Path(raw).is_absolute():
        raise ValueError("Configurá SHVILA_VAULT con la ruta absoluta de tu bóveda personal.")
    parent=Path(raw).resolve()
    if parent==Path(parent.anchor) or parent==Path.home().resolve():
        raise ValueError("Elegí una carpeta específica.")
    if any(part.lower().startswith(("onedrive",".git",".codex",".hermes")) for part in parent.parts):
        raise ValueError("Elegí una ubicación privada fuera de OneDrive y de las carpetas de agentes.")
    p=parent/"Shvila"
    if p.resolve()!=p or p.is_relative_to(ROOT) or ROOT.is_relative_to(p):
        raise ValueError("Separá la memoria del repo. No uses enlaces ni uniones.")
    if any((d/".git").exists() for d in [p,*p.parents]):
        raise ValueError("La memoria debe quedar fuera de cualquier repositorio Git.")
    for name in [*AREAS,".shvila-local","Inicio.md"]:
        child=p/name
        if child.resolve()!=child or child.is_symlink():
            raise ValueError("Se encontró una ruta redirigida. No se modificó la bóveda.")
    return p

def init(p):
    marker=p/".shvila-local"
    if p.exists() and not marker.is_file() and any(p.iterdir()):
        raise ValueError("Ya existe una carpeta Shvila con otros archivos. Elegí otra bóveda.")
    p.mkdir(parents=True,exist_ok=True,mode=0o700)
    if not marker.exists():
        marker.write_text("shvila-v1\n",encoding="utf8")
    for area in AREAS:
        (p/area).mkdir(exist_ok=True,mode=0o700)
    if not (p/"Inicio.md").exists():
        with (p/"Inicio.md").open("x",encoding="utf8") as f:
            f.write("# Shvila\n\nEsta es mi memoria personal. Guardo solo lo que elijo conservar.\n\n")
            f.write("Las áreas son carpetas. Puedo editar, mover o eliminar las notas en Obsidian.\n\n")
            for name in AREAS:
                f.write("- "+name.capitalize()+"\n")

def require_init(p):
    if not (p/".shvila-local").is_file():
        raise ValueError("Primero usá init desde tu equipo personal.")

def save(p,area,body,consent=False):
    require_init(p)
    if not consent or not body.strip() or area not in AREAS:
        raise ValueError("Se necesita un área válida, texto y consentimiento explícito.")
    now=datetime.now().astimezone()
    file=p/area/(now.strftime("%Y%m%d-%H%M%S-")+uuid.uuid4().hex[:8]+".md")
    fd=os.open(file,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"w",encoding="utf8") as f:
        f.write("---\nfecha: "+now.isoformat(timespec="seconds")+"\narea: "+area+
                "\nfuente: captura-voluntaria\nconsentimiento: true\n---\n\n"+body.strip()+"\n")
    return file

def find(p,term):
    require_init(p)
    if not term.strip():
        raise ValueError("Ingresá una búsqueda.")
    for area in AREAS:
        for f in sorted((p/area).glob("*.md")):
            if f.is_symlink() or not f.is_file() or f.resolve()!=f or f.stat().st_size>1000000:
                continue
            content=f.read_text(encoding="utf-8-sig")
            if term.strip().casefold() in content.casefold():
                yield f.relative_to(p)

def main():
    parser=argparse.ArgumentParser(description="Shvila · notas locales en una bóveda personal")
    parser.add_argument("action",choices=["init","guardar","buscar"])
    parser.add_argument("--area",default="entrada",choices=AREAS)
    a=parser.parse_args()
    p=vault()
    if a.action=="init":
        print("Se crearán carpetas en",p)
        if input("En tu equipo personal escribí PERSONAL para continuar > ")!="PERSONAL":
            raise ValueError("Cancelado.")
        init(p)
        print("Memoria lista. Abrí la carpeta de la bóveda en Obsidian.")
    elif a.action=="guardar":
        body=input("Texto exacto de la nota, en una línea > ")
        print("Se guardará en",a.area,"como Markdown sin cifrar. Texto:",body)
        if input("Escribí GUARDAR para confirmar > ")!="GUARDAR":
            raise ValueError("Cancelado. No se creó una nota.")
        print("Guardado",save(p,a.area,body,True).relative_to(p))
    else:
        matches=list(find(p,input("Texto a buscar > ")))
        for hit in matches:
            print(hit)
        print("Coincidencias:",len(matches))

if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,EOFError,KeyboardInterrupt) as exc:
        print("Shvila ·",exc,file=sys.stderr)
        sys.exit(1)

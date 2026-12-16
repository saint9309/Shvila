"""Shbila · herramientas de sincronización con revisión explícita."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PRIVATE = "PRIVATE"
class Stop(Exception):
    pass

def run(*args, quiet=False, optional=False):
    p = subprocess.run(args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       text=True, encoding="utf-8", errors="replace")
    if p.returncode and not optional:
        if quiet:
            raise Stop("No pude verificar el servicio. Revisá tu sesión con gh auth status, el acceso y la conexión.")
        raise Stop(p.stderr.strip() or p.stdout.strip() or "Falló " + args[0])
    return p.stdout.strip() if not p.returncode else ""

def git(*args, **kwargs):
    return run("git", *args, **kwargs)

def branch():
    if Path(git("rev-parse", "--show-toplevel")).resolve() != ROOT:
        raise Stop("Abrí un clon independiente de Shbila.")
    if git("branch", "--show-current") != "main":
        raise Stop("Los comandos de sincronización de Shbila operan sobre main.")
    if git("ls-files","-u"):
        raise Stop("Hay conflictos pendientes. Revisá git status.")
    for item in ["MERGE_HEAD","REBASE_HEAD","CHERRY_PICK_HEAD","rebase-merge","rebase-apply","BISECT_LOG"]:
        if (ROOT / git("rev-parse","--git-path",item)).exists():
            raise Stop("Hay una operación de Git pendiente.")

def has_origin():
    return "origin" in git("remote").splitlines()

def destination(owner):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}",owner):
        raise Stop("Número o nombre de cuenta incorrecto.")
    return owner+"/Shbila"

def require_account(owner):
    if not shutil.which("gh"):
        raise Stop("Se necesita GitHub CLI para verificar la cuenta y el repositorio privado. Ver README.md.")
    login=run("gh","api","--hostname","github.com","user","--jq",".login",quiet=True)
    if login.lower()!=owner.lower():
        raise Stop("La sesión de GitHub no corresponde al propietario personal indicado.")

def verify(owner):
    slug=destination(owner)
    require_account(owner)
    info=json.loads(run("gh","repo","view","github.com/"+slug,"--json","visibility,nameWithOwner",quiet=True))
    if info.get("visibility")!=PRIVATE or info.get("nameWithOwner","").lower()!=slug.lower():
        raise Stop("Se requiere el repositorio PRIVADO del propietario indicado.")
    return "https://github.com/"+slug+".git"

def validate_remote():
    if not has_origin():
        raise Stop("Sin origin. Usá conectar o publicar desde la PC personal.")
    urls=[git("remote","get-url","--all","origin"),git("remote","get-url","--push","--all","origin")]
    m=re.fullmatch(r"(?:https://github\.com/|git@github\.com:)([a-zA-Z0-9-]+)/Shbila(?:\.git)?",urls[0],re.I)
    if not m or urls[0]!=urls[1]:
        raise Stop("Origen no admitido. Verificá que la lectura y escritura apunten al mismo Shbila de GitHub.")
    verify(m.group(1))

def clean():
    if git("status","--porcelain","--untracked-files=normal"):
        raise Stop("Hay cambios locales. Revisalos y guardalos antes de actualizar.")

def fetch_tip():
    remote=git("ls-remote","--heads","origin","refs/heads/main")
    if not remote:
        if git("ls-remote","--heads","origin"):
            raise Stop("El remoto tiene otra rama inicial. Revisá su contenido.")
        return ""
    git("fetch","--no-tags","origin","refs/heads/main")
    return git("rev-parse","FETCH_HEAD")

def advance():
    clean()
    tip=fetch_tip()
    if not tip:
        print("Origen vacío. Falta realizar la primera subida.")
        return
    local=git("rev-parse","HEAD")
    base=git("merge-base",tip,local,optional=True)
    if base==tip:
        print("Sin cambios entrantes." if tip==local else "Hay commits locales pendientes de subir.")
        return
    if base!=local:
        raise Stop("Historias divergentes. Se conservan ambas. Revisá git log --graph --all --oneline.")
    git("merge","--ff-only",tip)
    print("Actualización aplicada sin fusionar cambios paralelos.")

def inspect_tree(rev="HEAD"):
    blobs=[]
    for line in git("ls-tree","-r",rev).splitlines():
        meta,path=line.split("\t",1)
        if meta.split()[0] not in ("100644","100755") or not allowed(path):
            raise Stop("Ruta no habilitada para compartir. Revisá el árbol del commit.")
        blobs.append((path,meta.split()[-1]))
    import io
    result=subprocess.run(["git","cat-file","--batch"],cwd=ROOT,stdout=subprocess.PIPE,
                          input="".join(oid+"\n" for _,oid in blobs).encode("ascii"))
    if result.returncode:
        raise Stop("No se pudo revisar el contenido de Git.")
    buf=io.BytesIO(result.stdout)
    for path,oid in blobs:
        header=buf.readline().decode().split()
        if len(header)!=3 or header[0]!=oid or header[1]!="blob":
            raise Stop("El árbol de Git no es válido.")
        check(path,buf.read(int(header[2])).decode("utf-8-sig"))
        if buf.read(1)!=b"\n":
            raise Stop("Lectura incompleta de Git.")

def allowed(name):
    fixed={".gitignore",".gitattributes","AGENTS.md","README.md","shbila.cmd","shbila.py",
           "workflows/telegram-referencia.json","tools/optimizer/LEEME.txt"}
    if name in fixed:
        return True
    if not re.fullmatch(r"[a-zA-Z0-9_. /-]+",name):
        return False
    if set(name.lower().split("/"))&{"..","private","privado","data","backups",".env",".hermes",".codex",".obsidian","ai_context","node_modules"}:
        return False
    return bool(re.fullmatch(r"(?:docs/[^/]+\.md|knowledge/.+\.md|(?:scripts|tests)/[^/]+\.py|\.agents/skills/[\w-]+/SKILL\.md|tools/optimizer/.+\.(?:md|pyw?|js|css|html|svg|bat))",name))

def check(name,content):
    if len(content)>1000000 or "\0" in content or "\ufffd" in content:
        raise Stop("Revisá formato o tamaño de "+name)
    patterns=[r"-----BEGIN (?:OPENSSH |RSA |EC )?PRIVATE KEY-----",r"gh[pors]_[\w]{20,}|github_pat_\w{20,}",
              r"\bsk-[A-Za-z0-9_-]{20,}|\bAKIA[0-9A-Z]{16}\b",r"\b\d{7,12}:[\w-]{28,}",
              r"(?i)(?:api[_-]?key|password|secret|access_token|bot_token)\s*[:=]\s*(?!getpass\.getpass\()['\"]?[a-z0-9_\-+./=]{14,}",
              r"(?i)\bBearer\s+[a-z0-9_.=-]{14,}",r"(?i)\b[A-Z]:\\Users\\[^\\\s]+\\",
              r"(?i)https?://[^/\s@]+:[^/\s@]+@"]
    if any(re.search(p,content) for p in patterns):
        raise Stop("Señal de dato privado en "+name+". Revisá el archivo antes de continuar.")
    if name.startswith("workflows/"):
        w=json.loads(content)
        if w.get("active") is not False or w.get("pinData") or any(n.get("credentials") for n in w.get("nodes",[])):
            raise Stop("El flujo debe estar desactivado, sin credenciales ni muestras.")

def review_pending():
    branch()
    if git("diff","--cached","--name-only"):
        raise Stop("Hay cambios preparados fuera de Shbila. Revisá git diff --cached.")
    raw=git("diff","--name-only","-z","--no-renames").strip("\0")
    names=raw.split("\0") if raw else []
    for n in names:
        p=ROOT/n
        if not allowed(n) or p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(ROOT):
            raise Stop("Hay una baja, enlace o ruta que requiere revisión manual.")
        check(n,p.read_text(encoding="utf-8"))
    if git("ls-files","--others","--exclude-standard"):
        raise Stop("Hay archivos nuevos. Revisalos por separado. Este comando solo incluye archivos ya versionados.")
    return names

def consent(word):
    if input("Para continuar escribí "+word+" > ").strip()!=word:
        raise Stop("Operación cancelada.")

def identity():
    return ["-c","user.name=Shbila","-c","user.email=shbila@localhost.invalid"]

def save(push=False):
    names=review_pending()
    if names:
        reviewed=git("diff","--no-ext-diff","--",*names)
        print(git("diff","--stat"))
        print(reviewed)
        print("Verificá que solo haya contenido técnico compartible.")
        consent("GUARDAR")
        if git("diff","--no-ext-diff","--",*names)!=reviewed:
            raise Stop("Cambios posteriores a la revisión. Volvé a revisar.")
        git("add","-u","--",*names)
        tree=git("write-tree")
        inspect_tree(tree)
        if git("diff","--name-only") or git("diff","--cached","--no-ext-diff")!=reviewed:
            raise Stop("El contenido cambió durante la revisión. Inspeccioná el índice.")
        git(*identity(),"commit","-m","Shbila | Actualizar estado técnico y recursos")
        print("Commit local guardado.")
    else:
        print("Sin cambios locales pendientes.")
    if push:
        upload()

def upload():
    branch()
    clean()
    validate_remote()
    tip=fetch_tip()
    here=git("rev-parse","HEAD")
    if tip==here:
        print("main ya está sincronizada.")
        return
    if tip and git("merge-base",tip,here,optional=True)!=tip:
        raise Stop("El remoto avanzó. No se sobrescribió nada. Revisá ambas historias.")
    rev=(tip+"..HEAD") if tip else "HEAD"
    for commit in git("rev-list",rev).splitlines():
        inspect_tree(commit)
    print(git("log","--oneline","--stat",rev))
    print("Destino privado verificado:",git("remote","get-url","origin"))
    consent("SUBIR")
    git("push","-u","origin","HEAD:refs/heads/main")
    if git("ls-remote","--heads","origin","refs/heads/main").split()[0]!=here:
        raise Stop("No se confirmó la revisión remota. Revisá GitHub antes de volver a intentar.")
    print("Shbila sincronizada y verificada en GitHub.")

def connect(owner,create):
    branch()
    clean()
    slug=destination(owner)
    if has_origin():
        raise Stop("Ya existe origin. Usá status.")
    if create:
        require_account(owner)
        print("Se creará el repositorio privado "+slug+" sin archivos.")
        consent("CREAR")
        run("gh","repo","create",slug,"--private",quiet=True)
    url=verify(owner)
    git("remote","add","origin",url)
    print("Origen privado configurado. No se subieron archivos todavía.")
    if create:
        upload()

def status():
    print("Shbila · carpeta",ROOT)
    print(git("status","--short","--branch"))
    print("Último commit",git("log","-1","--format=%h %s"))
    print("Origen configurado." if has_origin() else "Solo local. No hay sincronización remota.")
    for exe in ["git","gh","hermes","docker","n8n"]:
        print(exe,"en PATH" if shutil.which(exe) else "sin detectar en PATH")
    print("La presencia en PATH no confirma que el servicio esté funcionando.")

def main():
    parser=argparse.ArgumentParser(description="Shbila · sincronización técnica")
    sub=parser.add_subparsers(dest="cmd")
    for k in ["start","status","check","push"]:
        sub.add_parser(k)
    for k in ["publicar","conectar"]:
        sub.add_parser(k).add_argument("cuenta")
    sub.add_parser("save").add_argument("--push",action="store_true")
    a=parser.parse_args()
    if a.cmd=="start":
        branch()
        if has_origin():
            validate_remote()
            advance()
        else:
            print("Modo local. No se consultó otra máquina.")
        print((ROOT/"docs/ESTADO.md").read_text(encoding="utf8"))
    elif a.cmd=="check":
        branch()
        inspect_tree()
        review_pending()
        print("Controles de rutas y patrones aprobados. No reemplazan la revisión personal.")
    elif a.cmd=="save":
        save(a.push)
    elif a.cmd=="push":
        upload()
    elif a.cmd in ("conectar","publicar"):
        connect(a.cuenta,a.cmd=="publicar")
    else:
        status()

if __name__=="__main__":
    try:
        main()
    except (Stop,OSError,ValueError,EOFError,KeyboardInterrupt) as error:
        print("Shbila · detenido.",error,file=sys.stderr)
        sys.exit(1)

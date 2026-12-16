"""Relevamiento local sin leer archivos privados ni iniciar servicios."""
import os
from pathlib import Path
import platform
import shutil
import sys

def main():
    print("Shbila |",platform.system(),platform.machine(),"| Python",platform.python_version())
    print("Núcleos lógicos detectados:",os.cpu_count())
    print("Espacio libre en el volumen actual:",round(shutil.disk_usage(Path.cwd()).free/2**30,1),"GiB")
    if sys.platform=="linux":
        line=next((l for l in Path("/proc/meminfo").read_text().splitlines() if l.startswith("MemTotal:")),None)
        if line:
            print("RAM visible en Linux:",round(int(line.split()[1])/2**20,1),"GiB")
        print("Usuario sin privilegios de root:",os.geteuid()!=0)
    for tool in ["git","gh","hermes","codex","docker","n8n","node","markitdown","obsidian"]:
        print(tool,"en PATH" if shutil.which(tool) else "sin detectar en PATH")
    print("Configuración de la bóveda en esta sesión:",bool(os.getenv("SHBILA_VAULT")))
    print("Un programa de escritorio, un contenedor o WSL pueden estar fuera del PATH.")
    print("No se verificaron identidades, puertos ni servicios en ejecución.")

if __name__=="__main__":
    main()

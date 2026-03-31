"""
██████  ██    ██ ██ ██      ██████
██   ██ ██    ██ ██ ██      ██   ██
██████  ██    ██ ██ ██      ██   ██
██   ██ ██    ██ ██ ██      ██   ██
██████   ██████  ██ ███████ ██████

build_release.py — Compila PropHunter a .exe distribuible.

Pipeline:
  1. Build frontend Next.js → export estático
  2. Incrementa build number en .spec
  3. PyInstaller → .exe
  4. Rename al nombre público
"""

import os
import re
import shutil
import subprocess
import sys

# ================================================================
# Configuración
# ================================================================

APP_NAME       = "PropHunter"
PUBLIC_VERSION = "1.0"
EXE_NAME       = f"{APP_NAME}-v{PUBLIC_VERSION}"
WINDOW_TITLE   = f"{APP_NAME} v{PUBLIC_VERSION}"
SPEC_FILE      = "PropHunter.spec"


# ================================================================
# Utilidades
# ================================================================

def get_current_build(spec_content: str) -> tuple:
    """Obtiene el build number actual desde el spec."""
    pattern = rf"name=['\"]({re.escape(APP_NAME)}-v{re.escape(PUBLIC_VERSION)}\.(\\d+))['\"']"
    match = re.search(pattern, spec_content)
    if match:
        return match.group(1), int(match.group(2))
    return f"{PUBLIC_VERSION}.1", 1


def next_build(current_num: int) -> str:
    return f"{PUBLIC_VERSION}.{current_num + 1}"


# ================================================================
# Main Build Pipeline
# ================================================================

def main():
    print(f"\n🚀 Build System — {APP_NAME} v{PUBLIC_VERSION}")
    print(f"📦 EXE: {EXE_NAME}.exe")
    print(f"🪟 Título: {WINDOW_TITLE}")
    
    # ── 1. Build Frontend ──────────────────────────────────────
    frontend_dir = os.path.join(os.getcwd(), "frontend")
    out_dir = os.path.join(frontend_dir, "out")
    out_index = os.path.join(out_dir, "index.html")
    
    print(f"\n📦 Verificando frontend...")
    if not os.path.exists(out_index):
        print(f"🔨 Compilando frontend...")
        
        result = subprocess.run("npm run build", shell=True, cwd=frontend_dir)
        if result.returncode != 0:
            print("❌ Error en el build del frontend.")
            sys.exit(1)
        
        print(f"✅ Frontend compilado en: out/")
    else:
        print(f"✅ Frontend ya compilado. Saltando build.")
    
    # ── 2. Spec File ───────────────────────────────────────────
    if not os.path.exists(SPEC_FILE):
        print(f"\n🔨 Generando spec con PyInstaller...")
        subprocess.run(
            f"{sys.executable} -m PyInstaller app.py --name {APP_NAME}-v{PUBLIC_VERSION}.1 "
            f"--onefile --windowed --icon=app_icon.ico "
            f"--add-data \"frontend/out;frontend/out\" "
            f"--add-data \"modelos;modelos\" "
            f"--hidden-import=bottle "
            f"--hidden-import=engineio.async_drivers "
            f"--noconfirm",
            shell=True,
        )
        # Renombrar spec generado
        generated_spec = f"{APP_NAME}-v{PUBLIC_VERSION}.1.spec"
        if os.path.exists(generated_spec):
            os.rename(generated_spec, SPEC_FILE)
        print(f"✅ Spec generado: {SPEC_FILE}")
    
    # Leer y actualizar build number
    with open(SPEC_FILE, "r", encoding="utf-8") as f:
        content = f.read()
    
    current_full, current_num = get_current_build(content)
    next_full = next_build(current_num)
    new_name = f"{APP_NAME}-v{next_full}"
    
    print(f"\nℹ️  Build actual: v{current_full}")
    print(f"✨ Próximo build: v{next_full}")
    
    new_content = re.sub(
        r"name=['\"]" + re.escape(APP_NAME) + r"-v[\d\. A-Za-z]+['\"]",
        f"name='{new_name}'",
        content,
        count=1,
    )
    with open(SPEC_FILE, "w", encoding="utf-8") as f:
        f.write(new_content)
    
    # ── 3. PyInstaller ─────────────────────────────────────────
    os.environ["WINDOW_TITLE"] = WINDOW_TITLE
    
    dist_dir = os.path.join(os.getcwd(), "dist")
    os.makedirs(dist_dir, exist_ok=True)
    
    print(f"\n🔨 Construyendo ejecutable...")
    result = subprocess.run(
        f"{sys.executable} -m PyInstaller {SPEC_FILE} --clean --noconfirm --log-level WARN",
        shell=True,
    )
    if result.returncode != 0:
        print("❌ Error en PyInstaller.")
        sys.exit(1)
    
    # ── 4. Rename ──────────────────────────────────────────────
    internal_exe = os.path.join(dist_dir, f"{new_name}.exe")
    public_exe   = os.path.join(dist_dir, f"{EXE_NAME}.exe")
    
    if os.path.exists(internal_exe):
        if os.path.exists(public_exe):
            os.remove(public_exe)
        os.rename(internal_exe, public_exe)
        print(f"\n🎉 ¡ÉXITO!")
        print(f"📂 {public_exe}")
        print(f"💡 Build interno: {next_full}")
    else:
        print(f"\n❌ No se encontró: {internal_exe}")


if __name__ == "__main__":
    main()

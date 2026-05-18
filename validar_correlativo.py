from pathlib import Path
import re

# =========================================================
# ROOT
# =========================================================

BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent
)

RAW_DIR = (
    BASE_DIR / "RAW"
)

# =========================================================
# VALIDAR
# =========================================================

if not RAW_DIR.exists():

    print(
        "\nNo existe carpeta RAW."
    )

    exit()

# =========================================================
# EXTRAER CORRELATIVO
# =========================================================

def extraer_correlativo(
    nombre
):

    match = re.match(
        r"^(\d{3})-",
        nombre
    )

    if not match:

        return None

    return int(
        match.group(1)
    )

# =========================================================
# EXTRAER ORDEN GOPRO
# =========================================================

def extraer_orden_gopro(
    nombre
):

    match = re.search(
        r"GH(\d{2})(\d{4})",
        nombre
    )

    if not match:

        return None

    segmento = int(
        match.group(1)
    )

    clip = int(
        match.group(2)
    )

    return (
        clip,
        segmento
    )

# =========================================================
# VALIDAR PROYECTO
# =========================================================

def proyecto_tiene_error(
    carpeta
):

    grupos = set()

    patron = re.compile(
        r"^(\d{3}-GH\d+)"
    )

    # =============================================
    # DETECTAR GRUPOS
    # =============================================

    for archivo in carpeta.iterdir():

        if not archivo.is_file():

            continue

        if (
            archivo.suffix.lower()
            not in [
                ".mp4",
                ".lrv",
                ".thm",
                ".wav",
                ".jpg"
            ]
        ):

            continue

        match = patron.match(
            archivo.stem
        )

        if not match:

            continue

        grupos.add(
            match.group(1)
        )

    if not grupos:

        return False

    # =============================================
    # ORDEN ACTUAL
    # =============================================

    grupos_actuales = sorted(
        grupos,
        key=lambda x:
        extraer_correlativo(x)
    )

    # =============================================
    # ORDEN GOPRO ESPERADO
    # =============================================

    grupos_correctos = sorted(
        grupos,
        key=lambda x:
        extraer_orden_gopro(x)
    )

    # =============================================
    # COMPARAR
    # =============================================

    return (
        grupos_actuales
        !=
        grupos_correctos
    )

# =========================================================
# ANALIZAR PROYECTOS
# =========================================================

proyectos_con_error = []

proyectos_ok = []

print(
    "\nAnalizando proyectos...\n"
)

for carpeta in sorted(
    RAW_DIR.iterdir()
):

    if not carpeta.is_dir():

        continue

    tiene_error = (
        proyecto_tiene_error(
            carpeta
        )
    )

    if tiene_error:

        proyectos_con_error.append(
            carpeta.name
        )

    else:

        proyectos_ok.append(
            carpeta.name
        )

# =========================================================
# RESULTADOS
# =========================================================

print(
    "\n"
    + "=" * 60
)

print(
    "PROYECTOS CORRECTOS"
)

print(
    "=" * 60
)

if proyectos_ok:

    for proyecto in proyectos_ok:

        print(
            f"[OK] {proyecto}"
        )

else:

    print(
        "Sin resultados."
    )

# =========================================================
# PROYECTOS CON ERROR
# =========================================================

print(
    "\n"
    + "=" * 60
)

print(
    "PROYECTOS QUE NECESITAN CORRECCIÓN"
)

print(
    "=" * 60
)

if proyectos_con_error:

    for proyecto in proyectos_con_error:

        print(
            f"[ERROR] {proyecto}"
        )

else:

    print(
        "Todos los proyectos están correctos."
    )

# =========================================================
# FINAL
# =========================================================

print(
    "\nProceso finalizado."
)
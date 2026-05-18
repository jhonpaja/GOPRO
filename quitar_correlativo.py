from pathlib import Path
import re

# =========================================================
# ROOT
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "RAW"

# =========================================================
# LISTAR CARPETAS
# =========================================================

carpetas = [

    carpeta

    for carpeta in RAW_DIR.iterdir()

    if carpeta.is_dir()
]

# =========================================================
# VALIDAR
# =========================================================

if not carpetas:

    print(
        "\nNo se encontraron carpetas."
    )

    exit()

# =========================================================
# MOSTRAR OPCIONES
# =========================================================

print(
    "\nCarpetas disponibles:\n"
)

for i, carpeta in enumerate(
    carpetas,
    start=1
):

    print(
        f"{i}. {carpeta.name}"
    )

# =========================================================
# SELECCIONAR
# =========================================================

while True:

    try:

        opcion = int(

            input(
                "\nSeleccione carpeta: "
            )
        )

        if (
            1 <= opcion <= len(carpetas)
        ):

            carpeta_seleccionada = (
                carpetas[
                    opcion - 1
                ]
            )

            break

    except:

        pass

    print(
        "Opción inválida."
    )

# =========================================================
# PATRÓN
# =========================================================

patron = re.compile(
    r"^\d{3}-(.+)$"
)

# =========================================================
# PROCESAR
# =========================================================

print(
    f"\nProcesando:\n"
    f"{carpeta_seleccionada.name}\n"
)

total = 0

for archivo in carpeta_seleccionada.iterdir():

    if not archivo.is_file():

        continue

    match = patron.match(
        archivo.name
    )

    if not match:

        continue

    nuevo_nombre = (
        match.group(1)
    )

    nueva_ruta = (
        archivo.parent
        / nuevo_nombre
    )

    print(
        f"{archivo.name} "
        f"--> "
        f"{nuevo_nombre}"
    )

    archivo.rename(
        nueva_ruta
    )

    total += 1

# =========================================================
# FINAL
# =========================================================

print(
    f"\nArchivos modificados: "
    f"{total}"
)

print(
    "\nProceso finalizado."
)
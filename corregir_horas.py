from pathlib import Path

from datetime import (
    datetime,
    timedelta
)

import subprocess
import re

import win32file
import win32con
import pywintypes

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
# LISTAR CARPETAS
# =========================================================

carpetas = [

    carpeta

    for carpeta in RAW_DIR.iterdir()

    if carpeta.is_dir()
]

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

        return 999999

    return int(
        match.group(1)
    )

# =========================================================
# AGRUPAR ARCHIVOS GOPRO
# =========================================================

grupos = {}

patron = re.compile(
    r"^(\d{3}-GH\d+)"
)

for archivo in carpeta_seleccionada.iterdir():

    if not archivo.is_file():

        continue

    match = patron.match(
        archivo.stem
    )

    if not match:

        continue

    grupo = match.group(1)

    if grupo not in grupos:

        grupos[grupo] = []

    grupos[grupo].append(
        archivo
    )

# =========================================================
# ORDENAR GRUPOS
# =========================================================

grupos_ordenados = sorted(

    grupos.keys(),

    key=lambda x:
    extraer_correlativo(x)
)

# =========================================================
# OBTENER PRIMER MP4
# =========================================================

primer_mp4 = None

for grupo in grupos_ordenados:

    archivos = grupos[grupo]

    for archivo in archivos:

        if (
            archivo.suffix.lower()
            == ".mp4"
        ):

            primer_mp4 = archivo
            break

    if primer_mp4:

        break

if not primer_mp4:

    print(
        "\nNo se encontraron videos."
    )

    exit()

# =========================================================
# LEER FECHA EXISTENTE
# =========================================================

handle = win32file.CreateFile(

    str(primer_mp4),

    win32con.GENERIC_READ,

    win32con.FILE_SHARE_READ
    |
    win32con.FILE_SHARE_WRITE
    |
    win32con.FILE_SHARE_DELETE,

    None,

    win32con.OPEN_EXISTING,

    0,

    None
)

creation_time, _, _ = (
    win32file.GetFileTime(
        handle
    )
)

handle.close()

fecha_existente = datetime.fromtimestamp(
    creation_time.timestamp()
)

# =========================================================
# MOSTRAR FECHA EXISTENTE
# =========================================================

print(
    "\nFecha detectada:\n"
)

print(
    fecha_existente.strftime(
        "%Y-%m-%d"
    )
)

print(
    "\nNueva fecha "
    "(YYYY-MM-DD)"
)

print(
    "ENTER para conservar."
)

fecha_input = input(
    "\nFecha: "
).strip()

if fecha_input == "":

    fecha_base = fecha_existente

else:

    fecha_base = datetime.strptime(
        fecha_input,
        "%Y-%m-%d"
    )

# =========================================================
# MOSTRAR HORA EXISTENTE
# =========================================================

print(
    "\nHora detectada:\n"
)

print(
    fecha_existente.strftime(
        "%H:%M"
    )
)

print(
    "\nNueva hora "
    "(HH:MM)"
)

print(
    "ENTER para conservar."
)

hora_input = input(
    "\nHora: "
).strip()

if hora_input == "":

    hora_base = fecha_existente

else:

    hora_base = datetime.strptime(
        hora_input,
        "%H:%M"
    )

# =========================================================
# FECHA/HORA INICIAL
# =========================================================

fecha_actual = datetime(

    year=fecha_base.year,
    month=fecha_base.month,
    day=fecha_base.day,

    hour=hora_base.hour,
    minute=hora_base.minute,
    second=0
)

# =========================================================
# OBTENER DURACIÓN REAL VIDEO
# =========================================================

def obtener_duracion_video(
    ruta_video
):

    comando = [

        "ffprobe",

        "-v",
        "error",

        "-show_entries",
        "format=duration",

        "-of",
        "default=noprint_wrappers=1:nokey=1",

        str(ruta_video)
    ]

    resultado = subprocess.run(

        comando,

        stdout=subprocess.PIPE,

        stderr=subprocess.PIPE,

        text=True
    )

    try:

        segundos = float(
            resultado.stdout.strip()
        )

    except:

        segundos = 600

    return timedelta(
        seconds=segundos
    )

# =========================================================
# PROCESAR
# =========================================================

print(
    f"\nProcesando:\n"
    f"{carpeta_seleccionada.name}\n"
)

for grupo in grupos_ordenados:

    archivos = grupos[grupo]

    # =============================================
    # BUSCAR MP4
    # =============================================

    mp4 = None

    for archivo in archivos:

        if (
            archivo.suffix.lower()
            == ".mp4"
        ):

            mp4 = archivo
            break

    if not mp4:

        continue

    # =============================================
    # DURACIÓN REAL
    # =============================================

    duracion = obtener_duracion_video(
        mp4
    )

    print(
        f"\n{grupo}"
    )

    print(
        f"Inicio: "
        f"{fecha_actual.strftime('%Y-%m-%d %H:%M:%S')}"
    )

    print(
        f"Duración: "
        f"{duracion}"
    )

    # =============================================
    # APLICAR A TODO EL GRUPO
    # =============================================

    for archivo in archivos:

        handle_read = win32file.CreateFile(

            str(archivo),

            win32con.GENERIC_READ,

            win32con.FILE_SHARE_READ
            |
            win32con.FILE_SHARE_WRITE
            |
            win32con.FILE_SHARE_DELETE,

            None,

            win32con.OPEN_EXISTING,

            0,

            None
        )

        creation_time, access_time, modified_time = (
            win32file.GetFileTime(
                handle_read
            )
        )

        handle_read.close()

        fecha_anterior = datetime.fromtimestamp(
            creation_time.timestamp()
        )

        modified_actual = datetime.fromtimestamp(
            modified_time.timestamp()
        )

        nueva_creation = pywintypes.Time(
            fecha_actual
        )

        if fecha_actual > modified_actual:

            nueva_modified = pywintypes.Time(
                fecha_actual
            )

        else:

            nueva_modified = modified_time

        handle_write = win32file.CreateFile(

            str(archivo),

            win32con.GENERIC_WRITE,

            win32con.FILE_SHARE_READ
            |
            win32con.FILE_SHARE_WRITE
            |
            win32con.FILE_SHARE_DELETE,

            None,

            win32con.OPEN_EXISTING,

            0,

            None
        )

        win32file.SetFileTime(

            handle_write,

            nueva_creation,
            access_time,
            nueva_modified
        )

        handle_write.close()

        print(

            f"{archivo.name}\n"

            f"ANTES: "
            f"{fecha_anterior.strftime('%Y-%m-%d %H:%M:%S')}\n"

            f"AHORA: "
            f"{fecha_actual.strftime('%Y-%m-%d %H:%M:%S')}\n"
        )

    # =============================================
    # SIGUIENTE GRUPO
    # =============================================

    fecha_actual += duracion

# =========================================================
# FINAL
# =========================================================

print(
    "\nProceso finalizado."
)
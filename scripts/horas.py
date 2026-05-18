import re
import subprocess

import win32file
import win32con
import pywintypes

from datetime import (
    datetime,
    timedelta
)

from scripts.logger import (
    logger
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

        return (
            999999,
            999999
        )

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
# OBTENER DURACIÓN REAL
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

    segundos = float(
        resultado.stdout.strip()
    )

    return timedelta(
        seconds=segundos
    )

# =========================================================
# OBTENER PRIMERA HORA
# =========================================================

def obtener_primera_hora(
    ruta
):

    videos = [

        archivo

        for archivo in ruta.iterdir()

        if (
            archivo.is_file()
            and
            archivo.suffix.lower() == ".mp4"
        )
    ]

    if not videos:

        return None

    videos = sorted(

        videos,

        key=lambda x:
        extraer_orden_gopro(
            x.stem
        )
    )

    primer_video = videos[0]

    handle = win32file.CreateFile(

        str(primer_video),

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

    fecha = datetime.fromtimestamp(
        creation_time.timestamp()
    )

    logger.info(

        f"[DATA] Primera hora detectada: "
        f"{fecha.strftime('%H:%M')}"
    )

    return fecha

# =========================================================
# PEDIR HORA
# =========================================================

def pedir_hora(
    fecha_detectada
):

    if not fecha_detectada:

        return None

    print(
        "\nPrimera hora detectada:\n"
    )

    print(
        fecha_detectada.strftime(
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

    valor = input(
        "\nHora: "
    ).strip()

    if valor == "":

        logger.info(
            "Se conservaron horas."
        )

        return None

    try:

        hora = datetime.strptime(
            valor,
            "%H:%M"
        )

        logger.info(
            f"Nueva hora: {valor}"
        )

        return hora

    except:

        logger.error(
            "Formato inválido."
        )

        return None

# =========================================================
# CONSTRUIR TIMELINE
# =========================================================

def construir_timeline_real(
    grupos,
    fecha_inicio
):

    timeline = {}

    grupos_ordenados = sorted(

        grupos.keys(),

        key=lambda x:
        extraer_orden_gopro(
            x
        )
    )

    fecha_actual = fecha_inicio

    for grupo in grupos_ordenados:

        archivos = grupos[grupo]

        mp4 = None

        for item in archivos:

            archivo = item["archivo"]

            if (
                archivo.suffix.lower()
                == ".mp4"
            ):

                mp4 = archivo
                break

        if not mp4:

            continue

        timeline[
            grupo
        ] = fecha_actual

        try:

            duracion = (
                obtener_duracion_video(
                    mp4
                )
            )

        except:

            logger.warning(

                f"No se pudo leer duración: "
                f"{mp4.name}"
            )

            duracion = timedelta(
                minutes=10
            )

        logger.info(

            f"[DATA] TIMELINE: "
            f"{grupo} -> "
            f"{fecha_actual.strftime('%H:%M:%S')} "
            f"| duración "
            f"{duracion}"
        )

        fecha_actual += duracion

    return timeline

# =========================================================
# APLICAR TIMELINE
# =========================================================

def aplicar_timeline(
    grupos,
    timeline
):

    total = 0

    for grupo, archivos in grupos.items():

        if grupo not in timeline:

            continue

        fecha_nueva = (
            timeline[grupo]
        )

        for item in archivos:

            archivo = item["archivo"]

            handle_lectura = win32file.CreateFile(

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
                    handle_lectura
                )
            )

            handle_lectura.close()

            fecha_actual = datetime.fromtimestamp(
                creation_time.timestamp()
            )

            nueva_creation = pywintypes.Time(
                fecha_nueva
            )

            modified_actual = datetime.fromtimestamp(
                modified_time.timestamp()
            )

            if fecha_nueva > modified_actual:

                nueva_modified = pywintypes.Time(
                    fecha_nueva
                )

            else:

                nueva_modified = modified_time

            handle = win32file.CreateFile(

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

                handle,

                nueva_creation,
                access_time,
                nueva_modified
            )

            handle.close()

            logger.info(

                f"[DATA] TIME UPDATED: "
                f"{archivo.name} | "
                f"{fecha_actual.strftime('%H:%M:%S')} "
                f"---> "
                f"{fecha_nueva.strftime('%H:%M:%S')}"
            )

            total += 1

    logger.info(

        f"[DATA] Horas modificadas: "
        f"{total}"
    )

    return total
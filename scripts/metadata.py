import json

import win32file
import win32con
import pywintypes

from datetime import datetime

from scripts.logger import (
    logger
)

# =========================================================
# ARCHIVO METADATA
# =========================================================

METADATA_FILE = "_metadata.json"

# =========================================================
# EXTENSIONES VIDEO
# =========================================================

EXTENSIONES_VIDEO = [

    ".mp4"
]

# =========================================================
# OBTENER PRIMER VIDEO
# =========================================================

def obtener_primer_video(
    ruta_proyecto
):

    videos = sorted([

        archivo

        for archivo in ruta_proyecto.iterdir()

        if (
            archivo.is_file()
            and
            archivo.suffix.lower()
            in
            EXTENSIONES_VIDEO
        )
    ])

    if not videos:

        return None

    return videos[0]

# =========================================================
# OBTENER FECHA GRABACIÓN
# =========================================================

def obtener_fecha_grabacion(
    ruta_proyecto
):

    primer_video = obtener_primer_video(
        ruta_proyecto
    )

    if not primer_video:

        return None

    fecha_creacion = datetime.fromtimestamp(

        primer_video.stat().st_ctime
    )

    return fecha_creacion.strftime(
        "%Y-%m-%d"
    )

# =========================================================
# OBTENER HORA GRABACIÓN
# =========================================================

def obtener_hora_grabacion(
    ruta_proyecto
):

    primer_video = obtener_primer_video(
        ruta_proyecto
    )

    if not primer_video:

        return None

    fecha_creacion = datetime.fromtimestamp(

        primer_video.stat().st_ctime
    )

    return fecha_creacion.strftime(
        "%H:%M:%S"
    )

# =========================================================
# OBTENER DESTINO DESDE NOMBRE
# =========================================================

def obtener_destino_desde_nombre(
    nombre_proyecto
):

    partes = [

        parte.strip()

        for parte in nombre_proyecto.split(" - ")
    ]

    if len(partes) >= 3:

        return partes[2].upper()

    return None

# =========================================================
# ACTUALIZAR FECHA CREACIÓN CARPETA
# =========================================================

def actualizar_fecha_carpeta(
    ruta_proyecto,
    fecha_grabacion,
    hora_grabacion
):

    if not fecha_grabacion:

        return

    try:

        fecha_dt = datetime.strptime(
            fecha_grabacion,
            "%Y-%m-%d"
        )

        if hora_grabacion:

            hora_dt = datetime.strptime(
                hora_grabacion,
                "%H:%M:%S"
            )

            fecha_dt = fecha_dt.replace(

                hour=hora_dt.hour,
                minute=hora_dt.minute,
                second=hora_dt.second
            )

        else:

            fecha_dt = fecha_dt.replace(

                hour=12,
                minute=0,
                second=0
            )

        handle = win32file.CreateFile(

            str(ruta_proyecto),

            win32con.GENERIC_WRITE,

            win32con.FILE_SHARE_READ
            |
            win32con.FILE_SHARE_WRITE
            |
            win32con.FILE_SHARE_DELETE,

            None,

            win32con.OPEN_EXISTING,

            win32con.FILE_FLAG_BACKUP_SEMANTICS,

            None
        )

        nueva_fecha = pywintypes.Time(
            fecha_dt
        )

        win32file.SetFileTime(

            handle,

            nueva_fecha,
            None,
            None
        )

        handle.close()

        logger.info(

            f"[DATA] Fecha carpeta sincronizada: "
            f"{ruta_proyecto.name} -> "
            f"{fecha_dt.strftime('%Y-%m-%d %H:%M:%S')}"
        )

    except Exception as e:

        logger.error(

            f"ERROR actualizando fecha carpeta "
            f"{ruta_proyecto.name}: {e}"
        )

# =========================================================
# CREAR METADATA BASE
# =========================================================

def crear_metadata_base(
    ruta_proyecto
):

    metadata_path = (
        ruta_proyecto
        / METADATA_FILE
    )

    if metadata_path.exists():

        return

    fecha_grabacion = (
        obtener_fecha_grabacion(
            ruta_proyecto
        )
    )

    hora_grabacion = (
        obtener_hora_grabacion(
            ruta_proyecto
        )
    )

    destino_detectado = (

        obtener_destino_desde_nombre(
            ruta_proyecto.name
        )
    )

    metadata = {

        "nombre_proyecto":
            ruta_proyecto.name,

        "fecha_grabacion":
            fecha_grabacion,

        "hora_grabacion":
            hora_grabacion,

        "destino":
            destino_detectado,

        "archivos_renombrados":
            False,

        "fecha_creacion_actualizada":
            False,

        "fecha_modificacion_actualizada":
            False,

        "ultima_ejecucion":
            None,

        "ultimo_estado":
            None,

        "total_archivos":
            0,

        "total_videos":
            0,

        "total_fotos":
            0
    }

    with open(

        metadata_path,

        "w",

        encoding="utf-8"

    ) as archivo:

        json.dump(

            metadata,

            archivo,

            indent=4,

            ensure_ascii=False
        )

    logger.info(
        "_metadata.json creado."
    )

# =========================================================
# LEER METADATA
# =========================================================

def leer_metadata(
    ruta_proyecto
):

    metadata_path = (
        ruta_proyecto
        / METADATA_FILE
    )

    if not metadata_path.exists():

        crear_metadata_base(
            ruta_proyecto
        )

    with open(

        metadata_path,

        "r",

        encoding="utf-8"

    ) as archivo:

        return json.load(
            archivo
        )

# =========================================================
# GUARDAR METADATA
# =========================================================

def guardar_metadata(
    ruta_proyecto,
    metadata
):

    metadata_path = (
        ruta_proyecto
        / METADATA_FILE
    )

    with open(

        metadata_path,

        "w",

        encoding="utf-8"

    ) as archivo:

        json.dump(

            metadata,

            archivo,

            indent=4,

            ensure_ascii=False
        )

# =========================================================
# SINCRONIZAR NOMBRE PROYECTO
# =========================================================

def sincronizar_nombre_proyecto(
    ruta_proyecto
):

    metadata_path = (
        ruta_proyecto
        / METADATA_FILE
    )

    if not metadata_path.exists():

        return

    metadata = leer_metadata(
        ruta_proyecto
    )

    nombre_actual = (
        ruta_proyecto.name
    )

    hubo_cambios = False

    # =============================================
    # SINCRONIZAR NOMBRE
    # =============================================

    if (

        metadata.get(
            "nombre_proyecto"
        )

        !=

        nombre_actual
    ):

        metadata[
            "nombre_proyecto"
        ] = nombre_actual

        hubo_cambios = True

    # =============================================
    # AUTOCOMPLETAR DESTINO
    # =============================================

    destino_actual = metadata.get(
        "destino"
    )

    if not destino_actual:

        destino_detectado = (

            obtener_destino_desde_nombre(
                nombre_actual
            )
        )

        if destino_detectado:

            metadata[
                "destino"
            ] = destino_detectado

            hubo_cambios = True

    # =============================================
    # AUTOCOMPLETAR HORA
    # =============================================

    hora_actual = metadata.get(
        "hora_grabacion"
    )

    if not hora_actual:

        nueva_hora = (
            obtener_hora_grabacion(
                ruta_proyecto
            )
        )

        if nueva_hora:

            metadata[
                "hora_grabacion"
            ] = nueva_hora

            hubo_cambios = True

            logger.info(

                f"[DATA] Hora grabación sincronizada: "
                f"{nueva_hora}"
            )

    # =============================================
    # AUTOCOMPLETAR FECHA
    # =============================================

    fecha_actual = metadata.get(
        "fecha_grabacion"
    )

    if not fecha_actual:

        nueva_fecha = (
            obtener_fecha_grabacion(
                ruta_proyecto
            )
        )

        if nueva_fecha:

            metadata[
                "fecha_grabacion"
            ] = nueva_fecha

            hubo_cambios = True

            logger.info(

                f"[DATA] Fecha grabación sincronizada: "
                f"{nueva_fecha}"
            )

    # =============================================
    # SINCRONIZAR FECHA CARPETA
    # =============================================

    actualizar_fecha_carpeta(

        ruta_proyecto,

        metadata.get(
            "fecha_grabacion"
        ),

        metadata.get(
            "hora_grabacion"
        )
    )

    # =============================================
    # GUARDAR
    # =============================================

    if hubo_cambios:

        guardar_metadata(

            ruta_proyecto,

            metadata
        )

        logger.info(

            f"[DATA] "
            f"Metadata sincronizada: "
            f"{nombre_actual}"
        )

# =========================================================
# MOSTRAR RESUMEN
# =========================================================

def mostrar_resumen_metadata(
    ruta_proyecto
):

    metadata = leer_metadata(
        ruta_proyecto
    )

    print("\n")

    print("=" * 50)

    print(
        f"Proyecto: "
        f"{metadata['nombre_proyecto']}"
    )

    print(
        f"Fecha grabación: "
        f"{metadata['fecha_grabacion']}"
    )

    print(
        f"Hora grabación: "
        f"{metadata.get('hora_grabacion')}"
    )

    print(
        f"Destino: "
        f"{metadata['destino']}"
    )

    print(
        f"Renombrado: "
        f"{metadata['archivos_renombrados']}"
    )

    print(
        f"Fecha creación: "
        f"{metadata['fecha_creacion_actualizada']}"
    )

    print(
        f"Fecha modificación: "
        f"{metadata['fecha_modificacion_actualizada']}"
    )

    print(
        f"Última ejecución: "
        f"{metadata['ultima_ejecucion']}"
    )

    print(
        f"Último estado: "
        f"{metadata['ultimo_estado']}"
    )

    print("=" * 50)

# =========================================================
# ACTUALIZAR METADATA FINAL
# =========================================================

def actualizar_metadata_final(

    ruta_proyecto,

    total_archivos,

    total_videos,

    total_fotos,

    hubo_renombrado,

    hubo_cambio_fecha,

    hubo_cambio_modified,

    estado
):

    metadata = leer_metadata(
        ruta_proyecto
    )

    metadata[
        "fecha_grabacion"
    ] = obtener_fecha_grabacion(
        ruta_proyecto
    )

    metadata[
        "hora_grabacion"
    ] = obtener_hora_grabacion(
        ruta_proyecto
    )

    metadata[
        "nombre_proyecto"
    ] = ruta_proyecto.name

    metadata[
        "ultima_ejecucion"
    ] = datetime.now().strftime(

        "%Y-%m-%d %H:%M:%S"
    )

    metadata[
        "ultimo_estado"
    ] = estado

    metadata[
        "total_archivos"
    ] = total_archivos

    metadata[
        "total_videos"
    ] = total_videos

    metadata[
        "total_fotos"
    ] = total_fotos

    if hubo_renombrado:

        metadata[
            "archivos_renombrados"
        ] = True

    if hubo_cambio_fecha:

        metadata[
            "fecha_creacion_actualizada"
        ] = True

    if hubo_cambio_modified:

        metadata[
            "fecha_modificacion_actualizada"
        ] = True

    guardar_metadata(

        ruta_proyecto,

        metadata
    )

    logger.info(
        "_metadata.json actualizado."
    )
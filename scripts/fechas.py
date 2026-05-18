import win32file
import win32con
import pywintypes

from datetime import datetime

from scripts.logger import (
    logger,
    obtener_ultimos_cambios
)

# =========================================================
# OBTENER FECHAS DETECTADAS
# =========================================================

def obtener_fechas_detectadas(ruta):

    fechas = set()

    for archivo in ruta.iterdir():

        if (
            archivo.is_file()
            and
            archivo.suffix.lower() == ".mp4"
        ):

            try:

                handle = win32file.CreateFile(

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

                creation_time, _, _ = (
                    win32file.GetFileTime(
                        handle
                    )
                )

                handle.close()

                fecha = datetime.fromtimestamp(
                    creation_time.timestamp()
                )

                fechas.add(
                    fecha.strftime(
                        "%Y-%m-%d"
                    )
                )

            except Exception as e:

                logger.error(

                    f"ERROR leyendo fecha: "
                    f"{archivo.name} -> {e}"
                )

    fechas_ordenadas = sorted(
        fechas
    )

    logger.info(

        f"[DATA] Fechas detectadas: "
        f"{len(fechas_ordenadas)}"
    )

    return fechas_ordenadas

# =========================================================
# PEDIR FECHA
# =========================================================

def pedir_fecha(fechas_detectadas):

    print(
        "\nÚltimos cambios detectados:\n"
    )

    cambios = (
        obtener_ultimos_cambios()
    )

    if cambios:

        for cambio in cambios:

            print(cambio)

    print(
        "\nFechas detectadas:\n"
    )

    if fechas_detectadas:

        for fecha in fechas_detectadas:

            print(f"- {fecha}")

    else:

        print(
            "No se detectaron fechas."
        )

    print(
        "\nNueva fecha "
        "(YYYY-MM-DD)"
    )

    print(
        "ENTER para conservar."
    )

    valor = input(
        "\nFecha: "
    ).strip()

    if valor == "":

        logger.info(
            "Se conservaron fechas."
        )

        return None

    try:

        fecha = datetime.strptime(
            valor,
            "%Y-%m-%d"
        )

        logger.info(
            f"Nueva fecha: {valor}"
        )

        return fecha

    except:

        logger.error(
            "Formato de fecha inválido."
        )

        return None

# =========================================================
# CAMBIAR SOLO FECHA
# =========================================================

def cambiar_solo_fecha(
    ruta_archivo,
    nueva_fecha
):

    handle_lectura = win32file.CreateFile(

        str(ruta_archivo),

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

    modified_actual = datetime.fromtimestamp(
        modified_time.timestamp()
    )

    fecha_nueva = datetime(

        year=nueva_fecha.year,
        month=nueva_fecha.month,
        day=nueva_fecha.day,

        hour=fecha_actual.hour,
        minute=fecha_actual.minute,
        second=fecha_actual.second
    )

    if fecha_actual.date() == fecha_nueva.date():

        return False

    nueva_creation = pywintypes.Time(
        fecha_nueva
    )

    modified_actualizado = False

    if fecha_nueva > modified_actual:

        nueva_modified = pywintypes.Time(
            fecha_nueva
        )

        modified_actualizado = True

    else:

        nueva_modified = modified_time

    handle = win32file.CreateFile(

        str(ruta_archivo),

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

        f"[DATA] DATE UPDATED: "
        f"{ruta_archivo.name} | "
        f"{fecha_actual.strftime('%Y-%m-%d')} "
        f"---> "
        f"{fecha_nueva.strftime('%Y-%m-%d')}"
    )

    if modified_actualizado:

        logger.info(

            f"[DATA] MODIFIED UPDATED: "
            f"{ruta_archivo.name} | "
            f"{modified_actual.strftime('%Y-%m-%d %H:%M:%S')} "
            f"---> "
            f"{fecha_nueva.strftime('%Y-%m-%d %H:%M:%S')}"
        )

    return True
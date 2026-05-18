import logging

from datetime import datetime

import scripts.configuracion as config

from scripts.proyectos import (
    seleccionar_proyecto
)

from scripts.logger import (
    logger,
    configurar_logger,
    iniciar_sesion,
    finalizar_sesion
)

from scripts.metadata import (

    crear_metadata_base,

    mostrar_resumen_metadata,

    actualizar_metadata_final
)

from scripts.fechas import (
    obtener_fechas_detectadas,
    pedir_fecha,
    cambiar_solo_fecha
)

from scripts.horas import (

    obtener_primera_hora,

    pedir_hora,

    construir_timeline_real,

    aplicar_timeline
)

from scripts.escaneo import (
    escanear_archivos,
    ordenar_grupos
)

from scripts.renombrado import (
    generar_nuevos_nombres,
    renombrar_archivos
)

# =========================================================
# CONFIG
# =========================================================

RENOMBRAR_ARCHIVOS = True

# =========================================================
# MAIN
# =========================================================

def main():

    # =============================================
    # SELECCIONAR PROYECTO
    # =============================================

    proyecto = seleccionar_proyecto()

    if not proyecto:

        return

    # =============================================
    # CONFIGURAR PROYECTO
    # =============================================

    config.configurar_proyecto(
        proyecto
    )

    # =============================================
    # CONFIGURAR LOGGER
    # =============================================

    configurar_logger()

    # =============================================
    # METADATA
    # =============================================

    crear_metadata_base(
        proyecto
    )

    mostrar_resumen_metadata(
        proyecto
    )

    # =============================================
    # LOGGER
    # =============================================

    iniciar_sesion()

    # =============================================
    # ESTADOS
    # =============================================

    hubo_renombrado = False

    hubo_cambio_fecha = False

    hubo_cambio_modified = False

    estado_final = "OK"

    total_archivos = 0
    total_videos = 0
    total_fotos = 0

    try:

        logger.info(
            f"Proyecto seleccionado: "
            f"{proyecto.name}"
        )

        logger.info(
            "Inicio de procesamiento."
        )

        logger.warning(
            "RENOMBRADO REAL ACTIVADO"
        )

        # =============================================
        # FECHAS
        # =============================================

        fechas_detectadas = (
            obtener_fechas_detectadas(
                config.ROOT
            )
        )

        fecha_deseada = pedir_fecha(
            fechas_detectadas
        )

        # =============================================
        # ESCANEO
        # =============================================

        (
            grupos,
            contador,
            todos_los_archivos

        ) = escanear_archivos(
            config.ROOT
        )

        total_archivos = len(
            todos_los_archivos
        )

        total_videos = len([

            a for a in todos_los_archivos

            if a.suffix.lower() == ".mp4"
        ])

        total_fotos = len([

            a for a in todos_los_archivos

            if a.suffix.lower() == ".jpg"
        ])

        # =============================================
        # ORDENAR
        # =============================================

        grupos_ordenados = (
            ordenar_grupos(grupos)
        )

        # =============================================
        # GENERAR CAMBIOS
        # =============================================

        cambios = generar_nuevos_nombres(
            grupos_ordenados
        )

        # =============================================
        # FECHAS
        # =============================================

        if fecha_deseada:

            logger.info(
                "Actualizando fechas..."
            )

            total_fechas = 0

            for archivo in todos_los_archivos:

                modificado = cambiar_solo_fecha(

                    archivo,

                    fecha_deseada
                )

                if modificado:

                    total_fechas += 1

                    hubo_cambio_fecha = True

            logger.info(

                f"[DATA] Fechas modificadas: "
                f"{total_fechas}"
            )

        else:

            logger.info(
                "[DATA] Fechas modificadas: NO"
            )

        # =============================================
        # HORAS
        # =============================================

        fecha_hora_detectada = (
            obtener_primera_hora(
                config.ROOT
            )
        )

        nueva_hora = pedir_hora(
            fecha_hora_detectada
        )

        if nueva_hora:

            fecha_inicio = datetime(

                year=fecha_hora_detectada.year,
                month=fecha_hora_detectada.month,
                day=fecha_hora_detectada.day,

                hour=nueva_hora.hour,
                minute=nueva_hora.minute,
                second=0
            )

            logger.info(
                "Reconstruyendo timeline real..."
            )

            timeline = construir_timeline_real(

                grupos,

                fecha_inicio
            )

            aplicar_timeline(

                grupos,

                timeline
            )

            hubo_cambio_modified = True

        else:

            logger.info(
                "[DATA] Horas modificadas: NO"
            )

        # =============================================
        # RENOMBRAR
        # =============================================

        if RENOMBRAR_ARCHIVOS:

            renombrar_archivos(
                cambios
            )

            hubo_renombrado = True

            logger.info(
                "[DATA] Archivos renombrados: SI"
            )

        else:

            logger.info(
                "[DATA] Archivos renombrados: NO"
            )

        logger.info(
            "Proceso finalizado."
        )

    # =============================================
    # CTRL + C
    # =============================================

    except KeyboardInterrupt:

        estado_final = "INTERRUMPIDO"

        print(
            "\n\nProceso cancelado por usuario."
        )

        logger.warning(
            "PROCESO FINALIZADO POR EL USUARIO (CTRL + C)."
        )

    # =============================================
    # ERROR
    # =============================================

    except Exception as e:

        estado_final = "ERROR"

        logger.exception(
            f"ERROR NO CONTROLADO: {e}"
        )

    # =============================================
    # FINAL
    # =============================================

    finally:

        actualizar_metadata_final(

            ruta_proyecto=proyecto,

            total_archivos=total_archivos,

            total_videos=total_videos,

            total_fotos=total_fotos,

            hubo_renombrado=hubo_renombrado,

            hubo_cambio_fecha=hubo_cambio_fecha,

            hubo_cambio_modified=hubo_cambio_modified,

            estado=estado_final
        )

        finalizar_sesion()

# =========================================================
# EJECUCIÓN
# =========================================================

if __name__ == "__main__":

    main()
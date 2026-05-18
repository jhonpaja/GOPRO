import os

from scripts.logger import (
    logger
)

# =========================================================
# GENERAR NUEVOS NOMBRES
# =========================================================

def generar_nuevos_nombres(
    grupos_ordenados
):

    cambios = []

    contador = 1

    logger.info(
        "Generando nuevos nombres..."
    )

    for grupo_id, archivos in grupos_ordenados:

        archivos_ordenados = sorted(
            archivos,
            key=lambda x: x["stem_original"]
        )

        for item in archivos_ordenados:

            # =====================================
            # OMITIR YA RENOMBRADOS
            # =====================================

            if item["ya_renombrado"]:

                logger.info(

                    f"[DATA] SKIPPED RENAME: "
                    f"{item['nombre_original']}"
                )

                continue

            archivo = item["archivo"]

            extension = (
                archivo.suffix.lower()
            )

            nuevo_nombre = (

                f"{contador:03d}-"
                f"{item['stem_original']}"
                f"{extension}"
            )

            cambio = {

                "archivo_original":
                    archivo,

                "nombre_original":
                    archivo.name,

                "nombre_nuevo":
                    nuevo_nombre
            }

            cambios.append(cambio)

            # =====================================
            # PREVIEW
            # =====================================

            logger.info(

                f"[DATA] PREVIEW: "
                f"{archivo.name} "
                f"---> "
                f"{nuevo_nombre}"
            )

        contador += 1

    logger.info(
        f"Cambios generados: {len(cambios)}"
    )

    return cambios

# =========================================================
# RENOMBRAR
# =========================================================

def renombrar_archivos(cambios):

    logger.info(
        "Iniciando renombrado real..."
    )

    total = 0

    for cambio in cambios:

        archivo_original = (
            cambio["archivo_original"]
        )

        nueva_ruta = (
            archivo_original.with_name(
                cambio["nombre_nuevo"]
            )
        )

        logger.info(

            f"Renombrando: "
            f"{archivo_original.name}"
        )

        os.rename(
            archivo_original,
            nueva_ruta
        )

        logger.info(

            f"[DATA] RENAMED: "
            f"{archivo_original.name} "
            f"---> "
            f"{nueva_ruta.name}"
        )

        total += 1

    logger.info(
        "Renombrado finalizado."
    )

    logger.info(
        f"[DATA] Archivos renombrados: "
        f"{total}"
    )
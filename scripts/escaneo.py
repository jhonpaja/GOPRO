import re

from collections import Counter

from scripts.configuracion import (
    EXTENSIONES
)

from scripts.logger import (
    logger
)

# =========================================================
# NORMALIZAR NOMBRE
# =========================================================

def normalizar_nombre_base(
    nombre_base
):

    # =============================================
    # ELIMINAR PREFIJO 001-
    # =============================================

    nombre_base = re.sub(
        r"^\d{3}-",
        "",
        nombre_base
    )

    # =============================================
    # NORMALIZAR GL -> GH
    # =============================================

    if nombre_base.startswith("GL"):

        nombre_base = (
            "GH" + nombre_base[2:]
        )

    return nombre_base

# =========================================================
# EXTRAER ORDEN GOPRO
# =========================================================

def extraer_orden_gopro(
    nombre
):

    """
    GH010279
    └─┬┘└─┬─┘
      │    └── clip real
      └────── segmento
    """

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
# VALIDAR SI YA FUE RENOMBRADO
# =========================================================

def ya_renombrado(
    nombre_archivo
):

    return re.match(
        r"^\d{3}-",
        nombre_archivo
    ) is not None

# =========================================================
# ESCANEAR ARCHIVOS
# =========================================================

def escanear_archivos(
    ruta
):

    grupos = {}

    contador_extensiones = Counter()

    todos_los_archivos = []

    logger.info(
        "Escaneando archivos..."
    )

    for archivo in ruta.iterdir():

        if not archivo.is_file():

            continue

        extension = (
            archivo.suffix.lower()
        )

        if extension not in EXTENSIONES:

            continue

        contador_extensiones[
            extension
        ] += 1

        todos_los_archivos.append(
            archivo
        )

        nombre_base_original = (
            archivo.stem
        )

        nombre_base = (
            normalizar_nombre_base(
                nombre_base_original
            )
        )

        renombrado = (
            ya_renombrado(
                archivo.name
            )
        )

        if renombrado:

            logger.info(

                f"[DATA] YA RENOMBRADO: "
                f"{archivo.name}"
            )

        if nombre_base not in grupos:

            grupos[
                nombre_base
            ] = []

        grupos[
            nombre_base
        ].append({

            "archivo":
                archivo,

            "nombre_original":
                archivo.name,

            "stem_original":
                nombre_base_original,

            "ya_renombrado":
                renombrado,

            "orden_gopro":
                extraer_orden_gopro(
                    nombre_base
                )
        })

    logger.info(
        f"Archivos válidos detectados: "
        f"{sum(contador_extensiones.values())}"
    )

    return (

        grupos,

        contador_extensiones,

        todos_los_archivos
    )

# =========================================================
# ORDENAR GRUPOS
# =========================================================

def ordenar_grupos(
    grupos
):

    logger.info(
        "Ordenando grupos..."
    )

    grupos_ordenados = sorted(

        grupos.items(),

        key=lambda x:

        extraer_orden_gopro(
            x[0]
        )
    )

    logger.info(
        f"Grupos encontrados: "
        f"{len(grupos_ordenados)}"
    )

    return grupos_ordenados
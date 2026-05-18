from pathlib import Path

from scripts.metadata import (
    sincronizar_nombre_proyecto
)

# =========================================================
# ROOT GENERAL
# =========================================================

BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent.parent
)

PROYECTOS_DIR = (
    BASE_DIR / "raw"
)

# =========================================================
# EXTENSIONES GOPRO
# =========================================================

EXTENSIONES_MEDIA = [

    ".mp4",
    ".lrv",
    ".thm",
    ".wav",
    ".jpg"
]

# =========================================================
# METADATA
# =========================================================

METADATA_FILE = "_metadata.json"

# =========================================================
# LISTAR PROYECTOS
# =========================================================

def listar_proyectos():

    proyectos = []

    if not PROYECTOS_DIR.exists():

        print(
            "\nLa carpeta proyectos no existe."
        )

        return proyectos

    for carpeta in PROYECTOS_DIR.iterdir():

        if not carpeta.is_dir():

            continue

        try:

            tiene_media = any(

                archivo.is_file()
                and
                archivo.suffix.lower()
                in
                EXTENSIONES_MEDIA

                for archivo in carpeta.iterdir()
            )

            if tiene_media:

                sincronizar_nombre_proyecto(
                    carpeta
                )

                proyectos.append(
                    carpeta
                )

        except:

            pass

    return sorted(proyectos)

# =========================================================
# VALIDAR JSON
# =========================================================

def tiene_metadata_json(
    proyecto
):

    metadata_path = (
        proyecto / METADATA_FILE
    )

    return metadata_path.exists()

# =========================================================
# SELECCIONAR PROYECTO
# =========================================================

def seleccionar_proyecto():

    proyectos = listar_proyectos()

    if not proyectos:

        print(
            "\nNo se encontraron proyectos."
        )

        return None

    proyectos_con_json = []
    proyectos_sin_json = []

    for proyecto in proyectos:

        if tiene_metadata_json(
            proyecto
        ):

            proyectos_con_json.append(
                proyecto
            )

        else:

            proyectos_sin_json.append(
                proyecto
            )

    mapa_opciones = {}

    contador = 1

    print(
        "\nElegir proyecto"
    )

    print(
        "=" * 50
    )

    print(
        "\nCon JSON"
    )

    print(
        "=" * 50
    )

    if proyectos_con_json:

        for proyecto in proyectos_con_json:

            print(
                f"{contador} - "
                f"{proyecto.name}"
            )

            mapa_opciones[
                contador
            ] = proyecto

            contador += 1

    else:

        print(
            "Sin resultados"
        )

    print(
        "\nSin JSON"
    )

    print(
        "=" * 50
    )

    if proyectos_sin_json:

        for proyecto in proyectos_sin_json:

            print(
                f"{contador} - "
                f"{proyecto.name}"
            )

            mapa_opciones[
                contador
            ] = proyecto

            contador += 1

    else:

        print(
            "Sin resultados"
        )

    print(
        "\n" + "=" * 50
    )

    print(
        "0 - Salir"
    )

    while True:

        try:

            opcion = int(

                input(
                    "\nSeleccione proyecto: "
                )
            )

            if opcion == 0:

                print(
                    "\nFinalizando script."
                )

                return None

            if opcion in mapa_opciones:

                return mapa_opciones[
                    opcion
                ]

        except:

            pass

        print(
            "Opción inválida."
        )
import logging

import scripts.configuracion as config

# =========================================================
# CUSTOM LEVEL DATA
# =========================================================

DATA_LEVEL = 25

logging.addLevelName(
    DATA_LEVEL,
    "DATA"
)

def data(
    self,
    message,
    *args,
    **kwargs
):

    if self.isEnabledFor(
        DATA_LEVEL
    ):

        self._log(
            DATA_LEVEL,
            message,
            args,
            **kwargs
        )

logging.Logger.data = data

# =========================================================
# LOGGER
# =========================================================

logger = logging.getLogger(
    "gopro_logger"
)

logger.setLevel(
    logging.INFO
)

logger.propagate = False

# =========================================================
# FORMATO
# =========================================================

formatter = logging.Formatter(

    "[%(asctime)s] "
    "[%(levelname)s] "
    "%(message)s",

    "%Y-%m-%d %H:%M:%S"
)

# =========================================================
# CONFIGURAR LOGGER
# =========================================================

def configurar_logger():

    # =============================================
    # LIMPIAR HANDLERS
    # =============================================

    logger.handlers.clear()

    # =============================================
    # FILE HANDLER
    # =============================================

    file_handler = logging.FileHandler(

        filename=str(config.LOG_FILE),

        mode="a",

        encoding="utf-8"
    )

    file_handler.setLevel(
        logging.INFO
    )

    file_handler.setFormatter(
        formatter
    )

    # =============================================
    # CONSOLE HANDLER
    # =============================================

    console_handler = logging.StreamHandler()

    console_handler.setLevel(
        logging.INFO
    )

    console_handler.setFormatter(
        formatter
    )

    # =============================================
    # ADD
    # =============================================

    logger.addHandler(
        file_handler
    )

    logger.addHandler(
        console_handler
    )

# =========================================================
# FORZAR FLUSH
# =========================================================

def flush_logs():

    for handler in logger.handlers:

        handler.flush()

# =========================================================
# INICIO
# =========================================================

def iniciar_sesion():

    logger.info(
        "=" * 50
    )

    logger.info(
        "INICIO DE EJECUCIÓN"
    )

    logger.info(
        "=" * 50
    )

    flush_logs()

# =========================================================
# FIN
# =========================================================

def finalizar_sesion():

    logger.info(
        "=" * 50
    )

    logger.info(
        "FIN DE EJECUCIÓN"
    )

    logger.info(
        "=" * 50
    )

    flush_logs()

# =========================================================
# OBTENER HISTORIAL
# =========================================================

def obtener_ultimos_cambios():

    try:

        with open(
            config.LOG_FILE,
            "r",
            encoding="utf-8"
        ) as archivo:

            lineas = archivo.readlines()

    except:

        return []

    exclusiones = [

        ".mp4",
        ".lrv",
        ".thm",
        ".jpg",
        ".wav",

        "PREVIEW:",
        "TIME UPDATED:",
        "DATE UPDATED:",
        "MODIFIED UPDATED:",
        "RENAMED:",
        "SKIPPED:"
    ]

    resumenes = []

    for linea in lineas:

        if any(

            exclusion.lower()
            in
            linea.lower()

            for exclusion in exclusiones
        ):

            continue

        if not linea.strip():

            continue

        resumenes.append(
            linea.strip()
        )

    return resumenes[-20:]
from pathlib import Path

# =========================================================
# VARIABLES DINÁMICAS
# =========================================================

ROOT = None

LOGS_DIR = None

LOG_FILE = None

# =========================================================
# EXTENSIONES
# =========================================================

EXTENSIONES = [

    ".mp4",
    ".lrv",
    ".thm",
    ".wav",
    ".jpg"
]

# =========================================================
# CONFIGURAR PROYECTO
# =========================================================

def configurar_proyecto(
    ruta_proyecto
):

    global ROOT
    global LOGS_DIR
    global LOG_FILE

    ROOT = ruta_proyecto

    LOGS_DIR = (
        ROOT / "logs"
    )

    LOGS_DIR.mkdir(
        exist_ok=True
    )

    LOG_FILE = (
        LOGS_DIR
        / "gopro_renombrado.log"
    )
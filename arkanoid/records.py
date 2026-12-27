import json
import logging
import os
from pathlib import Path


LOGGER = logging.getLogger(__name__)


def _default_record_path():
    if os.name == "nt":
        root = os.environ.get("LOCALAPPDATA")
    else:
        root = os.environ.get("XDG_DATA_HOME")

    if root:
        data_dir = Path(root)
    elif os.name == "nt":
        data_dir = Path.home() / "AppData" / "Local"
    else:
        data_dir = Path.home() / ".local" / "share"
    return data_dir / "PelotaLadrilloRompe" / "record.json"


RECORD_PATH = _default_record_path()


def load_best_score(path=None):
    record_path = Path(path) if path is not None else RECORD_PATH
    try:
        with record_path.open("r", encoding="utf-8") as record_file:
            data = json.load(record_file)
    except FileNotFoundError:
        return 0
    except (OSError, json.JSONDecodeError):
        LOGGER.exception("No se pudo leer el record guardado en %s", record_path)
        return 0

    score = data.get("best_score") if isinstance(data, dict) else None
    if type(score) is not int or score < 0:
        LOGGER.warning("El record guardado en %s no tiene un puntaje valido", record_path)
        return 0
    return score


def save_best_score(score, path=None):
    if type(score) is not int or score < 0:
        raise ValueError("El puntaje debe ser un entero no negativo")

    record_path = Path(path) if path is not None else RECORD_PATH
    temporary_path = record_path.with_suffix(record_path.suffix + ".tmp")
    try:
        record_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path.write_text(
            json.dumps({"best_score": score}, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary_path.replace(record_path)
    except OSError:
        LOGGER.exception("No se pudo guardar el record en %s", record_path)
        return False
    return True

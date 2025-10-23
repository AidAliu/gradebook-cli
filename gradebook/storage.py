"""JSON-backed storage for the gradebook."""

import json
import os
import logging
from json import JSONDecodeError

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(__file__)
DEFAULT_PATH = os.path.join(BASE_DIR, "data", "gradebook.json")


def _ensure_shape(data):
    """Ensure storage dict has the three top-level lists."""
    for key in ("students", "courses", "enrollments"):
        if key not in data:
            data[key] = []
    return data


def load_data(path=None):
    """Load and return the gradebook dict; create empty structure on first run/errors."""
    if path is None:  # late bind to allow tests to patch DEFAULT_PATH
        path = DEFAULT_PATH
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        data = _ensure_shape(data)
        logger.info(
            "Loaded data from %s (students=%d courses=%d enrollments=%d)",
            path, len(data["students"]), len(data["courses"]), len(data["enrollments"])
        )
        return data

    except FileNotFoundError:
        logger.info("No gradebook file at %s. Starting fresh.", path)
        return {"students": [], "courses": [], "enrollments": []}

    except JSONDecodeError:
        logger.error("Invalid JSON at %s. Starting empty structure.", path)
        return {"students": [], "courses": [], "enrollments": []}

    except Exception as e:
        logger.exception("Unexpected error while loading data from %s: %s", path, e)
        return {"students": [], "courses": [], "enrollments": []}


def save_data(data, path=None):
    """Persist the gradebook dict to disk as pretty JSON."""
    if path is None:  # late bind to allow tests to patch DEFAULT_PATH
        path = DEFAULT_PATH
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        logger.info("Saved data to %s", path)
    except Exception as e:
        logger.exception("Could not save data to %s: %s", path, e)

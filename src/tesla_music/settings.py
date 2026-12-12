import json
from pathlib import Path

# Small per-machine preferences (e.g. the last library folder imported) so
# they survive restarting the app. Personal file paths -- kept out of git.
SETTINGS_FILE = Path("data/settings.json")

LAST_LIBRARY_PATH_KEY = "last_library_path"


def load_settings():
    if not SETTINGS_FILE.is_file():
        return {}

    try:
        settings = json.loads(SETTINGS_FILE.read_text())
    except (OSError, json.JSONDecodeError):
        return {}

    return settings if isinstance(settings, dict) else {}


def save_setting(key, value):
    settings = load_settings()
    settings[key] = value

    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2))


def get_last_library_path():
    """
    Returns the last library folder that was imported, or None if there
    isn't one or it no longer exists (the drive was unplugged, the folder
    was moved, etc.), so callers can fall back to a default.
    """
    path = load_settings().get(LAST_LIBRARY_PATH_KEY)

    if not path or not Path(path).is_dir():
        return None

    return path


def save_last_library_path(library_path):
    save_setting(LAST_LIBRARY_PATH_KEY, str(library_path))

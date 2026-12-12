from pathlib import Path

# Folders this app fills on its own. Each holds full copies of song files,
# so they can quietly grow to several gigabytes. Paths are the tools'
# default destinations -- a folder picked elsewhere isn't tracked here.
APP_STORAGE_FOLDERS = [
    {
        "name": "Backups",
        "paths": ["data/backups"],
        "description": "A copy of every song taken before the tool changed it, used by Restore.",
    },
    {
        "name": "Duplicate files",
        "paths": ["data/output/duplicates_review"],
        "description": "Duplicate songs moved out of the library for review.",
    },
    {
        "name": "DRM files",
        "paths": ["data/output/drm_review"],
        "description": "DRM-protected songs moved out of the library for review.",
    },
    {
        "name": "Exports",
        "paths": ["data/output/flattened", "data/output/by_artist", "data/output/playlists"],
        "description": "Exported copies of the library and playlists.",
    },
]

# A folder at or above this size gets flagged in the app.
STORAGE_WARNING_BYTES = 2 * 1024**3


def folder_size(path):
    """
    Returns (total bytes, file count) for everything under `path`, or
    (0, 0) if it doesn't exist. Unreadable files are skipped rather than
    failing the whole total.
    """
    path = Path(path)

    if not path.is_dir():
        return 0, 0

    total_bytes = 0
    file_count = 0

    for entry in path.rglob("*"):
        try:
            if entry.is_file() and not entry.is_symlink():
                total_bytes += entry.stat().st_size
                file_count += 1
        except OSError:
            continue

    return total_bytes, file_count


def summarize_app_storage(folders=None, warning_bytes=STORAGE_WARNING_BYTES):
    folders = APP_STORAGE_FOLDERS if folders is None else folders
    summary = []

    for folder in folders:
        total_bytes = 0
        file_count = 0

        for path in folder["paths"]:
            size, count = folder_size(path)
            total_bytes += size
            file_count += count

        summary.append(
            {
                "name": folder["name"],
                "paths": folder["paths"],
                "description": folder["description"],
                "bytes": total_bytes,
                "file_count": file_count,
                "is_large": total_bytes >= warning_bytes,
            }
        )

    return summary

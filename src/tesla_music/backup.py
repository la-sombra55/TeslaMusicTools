from datetime import datetime
from pathlib import Path
import shutil

from tesla_music.paths import mirrored_path

# Written at the top of a backup session's folder to remember which library
# it came from, so sessions from different libraries (or different USB
# drives) can be told apart later. Excluded from file counts/restores since
# it isn't a backed-up song.
LIBRARY_PATH_MARKER = ".library_path"


def new_backup_root():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return Path("data/backups") / timestamp


def record_backup_library_path(backup_root, library_path):
    backup_root = Path(backup_root)
    backup_root.mkdir(parents=True, exist_ok=True)

    marker_path = backup_root / LIBRARY_PATH_MARKER
    marker_path.write_text(str(Path(library_path).resolve()))


def get_backup_library_path(session):
    marker_path = Path("data/backups") / session / LIBRARY_PATH_MARKER

    if not marker_path.is_file():
        return None

    return marker_path.read_text().strip()


def create_backup(file_path, backup_root=None):
    source = Path(file_path)

    if backup_root is None:
        backup_root = new_backup_root()

    destination = Path(backup_root) / mirrored_path(source)

    destination.parent.mkdir(parents=True, exist_ok=True)

    shutil.copy2(source, destination)

    return destination


def list_backup_sessions():
    backups_root = Path("data/backups")

    if not backups_root.is_dir():
        return []

    sessions = [entry.name for entry in backups_root.iterdir() if entry.is_dir()]

    return sorted(sessions, reverse=True)


def count_backup_files(session):
    backup_root = Path("data/backups") / session

    if not backup_root.is_dir():
        return 0

    return sum(
        1 for entry in backup_root.rglob("*") if entry.is_file() and entry.name != LIBRARY_PATH_MARKER
    )


def _session_file_keys(session):
    """
    Each backed-up file's original location, as a comparable key. Lower-
    cased because macOS drives are case-insensitive: /Volumes/MUSIC/Music
    and /Volumes/MUSIC/MUSIC are the same folder, and backups made under
    either spelling hold copies of the same songs.
    """
    backup_root = Path("data/backups") / session

    if not backup_root.is_dir():
        return {}

    return {
        str(entry.relative_to(backup_root)).casefold(): entry
        for entry in backup_root.rglob("*")
        if entry.is_file() and entry.name != LIBRARY_PATH_MARKER
    }


def find_original_copies(session):
    """
    Returns the files in this session that no earlier session also backed
    up. A song's first backup is the only copy of it from before this tool
    ever changed it -- later backups are of already-edited versions -- so
    deleting a session that holds any of these loses those originals.
    """
    earlier_keys = set()

    for other in list_backup_sessions():
        if other < session:
            earlier_keys.update(_session_file_keys(other))

    return sorted(
        path for key, path in _session_file_keys(session).items() if key not in earlier_keys
    )


def delete_backup_session(session):
    """
    Permanently deletes one backup session folder. Only accepts the name of
    an existing session directly under data/backups, so a bad value can
    never delete anything else.
    """
    backups_root = Path("data/backups").resolve()
    session_root = (backups_root / session).resolve()

    if session not in list_backup_sessions() or session_root.parent != backups_root:
        raise ValueError(f"No backup session found: {session}")

    shutil.rmtree(session_root)


CLEANUP_EXACT_COPIES = "exact_copies"
CLEANUP_NO_ORIGINALS = "no_originals"


def _same_contents(path, other_paths):
    import filecmp

    size = path.stat().st_size

    return any(
        other.stat().st_size == size and filecmp.cmp(path, other, shallow=False)
        for other in other_paths
    )


def suggest_backup_cleanup():
    """
    Finds backup sessions that can be deleted without losing any song's
    original (pre-change) copy -- every file in them was already backed up
    by an earlier session. Each suggestion is one of:

    - CLEANUP_EXACT_COPIES: every file is byte-for-byte identical to an
      earlier backup, so deleting the session loses nothing at all.
    - CLEANUP_NO_ORIGINALS: originals are safe in earlier sessions, but some
      files are in-between versions (after one round of edits, before the
      next), so you couldn't undo back to exactly this point any more.

    Deleting every suggestion together is also safe for originals: a song's
    first backup is never in a suggested session, by definition.
    """
    sessions = sorted(list_backup_sessions())
    earlier_copies = {}
    suggestions = []

    for session in sessions:
        files = _session_file_keys(session)

        if files and all(key in earlier_copies for key in files):
            identical = sum(
                1 for key, path in files.items() if _same_contents(path, earlier_copies[key])
            )
            total_bytes = sum(path.stat().st_size for path in files.values())

            suggestions.append(
                {
                    "session": session,
                    "kind": (
                        CLEANUP_EXACT_COPIES if identical == len(files) else CLEANUP_NO_ORIGINALS
                    ),
                    "file_count": len(files),
                    "changed_count": len(files) - identical,
                    "bytes": total_bytes,
                }
            )

        for key, path in files.items():
            earlier_copies.setdefault(key, []).append(path)

    return suggestions

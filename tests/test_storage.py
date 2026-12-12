from tesla_music.storage import folder_size, summarize_app_storage


def _write(path, size):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x" * size)


def test_folder_size_counts_nested_files(tmp_path):
    _write(tmp_path / "a.mp3", 100)
    _write(tmp_path / "sub" / "deeper" / "b.mp3", 50)

    assert folder_size(tmp_path) == (150, 2)


def test_folder_size_of_missing_folder_is_zero(tmp_path):
    assert folder_size(tmp_path / "nope") == (0, 0)


def test_summarize_app_storage_sums_paths_and_flags_large_folders(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _write(tmp_path / "data/backups/s1/song.mp3", 600)
    _write(tmp_path / "data/output/flattened/a.mp3", 30)
    _write(tmp_path / "data/output/playlists/b.mp3", 20)

    folders = [
        {"name": "Backups", "paths": ["data/backups"], "description": ""},
        {
            "name": "Exports",
            "paths": ["data/output/flattened", "data/output/playlists"],
            "description": "",
        },
        {"name": "Empty", "paths": ["data/output/missing"], "description": ""},
    ]

    summary = {f["name"]: f for f in summarize_app_storage(folders, warning_bytes=500)}

    assert (summary["Backups"]["bytes"], summary["Backups"]["is_large"]) == (600, True)
    assert (summary["Exports"]["bytes"], summary["Exports"]["file_count"]) == (50, 2)
    assert summary["Exports"]["is_large"] is False
    assert (summary["Empty"]["bytes"], summary["Empty"]["file_count"]) == (0, 0)

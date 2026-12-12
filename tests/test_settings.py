import json

from tesla_music.settings import (
    SETTINGS_FILE,
    get_last_library_path,
    load_settings,
    save_last_library_path,
    save_setting,
)


def test_load_settings_returns_empty_when_no_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    assert load_settings() == {}


def test_load_settings_returns_empty_for_corrupt_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    SETTINGS_FILE.parent.mkdir(parents=True)
    SETTINGS_FILE.write_text("{not json")

    assert load_settings() == {}


def test_save_setting_keeps_other_settings(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    save_setting("a", 1)
    save_setting("b", 2)

    assert json.loads(SETTINGS_FILE.read_text()) == {"a": 1, "b": 2}


def test_last_library_path_round_trips(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    library = tmp_path / "My Drive" / "Music"
    library.mkdir(parents=True)

    save_last_library_path(library)

    assert get_last_library_path() == str(library)


def test_last_library_path_is_none_when_folder_is_gone(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    save_last_library_path(tmp_path / "unplugged drive")

    assert get_last_library_path() is None


def test_last_library_path_is_none_when_never_saved(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    assert get_last_library_path() is None

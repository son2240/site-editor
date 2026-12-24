"""Where server passwords live: on this PC, outside every site folder and repository.

Order of preference:
  1. `keyring`, when it is installed (Windows Credential Manager, macOS Keychain,
     Secret Service on Linux); reported to the UI as "keyring"
  2. otherwise a JSON file only the current user can read: ~/.site-editor/secrets.json
     (created with 0600 permissions inside a 0700 folder; reported to the UI as "file")

Values are written by the user in the editor screen and read only at deploy time.
They are never returned to the browser, printed or logged.

The tool folder (~/.site-editor, or $SITE_EDITOR_HOME) also holds the session token,
deploy backups and the version history, so private_home() keeps it to this user.
"""
from __future__ import annotations

import json
import os
import stat
from pathlib import Path

SERVICE = "site-editor"
HOME = Path(os.environ.get("SITE_EDITOR_HOME") or Path.home() / ".site-editor")

try:
    import keyring  # type: ignore
    from keyring.errors import PasswordDeleteError  # type: ignore
except Exception:  # noqa: BLE001 - optional dependency
    keyring = None


def backend() -> str:
    if keyring is not None and os.environ.get("SITE_EDITOR_NO_KEYRING") != "1":
        try:
            name = type(keyring.get_keyring()).__name__
            if "fail" not in name.lower() and "null" not in name.lower():
                return "keyring"
        except Exception:  # noqa: BLE001
            pass
    return "file"


def private_home() -> Path:
    """The tool folder, readable by this user only (on Windows the profile folder already is)."""
    HOME.mkdir(parents=True, exist_ok=True)
    if os.name != "nt":
        try:
            os.chmod(HOME, stat.S_IRWXU)  # 0700
        except OSError:
            pass
    return HOME


def write_private(path: Path, text: str) -> None:
    """Write a file only this user can read. It is created 0600 from the start and swapped in
    whole, so it is never readable by others or half-written, even for a moment."""
    private_home()
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, stat.S_IRUSR | stat.S_IWUSR)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def _file() -> Path:
    return HOME / "secrets.json"


def _read_file() -> dict:
    try:
        return json.loads(_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _write_file(d: dict) -> None:
    write_private(_file(), json.dumps(d))  # 0600 (on Windows the profile folder is already per-user)


def set_secret(key: str, value: str) -> str:
    if backend() == "keyring":
        keyring.set_password(SERVICE, key, value)
        return "keyring"
    d = _read_file()
    d[key] = value
    _write_file(d)
    return "file"


def get_secret(key: str) -> str | None:
    if backend() == "keyring":
        return keyring.get_password(SERVICE, key)
    return _read_file().get(key)


def has_secret(key: str) -> bool:
    return bool(get_secret(key))


def delete_secret(key: str) -> None:
    if backend() == "keyring":
        try:
            keyring.delete_password(SERVICE, key)
        except PasswordDeleteError:
            pass
        return
    d = _read_file()
    d.pop(key, None)
    _write_file(d)

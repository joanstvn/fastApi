"""Thread-safe JSON file storage for trainee records."""

import json
import os
import tempfile
import threading
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv

load_dotenv()


_DEFAULT_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "trainees.json"
DATA_FILE = Path(os.getenv("JSON_DB_PATH", str(_DEFAULT_DATA_FILE))).expanduser()
_LOCK = threading.RLock()


def _read_all() -> list[dict]:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as data_file:
            records = json.load(data_file)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"The JSON database at {DATA_FILE} is invalid.") from exc

    if not isinstance(records, list) or any(not isinstance(item, dict) for item in records):
        raise RuntimeError(f"The JSON database at {DATA_FILE} must contain a list of records.")
    return records


def _write_all(records: list[dict]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=DATA_FILE.parent,
            prefix=f".{DATA_FILE.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(records, temporary_file, ensure_ascii=False, indent=2)
            temporary_file.write("\n")
            temporary_file.flush()
            os.fsync(temporary_file.fileno())
        os.replace(temporary_path, DATA_FILE)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def get_all() -> list[dict]:
    with _LOCK:
        return _read_all()


def get_by_id(trainee_id: str) -> dict | None:
    with _LOCK:
        return next((record for record in _read_all() if record.get("id") == trainee_id), None)


def insert(record: dict) -> dict:
    with _LOCK:
        records = _read_all()
        new_record = {"id": str(uuid4()), **record}
        records.append(new_record)
        _write_all(records)
        return new_record


def update(trainee_id: str, changes: dict) -> dict | None:
    with _LOCK:
        records = _read_all()
        for record in records:
            if record.get("id") == trainee_id:
                record.update(changes)
                _write_all(records)
                return record
        return None


def delete(trainee_id: str) -> bool:
    with _LOCK:
        records = _read_all()
        remaining_records = [record for record in records if record.get("id") != trainee_id]
        if len(remaining_records) == len(records):
            return False
        _write_all(remaining_records)
        return True

from __future__ import annotations

import re
import shutil
import unicodedata
from pathlib import Path


class FileManager:
    """Every path of 00-data and every file operation of the app, like the FileManager of densurbam3.

    00-data/sources/      original downloads and their log; the app never reads them
    00-data/scenarios/    working workbooks, saved from the app or loaded by the team
    00-data/validated/    approved workbooks; the most recent one opens by default
    """

    DATA_ROOT = Path(__file__).resolve().parents[1] / "00-data"
    SOURCES = "sources"
    SCENARIOS = "scenarios"
    VALIDATED = "validated"
    LABELS = {VALIDATED: "Validado", SCENARIOS: "Escenario"}
    DEFAULT_FILE = "default.xlsx"
    EXTENSION = ".xlsx"
    # excel writes "~$<name>.xlsx" next to a workbook while it is open
    LOCK_FILE_PREFIX = "~$"

    @staticmethod
    def folder(name: str) -> Path:
        return FileManager.DATA_ROOT / name

    @staticmethod
    def list_files(folder: str) -> list[Path]:
        """Workbooks of a folder, the most recently modified first."""
        files = [
            path
            for path in FileManager.folder(folder).glob(f"*{FileManager.EXTENSION}")
            if not path.name.startswith(FileManager.LOCK_FILE_PREFIX)
        ]
        return sorted(files, key=lambda path: path.stat().st_mtime, reverse=True)

    @staticmethod
    def default_file() -> Path:
        validated = FileManager.list_files(FileManager.VALIDATED)
        return validated[0] if validated else FileManager.folder(FileManager.VALIDATED) / FileManager.DEFAULT_FILE

    @staticmethod
    def label(path: Path) -> str:
        return f"{FileManager.LABELS.get(path.parent.name, path.parent.name)} · {path.stem}"

    @staticmethod
    def file_name(name: str) -> str:
        # "Escenario México 70%" -> "escenario_mexico_70.xlsx"
        plain = unicodedata.normalize("NFKD", Path(name).stem).encode("ascii", "ignore").decode()
        stem = re.sub(r"[^a-z0-9]+", "_", plain.lower()).strip("_")
        if not stem:
            raise ValueError("Escribe un nombre para el archivo.")
        return f"{stem}{FileManager.EXTENSION}"

    @staticmethod
    def save(folder: str, name: str, content: bytes) -> Path:
        path = FileManager.folder(folder) / FileManager.file_name(name)
        if path.exists():
            raise FileExistsError(f"Ya existe '{path.name}' en {FileManager.LABELS[folder].lower()}s; usa otro nombre.")
        path.write_bytes(content)
        return path

    @staticmethod
    def promote(path: Path) -> Path:
        """Copies a scenario into validated; the scenario stays where it is."""
        target = FileManager.folder(FileManager.VALIDATED) / path.name
        if target.exists():
            raise FileExistsError(f"Ya existe un validado llamado '{path.name}'.")
        shutil.copy2(path, target)
        return target

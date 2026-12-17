from __future__ import annotations

import re
import unicodedata
from pathlib import Path


class FileManager:
    """Every path of 0-data and every file operation of the app, like the FileManager of densurbam3.

    0-data/sources/      original downloads and their log; the app never reads them
    0-data/scenarios/    every workbook: default.xlsx, which always opens first, and the scenarios saved from the
                         app or loaded by the team
    """

    DATA_ROOT = Path(__file__).resolve().parents[1] / "0-data"
    SOURCES = "sources"
    SCENARIOS = "scenarios"
    DEFAULT_FILE = "default.xlsx"
    EXTENSION = ".xlsx"
    # excel writes "~$<name>.xlsx" next to a workbook while it is open
    LOCK_FILE_PREFIX = "~$"

    @staticmethod
    def folder(name: str) -> Path:
        return FileManager.DATA_ROOT / name

    @staticmethod
    def list_files(folder: str = SCENARIOS) -> list[Path]:
        """Workbooks of a folder: default.xlsx first, then the most recently modified."""
        files = [
            path
            for path in FileManager.folder(folder).glob(f"*{FileManager.EXTENSION}")
            if not path.name.startswith(FileManager.LOCK_FILE_PREFIX)
        ]
        return sorted(files, key=lambda path: (path.name != FileManager.DEFAULT_FILE, -path.stat().st_mtime))

    @staticmethod
    def default_file() -> Path | None:
        # default.xlsx when it exists, otherwise the most recent scenario
        files = FileManager.list_files()
        return files[0] if files else None

    @staticmethod
    def label(path: Path) -> str:
        # "mas_peso_a_banca.xlsx" -> "mas peso a banca"
        return path.stem.replace("_", " ")

    @staticmethod
    def file_name(name: str) -> str:
        # "Escenario México 70%" -> "escenario_mexico_70.xlsx"
        plain = unicodedata.normalize("NFKD", Path(name).stem).encode("ascii", "ignore").decode()
        stem = re.sub(r"[^a-z0-9]+", "_", plain.lower()).strip("_")
        if not stem:
            raise ValueError("Escribe un nombre.")
        return f"{stem}{FileManager.EXTENSION}"

    @staticmethod
    def save(name: str, content: bytes) -> Path:
        # never overwrites: the scenario a simulation started from stays as it was
        path = FileManager.folder(FileManager.SCENARIOS) / FileManager.file_name(name)
        if path.exists():
            raise FileExistsError(f"Ya existe «{FileManager.label(path)}». Usa otro nombre.")
        path.write_bytes(content)
        return path

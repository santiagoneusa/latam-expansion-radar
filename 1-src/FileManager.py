import re
import unicodedata
from pathlib import Path


class FileManager:
    """Every path of 0-data and every file the app reads or saves."""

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
        files = []
        for path in FileManager.folder(folder).glob(f"*{FileManager.EXTENSION}"):
            if not path.name.startswith(FileManager.LOCK_FILE_PREFIX):
                files.append(path)

        # default.xlsx first, then the most recent
        return sorted(files, key=lambda path: (path.name != FileManager.DEFAULT_FILE, -path.stat().st_mtime))

    @staticmethod
    def default_file() -> Path | None:
        files = FileManager.list_files()
        if not files:
            return None

        return files[0]

    @staticmethod
    def label(path: Path) -> str:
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
        path = FileManager.folder(FileManager.SCENARIOS) / FileManager.file_name(name)

        # never overwrites: the scenario a simulation started from stays as it was
        if path.exists():
            raise FileExistsError(f"Ya existe «{FileManager.label(path)}». Usa otro nombre.")

        path.write_bytes(content)
        return path

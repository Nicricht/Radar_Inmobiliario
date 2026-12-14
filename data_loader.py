"""Carga de datos inmobiliarios desde una fuente pública o archivos del usuario."""
from __future__ import annotations

import shutil
import urllib.request
import zipfile
from io import BytesIO
from pathlib import Path

import pandas as pd

from data_processing import MODEL_COLUMNS, prepare_properties

ZIP_NAME = "properati_dataset.zip"
CSV_NAMES = ("properati.csv", "ar_properties.csv")
PREPARED_NAME = "properati_prepared.csv"

# Fuente pública de datos de propiedades de Argentina.
DATASET_URL = (
    "https://www.kaggle.com/api/v1/datasets/download/"
    "msorondo/argentina-venta-de-propiedades/ar_properties.csv"
)


def _find_local_file(project_dir: Path, filenames: tuple[str, ...]) -> Path | None:
    search_dirs = (project_dir, project_dir / "data")
    for directory in search_dirs:
        for filename in filenames:
            candidate = directory / filename
            if candidate.is_file():
                return candidate
    return None


def _selected_columns(header: pd.DataFrame) -> list[str]:
    return [column for column in MODEL_COLUMNS if column in header.columns]


def _read_csv_stream(stream) -> pd.DataFrame:
    header = pd.read_csv(stream, nrows=0)
    selected = _selected_columns(header)
    stream.seek(0)
    return pd.read_csv(stream, usecols=selected, low_memory=False)


def _select_csv_member(names: list[str]) -> str:
    csv_members = [name for name in names if name.lower().endswith(".csv")]
    if not csv_members:
        raise ValueError("El archivo comprimido no contiene un CSV.")

    preferred = [
        name for name in csv_members
        if any(token in Path(name).name.casefold() for token in ("properati", "ar_properties"))
    ]
    if preferred:
        return preferred[0]
    if len(csv_members) == 1:
        return csv_members[0]

    raise ValueError(
        "El archivo comprimido contiene varios CSV y no se pudo identificar el conjunto de propiedades."
    )


def _read_csv_from_zip_path(zip_path: Path) -> pd.DataFrame:
    with zipfile.ZipFile(zip_path) as archive:
        member = _select_csv_member(archive.namelist())
        with archive.open(member) as stream:
            header = pd.read_csv(stream, nrows=0)
            selected = _selected_columns(header)
        with archive.open(member) as stream:
            return pd.read_csv(stream, usecols=selected, low_memory=False)


def _read_csv_from_zip_bytes(file_content: bytes) -> pd.DataFrame:
    with zipfile.ZipFile(BytesIO(file_content)) as archive:
        member = _select_csv_member(archive.namelist())
        with archive.open(member) as stream:
            header = pd.read_csv(stream, nrows=0)
            selected = _selected_columns(header)
        with archive.open(member) as stream:
            return pd.read_csv(stream, usecols=selected, low_memory=False)


def _download_dataset(data_dir: Path) -> Path:
    """Descarga la fuente pública y detecta si la respuesta es CSV o ZIP."""
    data_dir.mkdir(parents=True, exist_ok=True)
    temporary = data_dir / "properties_download.part"
    request = urllib.request.Request(
        DATASET_URL,
        headers={"User-Agent": "RadarInmobiliario/1.0"},
    )

    try:
        with urllib.request.urlopen(request, timeout=240) as response:
            with temporary.open("wb") as output:
                shutil.copyfileobj(response, output)

        if zipfile.is_zipfile(temporary):
            destination = data_dir / ZIP_NAME
        else:
            with temporary.open("rb") as stream:
                header = pd.read_csv(stream, nrows=0)
            required = {"price", "currency", "operation_type", "property_type"}
            if not required.issubset(set(header.columns)):
                raise ValueError("La descarga no contiene un archivo de propiedades reconocido.")
            destination = data_dir / "ar_properties.csv"

        temporary.replace(destination)
        return destination
    except Exception as error:
        temporary.unlink(missing_ok=True)
        raise RuntimeError(
            "No fue posible obtener automáticamente los datos públicos. "
            "Puedes cargar un archivo CSV o ZIP desde la aplicación."
        ) from error


def _prepare(raw_data: pd.DataFrame, source: str):
    data, report = prepare_properties(raw_data, apply_outlier_filter=True)
    if data.empty:
        raise ValueError(
            "La fuente no contiene publicaciones de venta en USD con datos válidos."
        )
    return data, report, source


def load_properati(project_dir: Path):
    """Carga datos locales o utiliza la fuente pública si no hay un archivo local."""
    prepared_path = _find_local_file(project_dir, (PREPARED_NAME,))
    if prepared_path:
        raw = pd.read_csv(
            prepared_path,
            usecols=lambda column: column in MODEL_COLUMNS,
            low_memory=False,
        )
        data, report = prepare_properties(raw, apply_outlier_filter=False)
        if data.empty:
            raise ValueError("El archivo preparado no contiene registros válidos.")
        return data, report, "Archivo local"

    raw_csv_path = _find_local_file(project_dir, CSV_NAMES)
    if raw_csv_path:
        raw = pd.read_csv(
            raw_csv_path,
            usecols=lambda column: column in MODEL_COLUMNS,
            low_memory=False,
        )
        return _prepare(raw, "Archivo local")

    zip_path = _find_local_file(project_dir, (ZIP_NAME,))
    if zip_path is None:
        downloaded = _download_dataset(project_dir / "data")
        if downloaded.suffix.casefold() == ".zip":
            zip_path = downloaded
        else:
            raw = pd.read_csv(
                downloaded,
                usecols=lambda column: column in MODEL_COLUMNS,
                low_memory=False,
            )
            return _prepare(raw, "Fuente pública")

    raw = _read_csv_from_zip_path(zip_path)
    return _prepare(raw, "Fuente pública")


def load_uploaded_properties(file_name: str, file_content: bytes):
    """Procesa un CSV o ZIP seleccionado por el visitante."""
    extension = Path(file_name).suffix.casefold()

    if extension == ".zip":
        raw = _read_csv_from_zip_bytes(file_content)
    elif extension == ".csv":
        raw = _read_csv_stream(BytesIO(file_content))
    else:
        raise ValueError("Formato no compatible. Selecciona un archivo CSV o ZIP.")

    return _prepare(raw, "Archivo cargado")

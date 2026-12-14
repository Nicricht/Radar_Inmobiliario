from io import BytesIO
import zipfile

import pandas as pd
import pytest

from data_loader import load_uploaded_properties


def sample_csv():
    data = pd.DataFrame(
        {
            "lat": [-34.60, -34.61, -34.62, -34.63],
            "lon": [-58.40, -58.41, -58.42, -58.43],
            "l2": ["Capital Federal"] * 4,
            "l3": ["Palermo", "Palermo", "Belgrano", "Belgrano"],
            "rooms": [2, 3, 2, 4],
            "bedrooms": [1, 2, 1, 3],
            "bathrooms": [1, 1, 2, 2],
            "surface_total": [45, 70, 50, 90],
            "surface_covered": [40, 65, 45, 80],
            "price": [90000, 140000, 110000, 190000],
            "property_type": ["Departamento", "Departamento", "PH", "Casa"],
            "currency": ["USD"] * 4,
            "operation_type": ["Venta"] * 4,
        }
    )
    return data.to_csv(index=False).encode("utf-8")


def test_load_uploaded_csv():
    prepared, report, source = load_uploaded_properties(
        "properties.csv",
        sample_csv(),
    )

    assert len(prepared) == 4
    assert report["missing_values_final"] == 0
    assert source == "Archivo cargado"


def test_load_uploaded_zip():
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("properati.csv", sample_csv())

    prepared, _, source = load_uploaded_properties(
        "properties.zip",
        buffer.getvalue(),
    )

    assert len(prepared) == 4
    assert source == "Archivo cargado"


def test_reject_unsupported_upload_extension():
    with pytest.raises(ValueError):
        load_uploaded_properties("data.xlsx", b"not a supported file")

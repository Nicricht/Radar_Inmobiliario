"""Preparación, validación y filtrado de publicaciones inmobiliarias."""
from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd

MODEL_COLUMNS = [
    "lat",
    "lon",
    "l2",
    "l3",
    "rooms",
    "bedrooms",
    "bathrooms",
    "surface_total",
    "surface_covered",
    "price",
    "property_type",
    "currency",
    "operation_type",
]

NUMERIC_COLUMNS = [
    "lat",
    "lon",
    "rooms",
    "bedrooms",
    "bathrooms",
    "surface_total",
    "surface_covered",
    "price",
]

OUTLIER_COLUMNS = [
    "rooms",
    "bedrooms",
    "bathrooms",
    "surface_total",
    "surface_covered",
    "price",
    "lat",
    "lon",
]

GROUP_MEDIAN_BY_PROPERTY = [
    "bathrooms",
    "surface_total",
    "surface_covered",
]

USD_CURRENCIES = {"usd", "us$", "u$s"}
SALE_OPERATIONS = {"venta", "sell", "sale"}


def _outlier_mask_iqr_and_zscore(
    data: pd.DataFrame,
    columns: Iterable[str] = OUTLIER_COLUMNS,
) -> np.ndarray:
    """Marca valores extremos identificados simultáneamente por IQR y Z-score."""
    combined = np.zeros(len(data), dtype=bool)

    for column in columns:
        if column not in data.columns:
            continue

        values = pd.to_numeric(data[column], errors="coerce")
        valid = values.dropna()
        if valid.empty:
            continue

        q1 = valid.quantile(0.25)
        q3 = valid.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask_iqr = ((values < lower) | (values > upper)).fillna(False)

        standard_deviation = valid.std(ddof=0)
        if standard_deviation == 0 or pd.isna(standard_deviation):
            mask_zscore = pd.Series(False, index=data.index)
        else:
            z_score = ((values - valid.mean()) / standard_deviation).abs()
            mask_zscore = z_score > 3

        combined |= (mask_iqr & mask_zscore).to_numpy(dtype=bool)

    return combined


def prepare_properties(
    raw_data: pd.DataFrame,
    *,
    apply_outlier_filter: bool = True,
) -> tuple[pd.DataFrame, dict[str, int | float]]:
    """Limpia Properati y conserva solamente operaciones de venta en USD."""
    missing_columns = [
        column for column in MODEL_COLUMNS if column not in raw_data.columns
    ]
    if missing_columns:
        raise ValueError(
            "Faltan columnas necesarias en el archivo: "
            + ", ".join(missing_columns)
        )

    data = raw_data[MODEL_COLUMNS].copy()
    rows_loaded = len(data)

    for column in [
        "l2",
        "l3",
        "property_type",
        "currency",
        "operation_type",
    ]:
        data[column] = (
            data[column]
            .astype("string")
            .fillna("")
            .str.strip()
        )

    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    currency_values = data["currency"].str.casefold()
    operation_values = data["operation_type"].str.casefold()
    sale_usd_mask = (
        currency_values.isin(USD_CURRENCIES)
        & operation_values.isin(SALE_OPERATIONS)
    )
    data = data.loc[sale_usd_mask].copy()
    rows_in_scope = len(data)

    for column in GROUP_MEDIAN_BY_PROPERTY:
        group_median = data.groupby(
            "property_type",
            observed=False,
        )[column].transform("median")
        data[column] = data[column].fillna(group_median)
        data[column] = data[column].fillna(data[column].median())

    for column in ["lat", "lon"]:
        locality_median = data.groupby(
            "l3",
            observed=False,
        )[column].transform("median")
        data[column] = data[column].fillna(locality_median)
        data[column] = data[column].fillna(data[column].median())

    outliers_removed = 0
    if apply_outlier_filter:
        outlier_mask = _outlier_mask_iqr_and_zscore(data)
        outliers_removed = int(outlier_mask.sum())
        data = data.loc[~outlier_mask].copy()

    data = data.replace([np.inf, -np.inf], np.nan)
    data = data.dropna(subset=NUMERIC_COLUMNS + ["l2", "l3", "property_type"])
    data = data[
        (data["price"] > 0)
        & (data["surface_total"] > 0)
    ].copy()

    data["price_per_m2"] = data["price"] / data["surface_total"]
    data = data.replace([np.inf, -np.inf], np.nan)
    data = data.dropna(subset=["price_per_m2"])
    data = data[data["price_per_m2"] > 0].copy()

    report: dict[str, int | float] = {
        "rows_loaded": int(rows_loaded),
        "rows_in_scope": int(rows_in_scope),
        "outliers_removed": int(outliers_removed),
        "rows_final": int(len(data)),
        "missing_values_final": int(data.isna().sum().sum()),
        "duplicate_rows_detected": int(raw_data.duplicated().sum()),
    }

    return data.reset_index(drop=True), report


def filter_properties(
    data: pd.DataFrame,
    property_types: Iterable[str] | None = None,
    zones: Iterable[str] | None = None,
    max_price: float | None = None,
    min_surface: float = 0,
    min_bedrooms: int = 0,
    locality_query: str = "",
) -> pd.DataFrame:
    """Aplica los filtros de búsqueda y devuelve una copia de los resultados."""
    filtered = data

    if property_types is not None:
        selected_types = list(property_types)
        if not selected_types:
            return filtered.iloc[0:0].copy()
        filtered = filtered[
            filtered["property_type"].isin(selected_types)
        ]

    if zones is not None:
        selected_zones = list(zones)
        if not selected_zones:
            return filtered.iloc[0:0].copy()
        filtered = filtered[filtered["l2"].isin(selected_zones)]

    if max_price is not None:
        filtered = filtered[filtered["price"] <= float(max_price)]

    filtered = filtered[
        filtered["surface_total"] >= float(min_surface)
    ]
    filtered = filtered[
        filtered["bedrooms"] >= int(min_bedrooms)
    ]

    query = locality_query.strip().casefold()
    if query:
        filtered = filtered[
            filtered["l3"]
            .astype(str)
            .str.casefold()
            .str.contains(query, na=False, regex=False)
        ]

    return filtered.copy()

import numpy as np
import pandas as pd

from data_processing import filter_properties, prepare_properties


def sample_properties():
    return pd.DataFrame(
        {
            "lat": [-34.60, -34.61, -34.62, -34.63, -34.64, -34.65],
            "lon": [-58.40, -58.41, -58.42, -58.43, -58.44, -58.45],
            "l2": ["Capital Federal"] * 4 + ["Zona Norte"] * 2,
            "l3": ["Palermo", "Palermo", "Belgrano", "Belgrano", "Olivos", "Olivos"],
            "rooms": [2, 3, 2, 4, 3, 2],
            "bedrooms": [1, 2, 1, 3, 2, 1],
            "bathrooms": [1, 1, np.nan, 2, 1, 1],
            "surface_total": [45, 70, 50, 90, 75, 60],
            "surface_covered": [40, 65, 45, 80, 68, 55],
            "price": [90000, 140000, 110000, 190000, 155000, 125000],
            "property_type": ["Departamento", "Departamento", "PH", "Casa", "Casa", "PH"],
            "currency": ["USD"] * 6,
            "operation_type": ["Venta"] * 6,
        }
    )


def test_prepare_properties_imputes_missing_and_creates_price_per_m2():
    prepared, report = prepare_properties(
        sample_properties(),
        apply_outlier_filter=False,
    )

    assert len(prepared) == 6
    assert prepared["bathrooms"].isna().sum() == 0
    assert prepared["price_per_m2"].notna().all()
    assert np.allclose(
        prepared["price_per_m2"],
        prepared["price"] / prepared["surface_total"],
    )
    assert report["missing_values_final"] == 0


def test_only_sales_in_usd_are_retained():
    data = sample_properties()
    data.loc[0, "currency"] = "ARS"
    data.loc[1, "operation_type"] = "Alquiler"
    data.loc[2, "operation_type"] = "sell"

    prepared, _ = prepare_properties(data, apply_outlier_filter=False)

    assert len(prepared) == 4
    assert prepared["currency"].str.casefold().eq("usd").all()
    assert prepared["operation_type"].str.casefold().isin(
        {"venta", "sell", "sale"}
    ).all()


def test_filters_property_type_zone_budget_and_surface():
    prepared, _ = prepare_properties(
        sample_properties(),
        apply_outlier_filter=False,
    )
    filtered = filter_properties(
        prepared,
        property_types=["Departamento"],
        zones=["Capital Federal"],
        max_price=100000,
        min_surface=40,
        min_bedrooms=1,
        locality_query="palermo",
    )

    assert len(filtered) == 1
    assert filtered.iloc[0]["property_type"] == "Departamento"
    assert filtered.iloc[0]["l3"] == "Palermo"
    assert filtered.iloc[0]["price"] <= 100000
    assert filtered.iloc[0]["surface_total"] >= 40


def test_filter_with_no_matching_results_returns_empty_dataframe():
    prepared, _ = prepare_properties(
        sample_properties(),
        apply_outlier_filter=False,
    )
    filtered = filter_properties(prepared, property_types=["Lote"])
    assert filtered.empty


def test_empty_type_selection_does_not_show_all_properties():
    prepared, _ = prepare_properties(
        sample_properties(),
        apply_outlier_filter=False,
    )
    filtered = filter_properties(prepared, property_types=[])
    assert filtered.empty


def test_extreme_price_is_removed_only_when_both_rules_flag_it():
    data = sample_properties().loc[
        sample_properties().index.repeat(17)
    ].reset_index(drop=True)
    data["price"] = np.linspace(85000, 170000, len(data))
    data.loc[len(data) - 1, "price"] = 50_000_000

    prepared, report = prepare_properties(
        data,
        apply_outlier_filter=True,
    )

    assert report["outliers_removed"] >= 1
    assert prepared["price"].max() < 50_000_000

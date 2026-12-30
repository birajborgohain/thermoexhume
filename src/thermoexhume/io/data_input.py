
"""Input and validation utilities for thermochronological sample data."""

from pathlib import Path

import pandas as pd



REQUIRED_COLUMNS = [
    "latitude_dd",
    "longitude_dd",
    "elev_m",
    "age_Ma",
    "age_1s",
    "system_code",
]

OPTIONAL_COLUMNS = [
    "ID",
    "Sample_ID",
    "h_value_m",
    "system",
    "sample_code",
    "sample_type",
    "Reference",
]

SYSTEM_CODES = {
    1: "AHe",
    2: "AFT",
    3: "ZHe",
    4: "ZFT",
    5: "Muscovite Ar/Ar",
}


def read_sample_data(filepath: str | Path) -> pd.DataFrame:
    """Read thermochronological sample data from a CSV and excel file.

    Parameters
    ----------
    filepath : str or pathlib.Path
        Path to the input CSV or excel file.

    Returns
    -------
    pandas.DataFrame
        Sample data read from the CSV or excel file.

    Raises
    ------
    FileNotFoundError
        If the input file does not exist.
    ValueError
        If the file cannot be read or contains no data.
    """
    filepath = Path(filepath)

    if not filepath.is_file():
        raise FileNotFoundError(f"Input file not found: {filepath}")

    suffix = filepath.suffix.lower()

    try:
        if suffix == ".csv":
            data = pd.read_csv(filepath)

        elif suffix in [".xlsx", ".xls"]:
            data = pd.read_excel(filepath)

        else:
            raise ValueError(
                f"Unsupported file format: {suffix}. "
                "Supported formats are .csv, .xlsx, and .xls."
            )

    except (pd.errors.ParserError, UnicodeDecodeError, OSError) as exc:
        raise ValueError(
            f"Could not read input file: {filepath}"
        ) from exc

    if data.empty:
        raise ValueError("The input file contains no sample data.")

    validate_sample_data(data)

    return data


def validate_sample_data(data: pd.DataFrame) -> None:
    """Validate thermochronological sample data.

    Parameters
    ----------
    data : pandas.DataFrame
        Input sample data.

    Raises
    ------
    TypeError
        If the input is not a pandas DataFrame.
    ValueError
        If required columns or valid values are missing.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("The input data contains no sample records.")

    # Check required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Check missing values
    missing_values = data[REQUIRED_COLUMNS].isna().sum()
    missing_values = missing_values[missing_values > 0]

    if not missing_values.empty:
        raise ValueError(
            f"Missing values in required columns:\n{missing_values}"
        )

    # Convert and validate numeric columns
    numeric_columns = [
        "latitude_dd",
        "longitude_dd",
        "elev_m",
        "age_Ma",
        "age_1s",
        "system_code",
    ]

    numeric_data = data[numeric_columns].copy()

    for column in numeric_columns:
        try:
            numeric_data[column] = pd.to_numeric(
                numeric_data[column], errors="raise"
            )
        except (ValueError, TypeError) as exc:
            raise ValueError(
                f"Column '{column}' must contain numeric values."
            ) from exc

    # Check finite numeric values
    import numpy as np

    if not np.isfinite(numeric_data.to_numpy()).all():
        raise ValueError("Numeric columns contain non-finite values.")

    # Coordinate validation
    if not numeric_data["latitude_dd"].between(-90, 90).all():
        raise ValueError("Latitude must be between -90 and 90 degrees.")

    if not numeric_data["longitude_dd"].between(-180, 180).all():
        raise ValueError("Longitude must be between -180 and 180 degrees.")

    # Age validation
    if not (numeric_data["age_Ma"] > 0).all():
        raise ValueError("Thermochronological ages must be positive.")

    if not (numeric_data["age_1s"] >= 0).all():
        raise ValueError("Age uncertainties must be non-negative.")

    # System code validation
    if not (numeric_data["system_code"] % 1 == 0).all():
        raise ValueError("System codes must be integers.")

    if not numeric_data["system_code"].isin(SYSTEM_CODES).all():
        raise ValueError(
            f"System codes must be one of {list(SYSTEM_CODES)}."
        )

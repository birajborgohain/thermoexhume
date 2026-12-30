
"""DEM acquisition utilities using the OpenTopography API."""

from pathlib import Path
import math

import pandas as pd
import rasterio
import requests

from thermoexhume.io.data_input import validate_sample_data


API_URL = "https://portal.opentopography.org/API/globaldem"

# Default API key location in the source repository
API_KEY_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "api_opentopography.txt"
)



def read_api_key(filepath: str | Path) -> str:
    """Read the OpenTopography API key from a user-specified text file.

    Parameters
    ----------
    filepath : str or pathlib.Path
        Path to the text file containing the OpenTopography API key.

    Returns
    -------
    str
        OpenTopography API key.

    Raises
    ------
    ValueError
        If the API key file path is not provided or the file is empty.
    FileNotFoundError
        If the specified API key file does not exist.
    """

    if filepath is None:
        raise ValueError(
            "OpenTopography API key file path was not provided. "
            "Please create a .txt file containing your OpenTopography "
            "API key and specify its location using 'api_key_file'."
        )

    filepath = Path(filepath)

    if filepath.suffix.lower() != ".txt":
        raise ValueError(
            "OpenTopography API key must be stored in a .txt file."
        )

    if not filepath.is_file():
        raise FileNotFoundError(
            f"OpenTopography API key file not found: {filepath}. "
            "Please create a text file containing your API key "
            "and provide its correct path."
        )

    api_key = filepath.read_text(encoding="utf-8").strip()

    if not api_key:
        raise ValueError(
            f"OpenTopography API key file is empty: {filepath}"
        )

    return api_key


def calculate_dem_bounds(
    sample_data: pd.DataFrame,
    buffer_km: float = 45.0,
) -> dict:
    """Calculate DEM bounding coordinates from sample locations.

    Parameters
    ----------
    sample_data : pandas.DataFrame
        Validated thermochronological sample data.
    buffer_km : float
        Geographic buffer around the sample distribution in kilometres.

    Returns
    -------
    dict
        South, north, west and east coordinates in decimal degrees.
    """

    validate_sample_data(sample_data)

    if buffer_km < 0:
        raise ValueError("Buffer distance must be non-negative.")

    latitude = pd.to_numeric(sample_data["latitude_dd"])
    longitude = pd.to_numeric(sample_data["longitude_dd"])

    mean_latitude = latitude.mean()

    # Approximate conversion from kilometres to degrees
    latitude_buffer = buffer_km / 111.32

    cosine_latitude = math.cos(math.radians(mean_latitude))

    if abs(cosine_latitude) < 1e-6:
        raise ValueError(
            "Longitude buffer cannot be calculated near the poles."
        )

    longitude_buffer = buffer_km / (
        111.32 * abs(cosine_latitude)
    )

    bounds = {
        "south": max(-90.0, latitude.min() - latitude_buffer),
        "north": min(90.0, latitude.max() + latitude_buffer),
        "west": max(-180.0, longitude.min() - longitude_buffer),
        "east": min(180.0, longitude.max() + longitude_buffer),
    }

    if bounds["west"] >= bounds["east"]:
        raise ValueError("Invalid longitude extent.")

    return bounds


def download_dem(
    sample_data: pd.DataFrame,
    output_path: str | Path,
    api_key_file: str | Path | None = None,
    dem_type: str = "COP30",
    buffer_km: float = 45.0,
) -> Path:
    """Download a DEM from OpenTopography for sample locations.

    Parameters
    ----------
    sample_data : pandas.DataFrame
        Thermochronological sample data.
    output_path : str or pathlib.Path
        Destination path for the downloaded GeoTIFF.
    dem_type : str
        OpenTopography DEM dataset. Default is COP30.
    buffer_km : float
        Buffer around the sample distribution in kilometres.
    
    api_key_file : str or pathlib.Path
        User-specified path to the .txt file containing the
        OpenTopography API key. Required for DEM downloading.

    Returns
    -------
    pathlib.Path
        Path to the downloaded DEM.

    Raises
    ------
    FileNotFoundError
        If the API key file does not exist.
    ValueError
        If the input data or DEM extent is invalid.
    RuntimeError
        If the API request fails or the returned file is invalid.
    """

    output_path = Path(output_path)

    if output_path.suffix.lower() not in [".tif", ".tiff"]:
        raise ValueError("Output file must have a .tif or .tiff extension.")

    api_key = read_api_key(api_key_file)

    bounds = calculate_dem_bounds(
        sample_data,
        buffer_km=buffer_km,
    )

    parameters = {
        "demtype": dem_type,
        "south": bounds["south"],
        "north": bounds["north"],
        "west": bounds["west"],
        "east": bounds["east"],
        "outputFormat": "GTiff",
        "API_Key": api_key,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Temporary file prevents an incomplete download replacing a valid DEM
    temporary_path = output_path.with_name(
        output_path.stem + ".part" + output_path.suffix
    )

    try:
        response = requests.get(
            API_URL,
            params=parameters,
            timeout=(30, 300),
        )

        response.raise_for_status()

        temporary_path.write_bytes(response.content)

        # Check that the returned file is a readable raster
        with rasterio.open(temporary_path) as src:
            if src.width == 0 or src.height == 0 or src.count < 1:
                raise RuntimeError("Downloaded DEM contains no raster data.")

        temporary_path.replace(output_path)

    except requests.RequestException as exc:
        raise RuntimeError(
            "OpenTopography DEM download failed. "
            "Check your API key, internet connection and requested extent."
        ) from exc

    except rasterio.errors.RasterioError as exc:
        raise RuntimeError(
            "OpenTopography did not return a valid GeoTIFF DEM."
        ) from exc

    finally:
        if temporary_path.exists():
            temporary_path.unlink()

    return output_path

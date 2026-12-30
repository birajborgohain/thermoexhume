
"""DEM acquisition utilities using the OpenTopography API."""

from pathlib import Path
import math

import pandas as pd
import rasterio
import requests

from thermoexhume.io.data_input import validate_sample_data


API_URL = "https://portal.opentopography.org/API/globaldem"

# Default API key location
API_KEY_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "api_key_opentopography.txt"
)




def read_api_key(filepath: str | Path | None = None) -> str:
    """Read the OpenTopography API key from a text file."""

    if filepath is None:
        filepath = API_KEY_FILE

    filepath = Path(filepath).expanduser()

    if filepath.suffix.lower() != ".txt":
        raise ValueError(
            "Invalid API key file format. "
            "Please use a .txt file containing your OpenTopography API key."
        )

    if not filepath.is_file():
        raise FileNotFoundError(
            f"""
                OpenTopography API key file was not found.

                Expected location:
                {filepath}

                How to fix:
                1. Visit https://portal.opentopography.org/login
                2. Log in to your OpenTopography account.
                3. Obtain your API key.
                4. Create a text file named api_key_opentopography.txt.
                5. Save it in src/thermoexhume/data/.
                6. Paste your API key into the file.

                You only need to create this file once.
                """
        )

    api_key = filepath.read_text(encoding="utf-8").strip()

    if not api_key:
        raise ValueError(
            f"OpenTopography API key file is empty: {filepath}\n"
            "Please paste your API key into the text file."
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
    """Download a DEM from OpenTopography for sample locations."""

    output_path = Path(output_path)

    if output_path.suffix.lower() not in [".tif", ".tiff"]:
        raise ValueError(
            "Output file must have a .tif or .tiff extension."
        )

    # Read API key
    api_key = read_api_key(api_key_file)

    # Calculate geographic extent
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

    temporary_path = output_path.with_name(
        output_path.stem + ".part" + output_path.suffix
    )

    try:
        print("Connecting to OpenTopography...")
        print(f"DEM dataset: {dem_type}")

        response = requests.get(
            API_URL,
            params=parameters,
            timeout=(30, 300),
        )

        # Handle HTTP errors
        if response.status_code in (401, 403):
            raise RuntimeError(
                "OpenTopography rejected the API key.\n"
                "Please check your API key and account at:\n"
                "https://portal.opentopography.org/login"
            )

        if response.status_code == 429:
            raise RuntimeError(
                "OpenTopography API request limit exceeded.\n"
                "Please wait before trying again or check your account limits."
            )

        if response.status_code >= 500:
            raise RuntimeError(
                "OpenTopography server is currently unavailable.\n"
                "Please try again later."
            )

        if response.status_code >= 400:
            raise RuntimeError(
                f"OpenTopography rejected the request "
                f"(HTTP {response.status_code}).\n"
                "Check the requested DEM type and geographic extent."
            )

        # Save temporary response
        temporary_path.write_bytes(response.content)

        print("Download received. Validating GeoTIFF...")

        # Validate downloaded raster
        with rasterio.open(temporary_path) as src:

            if src.width < 1 or src.height < 1 or src.count < 1:
                raise RuntimeError(
                    "Downloaded DEM contains no valid raster data."
                )

            if src.driver != "GTiff":
                raise RuntimeError(
                    "Downloaded file is not a valid GeoTIFF."
                )

        # Replace destination only after successful validation
        temporary_path.replace(output_path)

        print("DEM download completed successfully.")
        print(f"Output: {output_path}")

    except requests.exceptions.Timeout as exc:
        raise RuntimeError(
            "OpenTopography request timed out.\n"
            "Check your internet connection or try again later."
        ) from exc

    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            "Could not connect to OpenTopography.\n"
            "Check your internet connection and try again."
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(
            "An error occurred during the OpenTopography request.\n"
            "Please check your internet connection and try again."
        ) from exc

    except rasterio.errors.RasterioError as exc:
        raise RuntimeError(
            "OpenTopography did not return a valid GeoTIFF DEM.\n"
            "Check the requested extent, DEM availability and API response."
        ) from exc

    finally:
        if temporary_path.exists():
            temporary_path.unlink()

    return output_path


"""Calculate thermochronological local relief from a DEM."""

import math

import numpy as np
import pandas as pd
import rasterio
from pyproj import CRS, Transformer
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from scipy.signal import fftconvolve

from .constants import DEFAULT_CLOSURE_DEPTHS_KM


def _create_circular_kernel(
    radius_m: float,
    pixel_width_m: float,
    pixel_height_m: float,
) -> np.ndarray:
    """Create a circular neighbourhood kernel in map-distance units."""

    radius_pixels_x = math.ceil(radius_m / pixel_width_m)
    radius_pixels_y = math.ceil(radius_m / pixel_height_m)

    x = np.arange(-radius_pixels_x, radius_pixels_x + 1) * pixel_width_m
    y = np.arange(-radius_pixels_y, radius_pixels_y + 1) * pixel_height_m

    xx, yy = np.meshgrid(x, y)

    return (xx**2 + yy**2 <= radius_m**2).astype(np.float64)


def _calculate_focal_mean(
    dem: np.ndarray,
    kernel: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Calculate circular focal mean while ignoring NoData pixels."""

    valid = np.isfinite(dem)
    values = np.where(valid, dem, 0.0)

    elevation_sum = fftconvolve(values, kernel, mode="same")
    valid_count = fftconvolve(
        valid.astype(np.float64),
        kernel,
        mode="same",
    )

    with np.errstate(invalid="ignore", divide="ignore"):
        mean_elevation = elevation_sum / valid_count

    mean_elevation[valid_count <= 0] = np.nan

    return mean_elevation, valid_count


def _estimate_utm_crs(
    longitude: np.ndarray,
    latitude: np.ndarray,
) -> CRS:
    """Estimate a UTM CRS from the centre of the sample distribution."""

    mean_lon = float(np.mean(longitude))
    mean_lat = float(np.mean(latitude))

    if not -180 <= mean_lon <= 180:
        raise ValueError("Longitude must be between -180 and 180 degrees.")

    if not -80 <= mean_lat <= 84:
        raise ValueError(
            "Automatic UTM selection is only supported between "
            "80 degrees south and 84 degrees north. "
            "Please specify target_crs explicitly."
        )

    zone = int(math.floor((mean_lon + 180) / 6)) + 1
    zone = min(max(zone, 1), 60)

    epsg = (32600 if mean_lat >= 0 else 32700) + zone

    return CRS.from_epsg(epsg)


def calculate_local_relief(
    dem_path,
    sample_data: pd.DataFrame,
    systems: list[str] | tuple[str, ...] | None = None,
    closure_depths_km: dict | None = None,
    system_column: str = "system_code",
    output_column: str = "delta_h_m",
    target_crs=None,
    resolution: float = 30.0,
) -> pd.DataFrame:
    """Calculate local relief at thermochronological sample locations.

    Parameters
    ----------
    dem_path : str or pathlib.Path
        Input DEM GeoTIFF.
    sample_data : pandas.DataFrame
        Sample data containing latitude_dd, longitude_dd and
        the specified system_column.
    systems : list or tuple of str, optional
        Systems to calculate. If None, all systems in sample_data
        are processed automatically.
    closure_depths_km : dict, optional
        Closure depths in kilometres. Uses package defaults if None.
    system_column : str, optional
        Column containing thermochronological system codes or names.
    output_column : str, optional
        Name of the calculated local-relief column.
    target_crs : str, int or pyproj.CRS, optional
        Target projected CRS. If None, geographic DEMs are
        automatically projected to a UTM zone estimated from
        the sample coordinates. Existing projected DEMs retain
        their original CRS.
    resolution : float, optional
        Pixel resolution in metres for virtual reprojection.
        Default is 30 metres.

    Returns
    -------
    pandas.DataFrame
        Copy of sample_data with sample_elevation_m,
        mean_elevation_m and local-relief values.
    """

    required_columns = {
        "latitude_dd",
        "longitude_dd",
        system_column,
    }

    missing = required_columns.difference(sample_data.columns)

    if missing:
        raise ValueError(
            f"Missing required sample columns: {sorted(missing)}"
        )

    if sample_data.empty:
        raise ValueError("Sample data cannot be empty.")

    if not np.isfinite(resolution) or resolution <= 0:
        raise ValueError("resolution must be positive and finite.")

    depths = (
        DEFAULT_CLOSURE_DEPTHS_KM.copy()
        if closure_depths_km is None
        else {
            str(key).strip().upper(): float(value)
            for key, value in closure_depths_km.items()
        }
    )

    code_to_name = {
        1: "AHE",
        2: "AFT",
        3: "ZHE",
        4: "ZFT",
        5: "ARAR",
    }

    def normalize_system(value):
        if pd.isna(value):
            raise ValueError("Sample contains a missing system identifier.")

        if isinstance(value, (int, float, np.integer, np.floating)):
            if not float(value).is_integer():
                raise ValueError(f"Invalid system code: {value}")

            value = int(value)

            if value not in code_to_name:
                raise ValueError(f"Unknown system code: {value}")

            return code_to_name[value]

        name = str(value).strip().upper()

        if name not in depths:
            raise ValueError(
                f"Unknown thermochronological system: {value}"
            )

        return name

    result = sample_data.copy()

    system_names = result[system_column].map(normalize_system)

    if systems is None:
        selected_systems = list(dict.fromkeys(system_names.tolist()))
    else:
        selected_systems = list(
            dict.fromkeys(normalize_system(system) for system in systems)
        )

    if not selected_systems:
        raise ValueError("At least one thermochronological system is required.")

    for system in selected_systems:
        if system not in depths:
            raise ValueError(
                f"No closure depth is defined for {system}."
            )

        if not np.isfinite(depths[system]) or depths[system] <= 0:
            raise ValueError(
                f"Closure depth for {system} must be positive and finite."
            )

    result["sample_elevation_m"] = np.nan
    result["mean_elevation_m"] = np.nan
    result[output_column] = np.nan

    latitude = pd.to_numeric(
        result["latitude_dd"], errors="raise"
    ).to_numpy(dtype=float)

    longitude = pd.to_numeric(
        result["longitude_dd"], errors="raise"
    ).to_numpy(dtype=float)

    if (
        not np.all(np.isfinite(latitude))
        or not np.all(np.isfinite(longitude))
    ):
        raise ValueError("Sample coordinates must be finite.")

    if (
        np.any((latitude < -90) | (latitude > 90))
        or np.any((longitude < -180) | (longitude > 180))
    ):
        raise ValueError("Sample coordinates are outside valid geographic ranges.")

    with rasterio.open(dem_path) as source:

        if source.crs is None:
            raise ValueError("DEM does not have a valid CRS.")

        source_crs = CRS.from_user_input(source.crs)

        # Determine the processing CRS.
        if target_crs is not None:
            processing_crs = CRS.from_user_input(target_crs)

        elif source_crs.is_geographic:
            processing_crs = _estimate_utm_crs(
                longitude,
                latitude,
            )

        else:
            processing_crs = source_crs

        if processing_crs.is_geographic:
            raise ValueError(
                "Local-relief calculations require a projected CRS "
                "with linear map units. Please specify a projected target_crs."
            )

        print(f"Input DEM CRS: {source_crs}")
        print(f"Processing DEM CRS: {processing_crs}")

        # Keep the VRT open throughout all raster calculations.
        vrt_options = {
            "crs": processing_crs,
            "resampling": Resampling.bilinear,
        }

        if source_crs != processing_crs:
            vrt_options["resolution"] = resolution

        with WarpedVRT(source, **vrt_options) as src:

            print(f"Processing resolution: {src.res}")

            # Convert Rasterio CRS to PyProj CRS to access axis information.
            projected_crs = CRS.from_user_input(src.crs)

            unit_factor = (
                projected_crs.axis_info[0].unit_conversion_factor
            )

            if unit_factor is None or not np.isfinite(unit_factor):
                raise ValueError(
                    "Could not determine the DEM linear unit conversion."
                )

            pixel_width_m = abs(src.transform.a) * unit_factor
            pixel_height_m = abs(src.transform.e) * unit_factor

            if pixel_width_m <= 0 or pixel_height_m <= 0:
                raise ValueError("Invalid DEM pixel dimensions.")

            dem = (
                src.read(1, masked=True)
                .astype(np.float64)
                .filled(np.nan)
            )

            transformer = Transformer.from_crs(
                "EPSG:4326",
                src.crs,
                always_xy=True,
            )

            sample_x, sample_y = transformer.transform(
                longitude,
                latitude,
            )

            sample_x = np.asarray(sample_x)
            sample_y = np.asarray(sample_y)

            if (
                not np.all(np.isfinite(sample_x))
                or not np.all(np.isfinite(sample_y))
            ):
                raise ValueError(
                    "Could not transform all sample coordinates."
                )

            rows, cols = rasterio.transform.rowcol(
                src.transform,
                sample_x,
                sample_y,
            )

            rows = np.asarray(rows)
            cols = np.asarray(cols)

            inside = (
                (rows >= 0)
                & (rows < src.height)
                & (cols >= 0)
                & (cols < src.width)
            )

            if not np.all(inside):
                bad = result.index[~inside].tolist()
                raise ValueError(
                    f"Samples outside DEM extent: {bad}"
                )

            sample_elevations = dem[rows, cols]

            if not np.all(np.isfinite(sample_elevations)):
                bad = result.index[
                    ~np.isfinite(sample_elevations)
                ].tolist()

                raise ValueError(
                    f"Sample locations contain NoData DEM pixels: {bad}"
                )

            result["sample_elevation_m"] = sample_elevations

            # Calculate relief separately for each selected system.
            for system in selected_systems:

                positions = np.flatnonzero(
                    system_names.to_numpy() == system
                )

                if len(positions) == 0:
                    print(f"{system}: no matching samples; skipped.")
                    continue

                closure_depth = depths[system]
                radius_m = math.pi * closure_depth * 1000.0

                kernel = _create_circular_kernel(
                    radius_m=radius_m,
                    pixel_width_m=pixel_width_m,
                    pixel_height_m=pixel_height_m,
                )

                mean_dem, valid_count = _calculate_focal_mean(
                    dem,
                    kernel,
                )

                expected_count = kernel.sum()

                local_means = mean_dem[
                    rows[positions],
                    cols[positions],
                ]

                local_counts = valid_count[
                    rows[positions],
                    cols[positions],
                ]

                complete = (
                    np.isclose(
                        local_counts,
                        expected_count,
                        rtol=0,
                        atol=1e-5,
                    )
                    & np.isfinite(local_means)
                )

                if not np.all(complete):
                    bad_positions = positions[~complete]
                    bad_indices = result.index[bad_positions].tolist()

                    raise ValueError(
                        f"Incomplete DEM neighbourhood for {system} "
                        f"at sample indices {bad_indices}. "
                        "Download a larger DEM buffer or use a smaller "
                        "closure depth."
                    )

                result.iloc[
                    positions,
                    result.columns.get_loc("mean_elevation_m"),
                ] = local_means

                relief = sample_elevations[positions] - local_means

                result.iloc[
                    positions,
                    result.columns.get_loc(output_column),
                ] = relief

                print(
                    f"{system}: "
                    f"closure depth = {closure_depth:.2f} km, "
                    f"radius = {radius_m / 1000:.2f} km, "
                    f"samples = {len(positions)}"
                )

    return result


import matplotlib.pyplot as plt
import rasterio
from rasterio.plot import plotting_extent
from pyproj import Transformer, CRS
from matplotlib.ticker import FormatStrFormatter
from .map_elements import add_map_elements
from .styles import SYSTEM_STYLES



def plot_dem_with_samples(
    dem_path,
    sample_data,
    figsize=(12, 10),
    cmap="terrain",
    sample_color="red",
    sample_size=45,
    show_system_symbols=True,
    title="DEM and Thermochronological Sample Locations",
):
    """
    Display a DEM with thermochronological sample locations.

    Parameters
    ----------
    dem_path : str or pathlib.Path
        Path to the downloaded DEM GeoTIFF.
    sample_data : pandas.DataFrame
        Sample data containing latitude_dd and longitude_dd.
    figsize : tuple, optional
        Figure dimensions.
    cmap : str, optional
        Matplotlib colormap for elevation.
    sample_color : str, optional
        Common marker colour for all thermochronological systems.
        sample_size : int, optional
        Marker size.
    show_system_symbols : bool, optional
        If True, display different marker symbols for each
        thermochronological system. If False, use a common
        circular marker. Default is True.
    title : str, optional
        Plot title.

    Returns
    -------
    fig, ax
        Matplotlib figure and axes.
    """

    required_columns = [
        "latitude_dd",
        "longitude_dd",
        "system_code",
    ]

    missing = [
        col for col in required_columns
        if col not in sample_data.columns
    ]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    valid_codes = set(SYSTEM_STYLES)

    unknown_codes = set(sample_data["system_code"].dropna().unique()) - valid_codes

    if sample_data["system_code"].isna().any() or unknown_codes:
        raise ValueError(
            f"Invalid or missing system codes. "
            f"Expected codes: {sorted(valid_codes)}. "
            f"Unknown codes: {unknown_codes}"
        )

    with rasterio.open(dem_path) as src:
        dem = src.read(1, masked=True)
        dem_crs = CRS.from_user_input(src.crs)
        extent = plotting_extent(dem, src.transform)

        transformer = Transformer.from_crs(
            "EPSG:4326",
            dem_crs,
            always_xy=True,
        )

        sample_x, sample_y = transformer.transform(
            sample_data["longitude_dd"].to_numpy(),
            sample_data["latitude_dd"].to_numpy(),
        )

    fig, ax = plt.subplots(figsize=figsize)

    image = ax.imshow(
        dem,
        extent=extent,
        origin="upper",
        cmap=cmap,
    )

    if show_system_symbols:

        # Different marker symbols for each thermochronological system
        for code, style in SYSTEM_STYLES.items():

            mask = sample_data["system_code"] == code

            if mask.any():
                ax.scatter(
                    sample_x[mask.to_numpy()],
                    sample_y[mask.to_numpy()],
                    marker=style["marker"],
                    s=sample_size,
                    color=sample_color,
                    edgecolor="black",
                    linewidth=0.7,
                    label=style["name"],
                    zorder=3,
                )

    else:

        # Use a common circular marker for all samples
        ax.scatter(
            sample_x,
            sample_y,
            marker="o",
            s=sample_size,
            color=sample_color,
            edgecolor="black",
            linewidth=0.7,
            label="Thermochronological samples",
            zorder=3,
        )



    cbar = fig.colorbar(image, ax=ax, shrink=0.75, pad=0.03)
    cbar.set_label("Elevation (m)", fontsize=12)

    if dem_crs.is_projected:
        x_unit = dem_crs.axis_info[0].unit_name
        y_unit = dem_crs.axis_info[1].unit_name
        ax.set_xlabel(f"Easting ({x_unit})")
        ax.set_ylabel(f"Northing ({y_unit})")
    else:
        ax.set_xlabel("Longitude (degrees)")
        ax.set_ylabel("Latitude (degrees)")

        ax.xaxis.set_major_formatter(FormatStrFormatter("%.1f"))
        ax.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))

    ax.set_title(title, fontsize=14)
    ax.legend(loc="upper right")
    ax.grid(alpha=0.3, linestyle="--")

    plt.tight_layout()

    # Add standard cartographic elements
    add_map_elements(ax, dem_crs)
    
    plt.show()

    return fig, ax

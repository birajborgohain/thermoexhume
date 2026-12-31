
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import rasterio
from rasterio.plot import plotting_extent
from pyproj import Transformer, CRS
from adjustText import adjust_text

from .map_elements import add_map_elements
from .styles import SYSTEM_STYLES


def plot_dem_with_samples_system_age(
    dem_path,
    sample_data,
    figsize=(14, 10),
    cmap="terrain",
    sample_color="red",
    sample_size=40,
    show_system_symbols=True,
    show_system_names=False,
    label_fontsize=8,
    label_color="black",
    age_decimal_places=1,
    title="DEM with Thermochronological Sample Ages",
):
    """
    Display a DEM with thermochronological sample locations and age labels.

    Parameters
    ----------
    dem_path : str or pathlib.Path
        Path to the DEM GeoTIFF.
    sample_data : pandas.DataFrame
        Sample data containing latitude_dd, longitude_dd,
        age_Ma and system_code.
    figsize : tuple
        Figure dimensions.
    cmap : str
        DEM colour map.
    sample_color : str
        Common sample marker colour.
    sample_size : float
        Sample marker size.
    show_system_symbols : bool
        If True, display different marker symbols for each
        thermochronological system using SYSTEM_STYLES.
        If False, display all samples using a common marker.
    label_fontsize : int
        Font size for sample age labels.
    label_color : str
        Colour of sample age labels.
    age_decimal_places : int
        Number of decimal places in age labels.
    title : str
        Plot title.

    Returns
    -------
    fig, ax
        Matplotlib figure and axes.
    """

    required_columns = [
        "latitude_dd",
        "longitude_dd",
        "age_Ma",
        "system_code",
    ]

    missing = [
        col for col in required_columns
        if col not in sample_data.columns
    ]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # Read DEM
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

    # Plot DEM
    image = ax.imshow(
        dem,
        extent=extent,
        origin="upper",
        cmap=cmap,
    )

    # --------------------------------------------------
    # Plot sample locations
    # --------------------------------------------------

    if show_system_symbols:

        for code, style in SYSTEM_STYLES.items():

            mask = sample_data["system_code"].to_numpy() == code

            if not mask.any():
                continue

            ax.scatter(
                sample_x[mask],
                sample_y[mask],
                marker=style["marker"],
                color=sample_color,
                edgecolor="black",
                linewidth=0.7,
                s=sample_size,
                label=style["name"],
                zorder=3,
            )

        ax.legend(
            title="Thermochronological system",
            loc="best",
            frameon=True,
        )

    else:

        ax.scatter(
            sample_x,
            sample_y,
            marker="o",
            color=sample_color,
            edgecolor="black",
            linewidth=0.7,
            s=sample_size,
            label="Thermochronological samples",
            zorder=3,
        )

        ax.legend(
            loc="best",
            frameon=True,
        )

    # --------------------------------------------------
    # Add age labels
    # --------------------------------------------------

    system_names = {
        code: style["name"]
        for code, style in SYSTEM_STYLES.items()
    }

    texts = []

    for x, y, system_code, age in zip(
        sample_x,
        sample_y,
        sample_data["system_code"],
        sample_data["age_Ma"],
    ):

        if show_system_names:
            system = system_names.get(int(system_code), "Unknown")
            label = f"{system} {age:.{age_decimal_places}f}"
        else:
            label = f"{age:.{age_decimal_places}f}"

        text = ax.text(
            x,
            y,
            label,
            fontsize=label_fontsize,
            color=label_color,
            ha="left",
            va="bottom",
            zorder=4,
        )

        texts.append(text)

    # Automatically adjust labels to prevent overlap
    if texts:
        adjust_text(
            texts,
            x=sample_x,
            y=sample_y,
            ax=ax,

            # Increase spacing between labels
            expand=(1.5, 1.8),

            # Repulsion between labels and sample points
            force_text=(1.0, 1.5),
            force_static=(1.0, 1.5),

            # Gentle attraction towards original sample locations
            force_pull=(0.05, 0.1),

            # More iterations for crowded sample locations
            iter_lim=1000,

            # Keep labels inside the plotting area
            ensure_inside_axes=True,

            # Draw connecting lines between labels and samples
            arrowprops=dict(
                arrowstyle="-",
                color="gray",
                lw=0.5,
                alpha=0.7,
            ),
        )
    # --------------------------------------------------
    # Colour bar
    # --------------------------------------------------

    cbar = fig.colorbar(image, ax=ax, shrink=0.75, pad=0.03)
    cbar.set_label("Elevation (m)", fontsize=12)

    # --------------------------------------------------
    # Coordinate labels
    # --------------------------------------------------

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
    ax.grid(alpha=0.3, linestyle="--")

    plt.tight_layout()

    # Add standard cartographic elements
    add_map_elements(ax, dem_crs)

    plt.show()

    return fig, ax


import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import rasterio
from rasterio.plot import plotting_extent
from pyproj import Transformer, CRS
from adjustText import adjust_text
from .map_elements import add_map_elements

def plot_dem_with_samples_system_age(
    dem_path,
    sample_data,
    figsize=(14, 10),
    cmap="terrain",
    sample_color="red",
    sample_size=40,
    label_fontsize=8,
    label_color="black",
    age_decimal_places=1,
    title="DEM with Thermochronological Sample Ages",
):
    """
    Display a DEM with sample locations labelled by thermochronometer
    system and age.

    Required sample_data columns:
        latitude_dd, longitude_dd, age_Ma, system_code

    System codes:
        1 = AHe
        2 = AFT
        3 = ZHe
        4 = ZFT
        5 = Muscovite Ar/Ar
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

    system_names = {
        1: "AHe",
        2: "AFT",
        3: "ZHe",
        4: "ZFT",
        5: "Ar/Ar",
    }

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

    ax.scatter(
        sample_x,
        sample_y,
        color=sample_color,
        edgecolor="black",
        linewidth=0.7,
        s=sample_size,
        zorder=3,
    )

    # Add system and age labels near sample points
    # for x, y, system_code, age in zip(
    #     sample_x,
    #     sample_y,
    #     sample_data["system_code"],
    #     sample_data["age_Ma"],
    # ):
    #     system = system_names.get(int(system_code), "Unknown")
    #     label = f"{system} {age:.{age_decimal_places}f} Ma"

    #     ax.annotate(
    #         label,
    #         (x, y),
    #         xytext=(5, 5),
    #         textcoords="offset points",
    #         fontsize=label_fontsize,
    #         color=label_color,
    #         zorder=4,
    #     )

    texts = []

    for x, y, system_code, age in zip(
        sample_x,
        sample_y,
        sample_data["system_code"],
        sample_data["age_Ma"],
    ):
        system = system_names.get(int(system_code), "Unknown")
        label = f"{system} {age:.1f}"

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

    # Automatically adjust labels to reduce overlap
    adjust_text(
        texts,
        ax=ax,
        expand=(1.2, 1.4),
        force_text=(0.5, 0.8),
        force_static=(0.5, 0.8),
        max_iter=200,
        arrowprops=dict(
            arrowstyle="-",
            color="gray",
            lw=0.5,
        ),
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
    ax.grid(alpha=0.3, linestyle="--")

    plt.tight_layout()

    # Add standard cartographic elements
    add_map_elements(ax, dem_crs)
    
    plt.show()

    return fig, ax

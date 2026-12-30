
import numpy as np
from pyproj import CRS, Geod


def _nice_distance(distance_m):
    """Return a rounded, readable scale-bar distance in metres."""
    exponent = np.floor(np.log10(distance_m))
    fraction = distance_m / (10 ** exponent)

    if fraction >= 5:
        nice = 5
    elif fraction >= 2:
        nice = 2
    else:
        nice = 1

    return nice * (10 ** exponent)


def add_scale_bar(ax, crs, location=(0.08, 0.06),
                  fraction=0.20, linewidth=3, fontsize=9):
    """
    Add a scale bar to a map.

    Supports projected and geographic coordinate systems.
    """

    crs = CRS.from_user_input(crs)

    xlim = ax.get_xlim()
    ylim = ax.get_ylim()

    x_range = abs(xlim[1] - xlim[0])
    y_range = abs(ylim[1] - ylim[0])

    x_start = min(xlim) + location[0] * x_range
    y_start = min(ylim) + location[1] * y_range

    if crs.is_projected:
        # Convert map coordinate units to metres
        metres_per_unit = crs.axis_info[0].unit_conversion_factor

        available_distance = x_range * fraction * metres_per_unit
        scale_distance_m = _nice_distance(available_distance)
        scale_length = scale_distance_m / metres_per_unit

    else:
        # Calculate distance geodesically for geographic coordinates
        geod = crs.get_geod()

        centre_lat = (ylim[0] + ylim[1]) / 2
        available_distance = (
            geod.inv(
                x_start,
                centre_lat,
                x_start + x_range * fraction,
                centre_lat,
            )[2]
        )

        scale_distance_m = _nice_distance(available_distance)

        # Convert the selected ground distance to longitude difference
        end_lon, _, _ = geod.fwd(
            x_start,
            centre_lat,
            90,
            scale_distance_m,
        )

        scale_length = end_lon - x_start

    # Draw scale bar
    ax.plot(
        [x_start, x_start + scale_length],
        [y_start, y_start],
        color="black",
        linewidth=linewidth,
        solid_capstyle="butt",
        zorder=10,
    )

    # End markers
    ax.plot(
        [x_start, x_start + scale_length],
        [y_start, y_start],
        "|",
        color="black",
        markersize=9,
        zorder=11,
    )

    # Label
    if scale_distance_m >= 1000:
        label = f"{scale_distance_m / 1000:g} km"
    else:
        label = f"{scale_distance_m:g} m"

    ax.text(
        x_start + scale_length / 2,
        y_start + 0.015 * y_range,
        label,
        ha="center",
        va="bottom",
        fontsize=fontsize,
        color="black",
        zorder=11,
    )


def add_north_arrow(ax, location=(0.93, 0.90), fontsize=12):
    """Add a north arrow in the upper-right corner of a map."""

    ax.annotate(
        "N",
        xy=location,
        xytext=(location[0], location[1] - 0.10),
        xycoords="axes fraction",
        textcoords="axes fraction",
        ha="center",
        va="center",
        fontsize=fontsize,
        fontweight="bold",
        arrowprops=dict(
            facecolor="black",
            edgecolor="black",
            width=2,
            headwidth=9,
            headlength=10,
        ),
        zorder=12,
    )


def add_map_elements(ax, crs):
    """Add standard cartographic elements to a map."""

    add_scale_bar(ax, crs)
    add_north_arrow(ax)

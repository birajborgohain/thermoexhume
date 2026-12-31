"""Constants used for thermochronological local-relief calculations."""

import math


# Default closure depths in kilometres.
DEFAULT_CLOSURE_DEPTHS_KM = {
    "AHE": 1.6,
    "AFT": 3.7,
    "ZHE": 6.2,
    "ZFT": 9.5,
    "ARAR": 13.0,
}


def calculate_required_buffer_km(
    systems,
    closure_depths_km=None,
    safety_margin_km=3.0,
):
    """
    Calculate the DEM buffer required for selected thermochronological systems.

    The circular neighbourhood radius is calculated as:

        radius = pi * closure_depth

    Parameters
    ----------
    systems : list or tuple of str
        Thermochronological systems, e.g. ["AFT", "ZFT"].

    closure_depths_km : dict, optional
        Custom closure depths in kilometres. If None, default values are used.

    safety_margin_km : float, optional
        Additional buffer beyond the largest circular neighbourhood.

    Returns
    -------
    float
        Required DEM buffer in kilometres.
    """
    if not systems:
        raise ValueError("At least one thermochronological system is required.")

    if safety_margin_km < 0:
        raise ValueError("safety_margin_km cannot be negative.")

    depths = (
        DEFAULT_CLOSURE_DEPTHS_KM
        if closure_depths_km is None
        else {key.upper(): value for key, value in closure_depths_km.items()}
    )

    selected_depths = []

    for system in systems:
        system_name = str(system).strip().upper()

        if system_name not in depths:
            raise ValueError(
                f"Unknown thermochronological system: {system}. "
                f"Available systems: {list(depths)}"
            )

        depth = float(depths[system_name])

        if depth <= 0:
            raise ValueError(
                f"Closure depth for {system_name} must be positive."
            )

        selected_depths.append(depth)

    largest_radius_km = math.pi * max(selected_depths)

    return largest_radius_km + float(safety_margin_km)

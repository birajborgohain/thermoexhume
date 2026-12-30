
"""
Common plotting styles for ThermoExhume.
"""

# Thermochronological system names
SYSTEM_NAMES = {
    1: "AHe",
    2: "AFT",
    3: "ZHe",
    4: "ZFT",
    5: "Muscovite Ar/Ar",
}

# Marker symbols for each thermochronological system
SYSTEM_MARKERS = {
    1: "o",  # AHe: Circle
    2: "s",  # AFT: Square
    3: "^",  # ZHe: Triangle
    4: "D",  # ZFT: Diamond
    5: "*",  # Muscovite Ar/Ar: Star
}

# Combined plotting style
SYSTEM_STYLES = {
    code: {
        "name": SYSTEM_NAMES[code],
        "marker": SYSTEM_MARKERS[code],
    }
    for code in SYSTEM_NAMES
}

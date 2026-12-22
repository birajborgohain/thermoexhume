# Local Relief Correction

ThermoExhume estimates thermochronometer-specific local relief corrections from DEM-derived topography.

The correction is defined as:

$$
\Delta h = h-h_{\mathrm{avg}}
$$

where h is the sample elevation and h_avg is the mean elevation of the surrounding topography.

The circular neighbourhood radius is related to the estimated closure depth:

$$
r = \pi z_c
$$

The methodology follows van der Beek and Schildgen (2023).

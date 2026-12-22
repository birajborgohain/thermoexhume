# ThermoExhume

**A Python package for DEM-based local relief correction and thermochronological exhumation-rate modelling.**

ThermoExhume is an open-source scientific Python package designed to integrate digital elevation model (DEM) analysis with thermochronological modelling. It provides a reproducible workflow for estimating thermochronometer-specific local relief corrections and calculating steady-state vertical exhumation rates.

## What is ThermoExhume?

ThermoExhume integrates two principal components:

1. **Local relief correction:** Estimation of thermochronometer-specific local relief corrections from DEM-derived topography.
2. **Exhumation-rate modelling:** Calculation of steady-state vertical exhumation rates using thermochronometric ages and thermal modelling.

The local relief correction follows the approach described by van der Beek and Schildgen (2023).

## Key capabilities

- DEM loading and spatial validation.
- Thermochronometer-specific circular neighbourhood generation.
- Calculation of surrounding mean elevations.
- Estimation of local relief corrections (\(\Delta h\)).
- Extraction of relief corrections at thermochronological sample locations.
- Thermochronological exhumation-rate modelling.
- Scientific maps, plots, and data export.

## Documentation

Explore the ThermoExhume documentation:

```{toctree}
:maxdepth: 2
:caption: Getting started

getting_started/index
```

```{toctree}
:maxdepth: 2
:caption: Scientific background

scientific_background/index
```

```{toctree}
:maxdepth: 2
:caption: User guide

user_guide/index
```

```{toctree}
:maxdepth: 2
:caption: Examples and tutorials

tutorials/index
```

```{toctree}
:maxdepth: 2
:caption: API reference

api/index
```

```{toctree}
:maxdepth: 2
:caption: Help and development

development/index
```

## Project status

ThermoExhume is currently under active development. Its scientific methods, software architecture, and computational workflows are being developed and tested.

## Reference

van der Beek, P. and Schildgen, T. F. (2023). Short communication: age2exhume – a MATLAB/Python script to calculate steady-state vertical exhumation rates from thermochronometric ages and application to the Himalaya. *Geochronology*, 5, 35–49.

https://doi.org/10.5194/gchron-5-35-2023
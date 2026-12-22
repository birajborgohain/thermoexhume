# ThermoExhume: Software Architecture and Development

## 1. Overview

ThermoExhume is designed as a modular Python package for DEM-based local relief correction and thermochronological exhumation-rate modelling.

The package architecture separates input/output operations, DEM processing, local relief calculations, thermochronological modelling, and scientific visualization into independent modules. This modular structure will facilitate testing, maintenance, reproducibility, and collaborative development.

The computational workflow will integrate the individual modules through a central workflow interface.

## 2. Package architecture

The proposed directory structure is:

```text
thermoexhume/
│
├── src/
│   └── thermoexhume/
│       ├── __init__.py
│       ├── config.py
│       ├── workflow.py
│       │
│       ├── io/
│       │   ├── __init__.py
│       │   ├── data_input.py
│       │   └── data_output.py
│       │
│       ├── relief/
│       │   ├── __init__.py
│       │   ├── dem.py
│       │   ├── circular_window.py
│       │   ├── delta_h_calculation.py
│       │   └── sampling.py
│       │
│       ├── exhumation/
│       │   ├── __init__.py
│       │   ├── kinetics.py
│       │   └── age2exhume.py
│       │
│       └── plotting/
│           ├── __init__.py
│           ├── maps.py
│           └── figures.py
│
├── tests/
│   ├── test_data_input.py
│   ├── test_dem.py
│   ├── test_circular_window.py
│   ├── test_delta_h_calculation.py
│   ├── test_sampling.py
│   └── test_age2exhume.py
│
├── examples/
│
├── doc/
│   ├── source/
│   └── requirements.txt
│
├── README.md
├── pyproject.toml
└── .gitignore
```

## 3. Module descriptions and responsibilities

### 3.1 Configuration

**Module:** `config.py`

Defines the general configuration and model parameters used throughout ThermoExhume.

Responsibilities:

- Define thermochronological system codes and corresponding system names.
- Store thermochronometer-specific closure temperatures.
- Define estimated closure depths and circular neighbourhood radii.
- Store thermal model parameters and default computational settings.
- Maintain consistent parameter definitions across the package.

### 3.2 Input and output operations

**Directory:** `io/`

#### `data_input.py`

Handles reading and validation of input datasets.

Responsibilities:

- Read thermochronological sample data from CSV files.
- Check mandatory column names and data types.
- Validate geographic coordinates, elevations, ages, and age uncertainties.
- Check consistency between thermochronological system names and numerical codes.
- Preserve optional metadata such as `sample_code`, `sample_type`, and `Reference`.
- Return validated Pandas DataFrames.

#### `data_output.py`

Handles exporting computational results.

Responsibilities:

- Export processed sample datasets as CSV files.
- Save calculated local relief corrections.
- Export exhumation-rate results.
- Save derived raster datasets and other supported outputs.

### 3.3 DEM processing and local relief calculations

**Directory:** `relief/`

This component handles DEM processing and the calculation of thermochronometer-specific local relief corrections.

#### `dem.py`

Responsible for reading and validating digital elevation models.

Responsibilities:

- Read DEM GeoTIFF files using Rasterio.
- Extract spatial reference information, resolution, extent, and NoData values.
- Check coordinate reference systems and spatial coverage.
- Prepare DEM data for subsequent spatial calculations.

#### `circular_window.py`

Responsible for defining circular spatial neighbourhoods used in local relief calculations.

Responsibilities:

- Generate circular moving-window masks.
- Convert neighbourhood radii from metres to DEM pixel dimensions.
- Define thermochronometer-specific circular neighbourhoods.
- Support different DEM resolutions and neighbourhood sizes.

#### `delta_h_calculation.py`

Responsible for calculating mean elevation and local relief correction (\(\Delta h\)) from DEM-derived topography.

Responsibilities:

- Calculate mean elevation within thermochronometer-specific circular neighbourhoods.
- Handle NoData values during neighbourhood calculations.
- Calculate local relief corrections using the difference between sample elevation and surrounding mean elevation.

The local relief correction is defined as:

$$
\Delta h = h-h_{\mathrm{avg}}
$$

where \(h\) represents the sample elevation and \(h_{\mathrm{avg}}\) represents the mean elevation of the surrounding topography.

The calculated correction is expressed in metres.

#### `sampling.py`

Responsible for extracting DEM-derived information at thermochronological sample locations.

Responsibilities:

- Associate sample coordinates with DEM pixels.
- Extract sample elevation and mean neighbourhood elevation.
- Extract corresponding local relief corrections.
- Associate calculated corrections with individual thermochronological systems.
- Handle multiple thermochronological age determinations from the same sample location.

### 3.4 Thermochronological exhumation modelling

**Directory:** `exhumation/`

This component handles thermochronometric kinetic parameters and steady-state exhumation-rate calculations.

#### `kinetics.py`

Defines thermochronometer-specific kinetic parameters.

Responsibilities:

- Store activation energies and frequency factors.
- Define initial closure-temperature estimates.
- Maintain system-specific kinetic parameter definitions.
- Provide consistent parameter inputs to the thermal modelling routines.

#### `age2exhume.py`

Implements the age2exhume thermal modelling approach described by van der Beek and Schildgen (2023).

Responsibilities:

- Calculate steady-state vertical exhumation rates from thermochronometric ages.
- Incorporate sample elevations and local relief corrections.
- Apply thermochronometer-specific kinetic parameters.
- Perform thermal calculations and iterative closure-temperature estimation.
- Return calculated exhumation rates and relevant convergence diagnostics.

The implementation will initially preserve the equations and numerical methodology of the original age2exhume approach. Scientific modifications and improvements will be evaluated separately through validation and comparison with the original implementation.

### 3.5 Scientific visualization

**Directory:** `plotting/`

#### `maps.py`

Responsible for spatial visualization.

Responsibilities:

- Display DEMs and topographic relief.
- Plot thermochronological sample locations.
- Visualize spatial distributions of local relief corrections.
- Display spatial distributions of calculated exhumation rates.

#### `figures.py`

Responsible for generating scientific plots.

Responsibilities:

- Plot thermochronometric ages and associated uncertainties.
- Compare thermochronological systems.
- Visualize local relief corrections.
- Present exhumation-rate results and model comparisons.

### 3.6 Workflow integration

**Module:** `workflow.py`

Provides the central interface for integrating individual ThermoExhume components.

Responsibilities:

- Coordinate input-data loading and validation.
- Initialize DEM processing.
- Run circular neighbourhood and local relief calculations.
- Extract sample-specific relief corrections.
- Execute thermochronological exhumation modelling.
- Generate and export final results.

The workflow module will allow users to execute the complete modelling process without manually calling every individual module.

## 4. Development and testing strategy

Development will proceed incrementally, with each module implemented and tested independently before integration into the complete workflow.

| Stage | Module | Development objective |
|---|---|---|
| 1 | `io/data_input.py` | Implement CSV reading and input-data validation. |
| 2 | `relief/dem.py` | Implement DEM reading and spatial validation. |
| 3 | `relief/circular_window.py` | Generate circular neighbourhood masks. |
| 4 | `relief/delta_h_calculation.py` | Calculate neighbourhood mean elevations and local relief corrections. |
| 5 | `relief/sampling.py` | Extract local relief corrections at sample locations. |
| 6 | `exhumation/kinetics.py` | Define thermochronometer-specific kinetic parameters. |
| 7 | `exhumation/age2exhume.py` | Implement and validate exhumation-rate calculations. |
| 8 | `plotting/` | Develop maps and scientific visualizations. |
| 9 | `workflow.py` | Integrate the individual modules into a complete workflow. |

Each module will have corresponding unit tests under the `tests/` directory. Numerical calculations will be validated using synthetic datasets and appropriate reference results.

## 5. Design principles

The development of ThermoExhume will follow these principles:

- **Modularity:** Each module will have a clearly defined scientific and computational responsibility.
- **Reproducibility:** Model parameters, input datasets, and computational settings will be explicitly documented.
- **Validation:** Numerical calculations will be tested against synthetic benchmarks and reference implementations.
- **Extensibility:** The architecture will support additional thermochronological systems and spatial analysis methods.
- **Usability:** The package will provide a straightforward Python interface for executing the complete modelling workflow.
- **Collaboration:** Independent modules will facilitate contributions from multiple developers through GitHub branches and pull requests.

## 6. Long-term development objective

The long-term objective is to provide an integrated and user-friendly Python package that allows researchers to estimate thermochronometer-specific local relief corrections and calculate steady-state vertical exhumation rates using DEM and thermochronological datasets.

ThermoExhume will combine spatial topographic analysis and thermal modelling within a reproducible computational framework, with the aim of making the workflow accessible to researchers working in tectonics, geomorphology, and thermochronology.
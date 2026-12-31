# Calculation of Local Relief ($\Delta h$)

## Overview

ThermoExhume calculates local relief ($\Delta h$) around thermochronological sample locations using a moving circular neighbourhood applied to a Digital Elevation Model (DEM).

The calculation follows the approach described by van der Beek and Schildgen (2023) in the *age2exhume* methodology. The objective is to quantify the difference between the elevation of a sample location and the mean elevation of the surrounding landscape within a circular neighbourhood.

The calculation is performed separately for each thermochronological system because the characteristic closure depth ($z_c$), and consequently the neighbourhood radius, differs between thermochronometers.

The implementation is contained in:

```text
src/thermoexhume/relief/local_relief.py
```

The main function is `calculate_local_relief()`.

## 1. Mathematical Formulation

Local relief is defined as the difference between the elevation of a sample location and the mean elevation of its surrounding landscape:

$$
\boxed{\Delta h = h_{\mathrm{sample}} - h_{\mathrm{avg}}}
$$

where:

- $\Delta h$ is the local-relief correction (m).
- $h_{\mathrm{sample}}$ is the elevation of the sample location extracted from the DEM (m).
- $h_{\mathrm{avg}}$ is the mean elevation within the circular neighbourhood surrounding the sample location (m).

The sign of $\Delta h$ indicates the relative topographic position of the sample:

- **Positive $\Delta h$:** The sample is located above the mean elevation of its surrounding landscape.
- **Negative $\Delta h$:** The sample is located below the mean elevation of its surrounding landscape.
- **Zero $\Delta h$:** The sample elevation is equal to the mean elevation of its surrounding landscape.

## 2. Determining the Neighbourhood Radius

The radius of the circular neighbourhood is determined by the closure depth of the thermochronological system.

Following the age2exhume approach, the neighbourhood radius is defined as:

$$
\boxed{r = \pi z_c}
$$

where:

- $r$ is the circular neighbourhood radius (km).
- $z_c$ is the thermochronometer closure depth (km).
- $\pi$ is the mathematical constant (approximately 3.14159).

ThermoExhume uses predefined representative closure depths for different thermochronological systems.

| Thermochronological system | Closure depth ($z_c$) (km) | Neighbourhood radius ($r$) (km) |
|---|---:|---:|
| AHe | 1.6 | 5.03 |
| AFT | 3.7 | 11.62 |
| ZHe | 6.2 | 19.48 |
| ZFT | 9.5 | 29.85 |
| Ar/Ar | 13.0 | 40.84 |

These values are representative defaults and can be modified by supplying custom closure depths.

For example, for an AFT sample with a closure depth of 3.7 km:

$$
\begin{aligned}
r &= \pi z_c \\
  &= \pi \times 3.7 \\
  &= 11.62\ \mathrm{km}
\end{aligned}
$$

Therefore, the mean elevation is calculated within a circular neighbourhood of approximately 11.62 km radius around the sample location.

## 3. DEM Preparation and Coordinate Transformation

Before calculating local relief, the DEM must use a projected coordinate reference system (CRS) with linear units, preferably metres.

If the input DEM is geographic (for example, EPSG:4326), its coordinates are expressed in degrees. Since the neighbourhood radius is defined in kilometres, the DEM must be transformed into a suitable projected coordinate system.

The `calculate_local_relief()` function handles this automatically:

1. Reads the input DEM and its CRS.
2. Checks whether the DEM uses a geographic or projected coordinate system.
3. If the DEM is geographic, estimates an appropriate UTM CRS from the sample coordinates unless `target_crs` is provided.
4. Uses `WarpedVRT` to perform virtual reprojection.
5. Processes the DEM using metric spatial resolution.

The original DEM is not modified, and a separate permanently reprojected raster is not required.

For example:

```python
relief_data = calculate_local_relief(
    dem_path=dem_path,
    sample_data=samples,
    systems=["AFT", "ZFT"],
    resolution=30.0,
)
```

## 4. Creating the Circular Neighbourhood Kernel

The circular neighbourhood is represented by a two-dimensional binary kernel.

The function `_create_circular_kernel()` constructs this kernel using the neighbourhood radius and DEM pixel dimensions.

For each pixel in the kernel, its distance from the centre is calculated. A pixel is included if its centre lies within the specified circular radius:

$$
K(x,y) =
\begin{cases}
1, & x^2 + y^2 \leq r^2 \\
0, & x^2 + y^2 > r^2
\end{cases}
$$

where:

- $K(x,y)$ represents the circular kernel.
- $x$ and $y$ are horizontal and vertical distances from the kernel centre (m).
- $r$ is the neighbourhood radius (m).

The pixel dimensions are used to convert the physical neighbourhood radius into the corresponding number of raster pixels.

This ensures that the neighbourhood is defined by a physical distance rather than by a fixed number of pixels.

## 5. Calculating the Focal Mean Elevation

Once the circular kernel has been generated, the mean elevation is calculated using `_calculate_focal_mean()`.

The circular kernel is moved across the DEM, and the mean elevation of the pixels within the circular neighbourhood is calculated at each location.

The calculation is implemented using `scipy.signal.fftconvolve`, which performs the convolution efficiently for large raster datasets.

### Handling NoData pixels

DEM datasets may contain NoData pixels, particularly near raster boundaries or in areas where elevation information is unavailable.

These pixels must not contribute to the calculation of mean elevation.

To account for missing values, the focal-mean calculation uses two convolution operations:

1. Convolution of the DEM elevation values, with NoData pixels replaced by zero.
2. Convolution of a valid-data mask, which records the number of valid pixels within each neighbourhood.

The focal mean is calculated as:

$$
h_{\mathrm{avg}}(i,j) =
\frac{
\displaystyle\sum_{(x,y)\in K} h(x,y)M(x,y)
}{
\displaystyle\sum_{(x,y)\in K} M(x,y)
}
$$

where:

- $h(x,y)$ is the DEM elevation.
- $M(x,y)$ is the valid-data mask, equal to 1 for valid pixels and 0 for NoData pixels.
- $K$ represents the circular neighbourhood.
- $h_{\mathrm{avg}}(i,j)$ is the focal mean elevation at pixel location $(i,j)$.

This ensures that missing DEM values do not artificially reduce the calculated mean elevation.

### Complete neighbourhood coverage

ThermoExhume requires complete valid neighbourhood support for the local-relief calculation.

If the circular neighbourhood extends beyond the available DEM coverage or includes invalid pixels, the calculation cannot reliably determine the mean elevation for that location.

In such cases, the function raises an error indicating that a larger DEM extent or a smaller closure depth may be required.

This check helps prevent incomplete neighbourhoods from producing unreliable local-relief estimates.

## 6. Extracting Sample Elevation and Mean Elevation

After calculating the focal-mean raster, the elevation values are extracted at the thermochronological sample coordinates.

For each sample, two values are obtained:

- `sample_elevation_m`: Elevation extracted from the DEM at the sample location.
- `mean_elevation_m`: Focal mean elevation extracted from the circular neighbourhood corresponding to the sample's thermochronological system.

The sample coordinates are transformed into the processing CRS before raster sampling, ensuring that the sample locations and DEM use the same coordinate system.

The DEM-derived sample elevation is used in the current implementation to maintain consistency between the sample elevation and the surrounding mean elevation.

## 7. Calculating $\Delta h$ for Each Sample

The final local-relief correction is calculated by subtracting the mean neighbourhood elevation from the sample elevation:

$$
\boxed{
\Delta h_i =
h_{\mathrm{sample},i}
-
h_{\mathrm{avg},i}
}
$$

where $i$ represents an individual thermochronological sample.

The resulting value is stored in the output DataFrame under the column:

```python
delta_h_m
```

For example, consider a sample with the following DEM-derived elevations:

| Parameter | Elevation |
|---|---:|
| Sample elevation | 2,450 m |
| Mean neighbourhood elevation | 1,920 m |

The local-relief correction is:

$$
\begin{aligned}
\Delta h &= h_{\mathrm{sample}} - h_{\mathrm{avg}} \\
         &= 2450 - 1920 \\
         &= +530\ \mathrm{m}
\end{aligned}
$$

This indicates that the sample is located 530 m above the mean elevation of its surrounding landscape.

## 8. Processing Different Thermochronological Systems

Since different thermochronological systems have different closure depths, the neighbourhood radius is calculated separately for each system.

The `calculate_local_relief()` function identifies the thermochronological system associated with each sample and applies the corresponding closure depth.

For example:

```python
relief_data = calculate_local_relief(
    dem_path=dem_path,
    sample_data=samples,
    systems=["AHE", "AFT", "ZHE", "ZFT"],
)
```

The calculation is performed using the corresponding neighbourhood radius for each system.

If a requested system does not have matching samples in the input DataFrame, that system is skipped.

Custom closure depths can also be provided:

```python
custom_depths = {
    "AHE": 1.6,
    "AFT": 3.7,
    "ZHE": 6.2,
    "ZFT": 9.5,
}

relief_data = calculate_local_relief(
    dem_path=dem_path,
    sample_data=samples,
    systems=["AFT", "ZFT"],
    closure_depths_km=custom_depths,
)
```

## 9. Output

The function returns the original sample DataFrame with additional columns containing the DEM-derived sample elevation, neighbourhood mean elevation, and local-relief correction.

The principal output columns are:

| Column | Description | Unit |
|---|---|---|
| `sample_elevation_m` | Elevation extracted from the DEM at the sample location | m |
| `mean_elevation_m` | Mean elevation within the circular neighbourhood | m |
| `delta_h_m` | Difference between sample elevation and mean neighbourhood elevation | m |

The resulting values can be inspected using:

```python
relief_data[
    [
        "Sample_ID",
        "system",
        "sample_elevation_m",
        "mean_elevation_m",
        "delta_h_m",
    ]
].round(2)
```

The distribution of local-relief values can be examined separately for each thermochronological system:

```python
relief_data.groupby("system")["delta_h_m"].describe().round(2)
```

## 10. Summary of the Computational Workflow

The overall calculation implemented in `local_relief.py` can be summarised as follows:

```text
Input DEM + Thermochronological Sample Data
                    |
                    v
       Check DEM Coordinate System
                    |
                    v
      Reproject Geographic DEM if Needed
                    |
                    v
     Identify Thermochronological System
                    |
                    v
       Determine Closure Depth (zc)
                    |
                    v
       Calculate Radius (r = pi x zc)
                    |
                    v
       Create Circular Neighbourhood
                    |
                    v
       Calculate Focal Mean Elevation
                    |
                    v
       Extract Sample and Mean Elevations
                    |
                    v
          Calculate Delta h
                    |
                    v
          Return Updated DataFrame
```

The resulting $\Delta h$ values provide a quantitative estimate of the local topographic relief associated with each thermochronological sample and can be used in subsequent exhumation-rate calculations.

## Reference

van der Beek, P., and Schildgen, T. (2023). *age2exhume: A MATLAB/Python script to estimate exhumation rates from thermochronological data.* Add the complete bibliographic details and DOI used by the project.

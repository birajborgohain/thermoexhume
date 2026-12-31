# DEM Coordinate Systems and Automatic Reprojection

## Overview

Digital Elevation Models (DEMs) are commonly provided in different coordinate reference systems (CRSs). Some DEMs use geographic coordinate systems, such as WGS 84 (EPSG:4326), where coordinates are expressed in degrees of longitude and latitude. Others use projected coordinate systems, such as Universal Transverse Mercator (UTM), where coordinates are expressed in metres.

ThermoExhume uses distances in metres when calculating local relief around thermochronological sample locations. Therefore, geographic DEMs must be transformed into an appropriate projected coordinate system before these calculations can be performed.

**Users generally do not need to manually determine or assign a UTM projection.** ThermoExhume is designed to identify an appropriate UTM zone automatically from the sample coordinates when the input DEM uses a geographic coordinate system.

## Automatic UTM Selection

When a geographic DEM is provided and `target_crs` is not specified, ThermoExhume estimates the appropriate UTM coordinate system using the geographic coordinates of the thermochronological samples.

The automatic procedure involves the following steps:

1. Read the latitude and longitude coordinates of the sample locations.
2. Estimate the central location of the study area from the sample coordinates.
3. Determine the corresponding UTM zone and hemisphere.
4. Generate the appropriate EPSG code.
5. Reproject the DEM into the selected UTM coordinate system for subsequent spatial calculations.

For example:

| Study area | Approximate longitude | UTM zone | EPSG code |
|---|---:|---:|---:|
| Siang Valley, India | 95° E | 46N | EPSG:32646 |
| Central Nepal | 84° E | 45N | EPSG:32645 |
| Western Nepal | 81° E | 44N | EPSG:32644 |

The selected UTM projection depends on the geographic location of the samples. Consequently, users working in different geographical regions do not need to manually change the EPSG code for each study area.

## Automatic DEM Reprojection

ThermoExhume uses `rasterio.vrt.WarpedVRT` to reproject geographic DEMs into the selected projected coordinate system.

This approach performs virtual reprojection during processing without creating a separate, permanently reprojected DEM file. The original DEM remains unchanged.

For example, a DEM provided in EPSG:4326 can be virtually reprojected into EPSG:32645 for samples located in central Nepal.

This transformation is important because geographic coordinates are expressed in angular units (degrees), whereas the local-relief calculation requires spatial distances in linear units (metres).

**Important:** Assigning a new CRS is not the same as reprojecting a DEM. If a DEM is originally in EPSG:4326, simply assigning EPSG:32645 to it would incorrectly interpret its geographic coordinates as projected coordinates. ThermoExhume transforms the raster coordinates rather than merely changing its CRS label.

## Using an Explicit Target CRS

Although automatic UTM selection is the default for geographic DEMs, users can specify a target coordinate system when they have a particular projection requirement.

The `target_crs` argument provides this option.

For example, to explicitly use UTM Zone 45N for a study area in Nepal:

```python
from thermoexhume.relief.local_relief import calculate_local_relief

relief_data = calculate_local_relief(
    dem_path="nepal_dem.tif",
    sample_data=samples,
    target_crs="EPSG:32645",
)
```

If `target_crs` is omitted, ThermoExhume automatically estimates the appropriate UTM coordinate system from the sample locations when the DEM is geographic.

## Handling Different DEM Coordinate Systems

The expected behaviour of ThermoExhume is summarised below:

| Input DEM | Behaviour |
|---|---|
| Geographic CRS (e.g., EPSG:4326) | Automatically estimate a suitable UTM CRS and reproject the DEM. |
| Projected CRS | Use the existing projected CRS by default. |
| Geographic or projected CRS with `target_crs` specified | Reproject the DEM into the user-specified target CRS. |
| DEM without CRS metadata | Require the user to provide the correct source CRS before reprojection. |

A DEM without CRS metadata cannot be reliably interpreted from its coordinate values alone. Users must identify and provide the correct source CRS rather than allowing the software to guess.

## Considerations for Large Study Areas

UTM projections are suitable for many regional-scale geological and thermochronological studies. However, a single UTM zone may not be appropriate when sample locations cover a large geographical area or extend across multiple UTM zones.

In such situations, ThermoExhume should notify the user that the automatically selected UTM projection may not be suitable for the entire study area. Users can then provide an appropriate regional or custom projected coordinate system through `target_crs`.

## Troubleshooting

### CRS or EPSG code not recognised

This may indicate a problem with the installed GDAL, Rasterio, or PROJ environment, particularly when multiple Python or Conda environments are installed.

Check that the active Python environment uses a compatible PROJ database and that the relevant environment variables do not point to an incompatible PROJ installation.

### DEM has no CRS information

If the input DEM does not contain CRS metadata, identify its original coordinate system and provide it explicitly. Do not assign a UTM CRS unless the raster coordinates are already expressed in that projected coordinate system.

### Insufficient DEM coverage

The DEM must extend beyond the sample locations sufficiently to cover the largest neighbourhood radius used in the local-relief calculation. If the DEM does not provide complete neighbourhood coverage, users may need to download a larger DEM extent.

## Summary

ThermoExhume is designed to simplify DEM coordinate-system handling and minimise the need for manual projection management. For geographic DEMs, the package automatically estimates a suitable UTM zone from the sample coordinates and performs virtual reprojection before calculating local relief.

Users can override the automatically selected projection using `target_crs` whenever a specific projected coordinate system is required.


## Troubleshooting PROJ and CRS Recognition Errors

### PROJ Database Version Mismatch

During the development of ThermoExhume, a coordinate reference system recognition error occurred when attempting to reproject a geographic DEM (EPSG:4326) into a projected UTM coordinate system (EPSG:32646).

The following error was encountered:

```text
PROJ: internal_proj_create_from_database:
.../anaconda3/share/proj/proj.db contains
DATABASE.LAYOUT.VERSION.MINOR = 2 whereas a number >= 6 is expected.
It comes from another PROJ installation.

CRSError: The EPSG code is unknown.
```

Although the required EPSG code was valid, PyProj and Rasterio could not recognise it because the active Python environment was accessing an incompatible PROJ database.

### Cause of the Problem

The problem was caused by an environment variable, `PROJ_DATA`, pointing to the PROJ database in the base Anaconda installation rather than the database associated with the active Conda environment.

In our case, the environment contained the following configuration:

```text
Active Python environment:
anaconda3/envs/thermoexhume/

Incorrect PROJ_DATA:
anaconda3/share/proj

Correct PROJ database location:
anaconda3/envs/thermoexhume/lib/python3.12/
site-packages/pyproj/proj_dir/share/proj
```

The base Anaconda installation contained an older `proj.db` database that was incompatible with the PROJ version used by the active environment.

As a result, valid EPSG codes, such as EPSG:32646, could not be resolved correctly.

### Step 1: Check the Active Python Environment

First, activate the Conda environment used by ThermoExhume:

```bash
conda activate thermoexhume
```

Check the Python executable:

```bash
which python
```

Then inspect the installed PyProj and Rasterio versions and their PROJ configuration:

```python
import os
import rasterio
import pyproj

print("Python:", os.sys.executable)
print("Rasterio:", rasterio.__version__)
print("GDAL:", rasterio.__gdal_version__)
print("PyProj:", pyproj.__version__)
print("PROJ:", pyproj.proj_version_str)

print("PROJ_DATA:", os.environ.get("PROJ_DATA"))
print("PROJ_LIB:", os.environ.get("PROJ_LIB"))

print("PyProj data directory:")
print(pyproj.datadir.get_data_dir())
```

If `PROJ_DATA` or `PROJ_LIB` points to a different or incompatible PROJ installation, it may be the source of the problem.

### Step 2: Test EPSG Code Recognition

Test whether PyProj and Rasterio can recognise the required coordinate reference system:

```python
from pyproj import CRS
import rasterio

print(CRS.from_epsg(32646))
print(rasterio.crs.CRS.from_epsg(32646))
```

If the error persists, check the PROJ database location used by PyProj:

```python
import pyproj

print(pyproj.datadir.get_data_dir())
```

### Step 3: Apply a Temporary Fix

For the affected Conda environment, set `PROJ_DATA` to the PROJ data directory provided by PyProj.

Run the following code in the notebook before importing or using the CRS-related functionality:

```python
import os
import pyproj

proj_data = pyproj.datadir.get_data_dir()

os.environ["PROJ_DATA"] = proj_data
os.environ.pop("PROJ_LIB", None)

print("Using PROJ database:", os.environ["PROJ_DATA"])
```

**Restart the Jupyter kernel after changing the environment configuration**, then test EPSG recognition again:

```python
from pyproj import CRS
import rasterio

print(CRS.from_epsg(32646))
print(rasterio.crs.CRS.from_epsg(32646))
```

Both libraries should recognise the EPSG code without raising a database version error.

### Step 4: Make the Fix Persistent in Conda

To avoid repeating the correction every time the Conda environment is activated, configure environment-specific activation and deactivation scripts.

First, activate the environment:

```bash
conda activate thermoexhume
```

Create the activation directory:

```bash
mkdir -p "$CONDA_PREFIX/etc/conda/activate.d"
```

Create the activation script:

```bash
cat > "$CONDA_PREFIX/etc/conda/activate.d/proj.sh" <<'EOF'
export PROJ_DATA="$CONDA_PREFIX/lib/python3.12/site-packages/pyproj/proj_dir/share/proj"
unset PROJ_LIB
EOF
```

Create the deactivation directory:

```bash
mkdir -p "$CONDA_PREFIX/etc/conda/deactivate.d"
```

Create the deactivation script:

```bash
cat > "$CONDA_PREFIX/etc/conda/deactivate.d/proj.sh" <<'EOF'
unset PROJ_DATA
unset PROJ_LIB
EOF
```

Deactivate and reactivate the environment:

```bash
conda deactivate
conda activate thermoexhume
```

The activation script ensures that the active environment uses its own PyProj database instead of an incompatible database from another Anaconda or Conda installation.

**Note:** The example above assumes Python 3.12 and the PyProj installation layout used in the environment where this issue was resolved. If you use a different Python version or installation layout, determine the correct directory using `pyproj.datadir.get_data_dir()` and adjust the activation script accordingly.

### Step 5: Verify DEM Reprojection

After resolving the PROJ database issue, test the original geographic DEM and its virtual reprojection.

```python
import rasterio
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from pyproj import CRS

with rasterio.open(dem_path) as src:

    print("Original DEM CRS:", src.crs)

    with WarpedVRT(
        src,
        crs=CRS.from_epsg(32646),
        resolution=30,
        resampling=Resampling.bilinear,
    ) as vrt:

        print("Projected DEM CRS:", vrt.crs)
        print("Projected resolution:", vrt.res)
        print("Projected dimensions:", vrt.width, vrt.height)
        print("Projected bounds:", vrt.bounds)
```

For the Siang Valley DEM used during development, the original DEM was in EPSG:4326 and the virtual reprojection into EPSG:32646 was successful.

The projected raster had a resolution of approximately 29.55 m, confirming that the geographic DEM had been transformed into a metric coordinate system.

### Important Recommendations

- Always check the active Python environment before diagnosing CRS errors.
- Avoid setting `PROJ_DATA` or `PROJ_LIB` globally to a directory belonging to another Conda environment.
- Ensure that Rasterio, GDAL, and PyProj use compatible PROJ installations and databases.
- Do not manually change the CRS of a DEM to resolve a PROJ database error. Correct the environment configuration instead.
- If the problem persists, inspect the installed GDAL, Rasterio, and PyProj versions and their associated PROJ data directories.

**Key takeaway:** An EPSG recognition error does not necessarily mean that the requested EPSG code is invalid. It may be caused by an incompatible or incorrectly selected PROJ database. Correcting the active environment's PROJ configuration resolved this issue without modifying the original DEM.

# Input Data

ThermoExhume uses a DEM and a CSV file containing thermochronological sample information.

## Mandatory CSV columns

| Column | Description | Unit |
|---|---|---|
| `latitude_dd` | Sample latitude | Decimal degrees |
| `longitude_dd` | Sample longitude | Decimal degrees |
| `elev_m` | Sample elevation | m |
| `h_value_m` | Local relief correction (Δh) | m |
| `age_Ma` | Thermochronometric age | Ma |
| `age_1s` | Age uncertainty (1σ) | Ma |
| `system_code` | Thermochronological system identifier | — |
| `system` | Thermochronological system name | — |

Additional optional columns include `elev_km`, `h_val_km`, `Reference`, `sample_code`, and `sample_type`.

Each row represents an individual thermochronometric age determination.

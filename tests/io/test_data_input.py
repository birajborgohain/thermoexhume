
import pandas as pd
import pytest

from thermoexhume.io.data_input import (
    read_sample_data,
    validate_sample_data,
)


@pytest.fixture
def valid_sample_data():
    """Create a valid thermochronological sample dataset."""
    return pd.DataFrame({
        "ID": ["S1", "S2"],
        "latitude_dd": [28.5, 28.6],
        "longitude_dd": [94.5, 94.6],
        "elev_m": [1500, 1800],
        "h_value_m": [250, -150],
        "age_Ma": [5.2, 8.4],
        "age_1s": [0.5, 0.8],
        "system_code": [1, 2],
    })


def test_validate_valid_sample_data(valid_sample_data):
    """Valid sample data should pass validation."""
    validate_sample_data(valid_sample_data)


def test_missing_required_column(valid_sample_data):
    """Missing required columns should raise ValueError."""
    data = valid_sample_data.drop(columns=["age_Ma"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_sample_data(data)


def test_invalid_latitude(valid_sample_data):
    """Latitude outside the valid range should raise ValueError."""
    data = valid_sample_data.copy()
    data.loc[0, "latitude_dd"] = 95

    with pytest.raises(ValueError, match="Latitude"):
        validate_sample_data(data)


def test_negative_age(valid_sample_data):
    """Negative ages should raise ValueError."""
    data = valid_sample_data.copy()
    data.loc[0, "age_Ma"] = -5

    with pytest.raises(ValueError, match="ages must be positive"):
        validate_sample_data(data)


def test_invalid_system_code(valid_sample_data):
    """Unknown thermochronometer codes should raise ValueError."""
    data = valid_sample_data.copy()
    data.loc[0, "system_code"] = 9

    with pytest.raises(ValueError, match="System codes"):
        validate_sample_data(data)


def test_read_valid_csv(tmp_path):
    """Test reading a valid CSV file."""
    csv_file = tmp_path / "samples.csv"

    data = pd.DataFrame({
        "ID": ["S1", "S2"],
        "latitude_dd": [28.5, 28.6],
        "longitude_dd": [94.5, 94.6],
        "elev_m": [1500, 1800],
        "h_value_m": [250, -150],
        "age_Ma": [5.2, 8.4],
        "age_1s": [0.5, 0.8],
        "system_code": [1, 2],
    })

    data.to_csv(csv_file, index=False)

    result = read_sample_data(csv_file)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    pd.testing.assert_frame_equal(result, data)


def test_read_valid_xlsx(tmp_path):
    """Test reading a valid Excel XLSX file."""
    excel_file = tmp_path / "samples.xlsx"

    data = pd.DataFrame({
        "ID": ["S1", "S2"],
        "latitude_dd": [28.5, 28.6],
        "longitude_dd": [94.5, 94.6],
        "elev_m": [1500, 1800],
        "h_value_m": [250, -150],
        "age_Ma": [5.2, 8.4],
        "age_1s": [0.5, 0.8],
        "system_code": [1, 2],
    })

    data.to_excel(excel_file, index=False)

    result = read_sample_data(excel_file)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    pd.testing.assert_frame_equal(result, data)


def test_read_valid_xls(tmp_path):
    """Test reading a valid Excel XLS file."""
    pytest.importorskip("xlwt")
    pytest.importorskip("xlrd")

    excel_file = tmp_path / "samples.xls"

    data = pd.DataFrame({
        "ID": ["S1", "S2"],
        "latitude_dd": [28.5, 28.6],
        "longitude_dd": [94.5, 94.6],
        "elev_m": [1500, 1800],
        "h_value_m": [250, -150],
        "age_Ma": [5.2, 8.4],
        "age_1s": [0.5, 0.8],
        "system_code": [1, 2],
    })

    data.to_excel(excel_file, index=False, engine="xlwt")

    result = read_sample_data(excel_file)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    pd.testing.assert_frame_equal(result, data)


def test_read_missing_file(tmp_path):
    """Test handling of a missing input file."""
    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        read_sample_data(missing_file)


def test_read_empty_csv(tmp_path):
    """Test handling of an empty CSV file."""
    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("ID,latitude_dd,longitude_dd\n")

    with pytest.raises(ValueError, match="contains no sample data"):
        read_sample_data(csv_file)


def test_read_unsupported_format(tmp_path):
    """Test rejection of unsupported file formats."""
    txt_file = tmp_path / "samples.txt"
    txt_file.write_text("Some sample data")

    with pytest.raises(ValueError, match="Unsupported file format"):
        read_sample_data(txt_file)

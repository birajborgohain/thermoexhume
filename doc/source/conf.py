from pathlib import Path
import sys

# Add the src directory to Python's import path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

project = "ThermoExhume"
copyright = "2026, ThermoExhume contributors"
author = "ThermoExhume contributors"
release = "0.1.0"

extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.mathjax",
    "sphinx.ext.intersphinx",
    "numpydoc",
    "sphinx_autodoc_typehints",
]

source_suffix = {
    ".md": "markdown",
    ".rst": "restructuredtext",
}

root_doc = "index"

autosummary_generate = True
myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "dollarmath",
]

html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]
templates_path = ["_templates"]

exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

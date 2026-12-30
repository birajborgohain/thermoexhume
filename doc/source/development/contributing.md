
# Contributing to ThermoExhume

Thank you for your interest in contributing to **ThermoExhume**. Contributions from researchers, developers, and the scientific community are welcome.

This guide describes the recommended development workflow for contributing to ThermoExhume, including setting up the repository, working with Git and GitHub, developing Python modules, writing documentation, testing code, and submitting Pull Requests.

The guide is written for contributors who may be new to Git, GitHub, and collaborative Python package development.

## 1. Development Workflow

ThermoExhume uses Git and GitHub for version control and collaborative development. All development work should be carried out in separate branches, while the `main` branch is maintained as the stable and tested version of the package.

The general contribution workflow is:

1. Clone the ThermoExhume repository from GitHub.
2. Set up the local Python development environment.
3. Open the repository in Visual Studio Code (VS Code).
4. Update the local `main` branch.
5. Create a new branch for your specific contribution.
6. Develop or modify Python modules, tests, or documentation.
7. Test your changes locally.
8. Commit and push your changes to GitHub.
9. Submit a Pull Request (PR) targeting the `main` branch.
10. The project maintainer reviews the contribution and provides feedback if necessary.
11. Once the changes are approved and considered ready, the maintainer merges the Pull Request into `main`.

**Important:** Contributors should not make direct changes or push commits to the `main` branch. All contributions must be submitted through Pull Requests.

## 2. Install the Required Software

Before contributing, ensure that the following software is installed:

- **Git:** Version control system for tracking changes.
- **GitHub account:** Required to access the ThermoExhume repository and submit contributions.
- **Python:** Python 3.12 is the current development environment.
- **Visual Studio Code (VS Code):** Recommended code editor.
- **Conda or another Python environment manager:** Recommended for managing dependencies and isolated development environments.

Useful installation resources:

- Git: https://git-scm.com/downloads
- GitHub: https://github.com/
- Python: https://www.python.org/downloads/
- VS Code: https://code.visualstudio.com/
- Miniconda: https://docs.conda.io/en/latest/miniconda.html

After installing Git, verify the installation in the terminal:

```bash
git --version
```

Verify Python:

```bash
python --version
```

## 3. Clone the ThermoExhume Repository

The first step is to download a local copy of the ThermoExhume repository from GitHub.

Open a terminal and navigate to the directory where you want to store the project.

For example:

```bash
cd ~/Documents
```

Clone the repository:

```bash
git clone https://github.com/birajborgohain/thermoexhume.git
```

This downloads the repository, including its files, directory structure, and Git version-control history.

Navigate into the project directory:

```bash
cd thermoexhume
```

Check the available branches:

```bash
git branch -a
```

Switch to the `main` branch:

```bash
git switch main
```

Check the current branch:

```bash
git branch --show-current
```

The output should be:

```text
main
```

The local repository is now ready for development.

## 4. Open the Project in Visual Studio Code

Open the ThermoExhume project in VS Code.

From the terminal:

```bash
code .
```

Alternatively:

1. Open Visual Studio Code.
2. Select **File → Open Folder**.
3. Navigate to the cloned `thermoexhume` directory.
4. Select the project folder.

The repository structure will appear in the VS Code Explorer panel.

The integrated terminal can be opened using:

**Terminal → New Terminal**

All Git commands described in this guide can be executed from the VS Code terminal.

## 5. Set Up the Python Development Environment

It is recommended to use a separate Python environment for ThermoExhume development.

For example, using Conda:

```bash
conda create -n thermoexhume python=3.12
```

Activate the environment:

```bash
conda activate thermoexhume
```

Install ThermoExhume in editable development mode:

```bash
python -m pip install -e ".[dev]"
```

Editable installation allows changes made to the source code to be reflected in the installed package without reinstalling it after every modification.

If the optional development dependencies are not yet defined in `pyproject.toml`, install the package and development tools separately according to the project's dependency instructions.

Verify that the package can be imported:

```python
import thermoexhume

print(thermoexhume.__file__)
```

The output should point to the local ThermoExhume source directory.

### 5.1 Install ThermoExhume in Editable Mode

After activating the Conda environment, install ThermoExhume in editable mode from the repository root:

```bash
python -m pip install -e .
```

Editable installation allows Python to import the package directly from the local source directory (`src/thermoexhume/`). Consequently, modifications to existing Python modules are immediately available without reinstalling the package.

**When is reinstallation required?**

Reinstallation is generally not required when:
- Pulling the latest changes from the `main` branch.
- Switching between development branches.
- Creating or modifying Python modules.
- Editing existing Python functions or classes.

Reinstallation may be required when:
- Setting up a new Python environment.
- Modifying package installation configuration in `pyproject.toml`.
- Adding or changing package dependencies.

If new dependencies are added, update the environment using:

```bash
python -m pip install -e .
```

Contributors should ensure that the correct Conda environment is activated before installing or importing ThermoExhume.

## 6. Update the Local Main Branch

Before starting a new development task, always ensure that your local `main` branch is up to date with the latest version on GitHub.

First, switch to `main`:

```bash
git switch main
```

Download the latest changes from GitHub:

```bash
git pull origin main
```

This synchronizes your local `main` branch with the remote GitHub repository.

**Important:** Start new development branches from the latest `main` branch. This reduces the possibility of conflicts and ensures that your contribution is based on the latest stable version.

## 7. Create a New Development Branch

Do not develop directly on `main`. Instead, create a separate branch for each independent task.

Branches should have descriptive names indicating the type of contribution.

The following naming conventions are recommended:

| Branch prefix | Purpose | Example |
|---|---|---|
| `feature/` | Developing new functionality or Python modules | `feature/dem-processing` |
| `bugfix/` | Fixing errors in existing modules | `bugfix/raster-nodata` |
| `docs/` | Creating or editing documentation | `docs/update-installation-guide` |
| `tests/` | Adding or improving tests | `tests/dem-validation` |
| `refactor/` | Improving existing code without changing its functionality | `refactor/relief-module` |

### Creating a branch using the VS Code terminal

Make sure you are on the updated `main` branch:

```bash
git switch main
git pull origin main
```

Create a new branch for your task.

For example, to develop a DEM-processing module:

```bash
git switch -c feature/dem-processing
```

To work on documentation:

```bash
git switch -c docs/update-installation-guide
```

To develop unit tests:

```bash
git switch -c tests/dem-validation
```

Verify the active branch:

```bash
git branch --show-current
```

You are now working on your development branch. Changes made in this branch will not directly modify the `main` branch.

### Creating a branch using VS Code

You can also create branches using the VS Code graphical interface:

1. Open the Source Control panel.
2. Click the current branch name in the bottom-left status bar.
3. Select **Create new branch**.
4. Enter a descriptive branch name, such as `feature/dem-processing`.
5. Select `main` as the starting branch when prompted.

VS Code will automatically switch to the newly created branch.

## 8. Develop Python Modules, Tests, or Documentation

After creating your development branch, you can begin working on the assigned task.

Depending on the contribution, changes may involve:

- Developing a new Python module.
- Improving an existing Python module.
- Implementing or modifying scientific algorithms.
- Adding unit tests.
- Fixing bugs.
- Improving documentation and tutorials.
- Updating examples and Jupyter notebooks.

For example, if you are developing a new DEM-processing module, the changes may involve:

```text
src/
└── thermoexhume/
    └── relief/
        └── dem.py
```

If you are adding tests:

```text
tests/
└── relief/
    └── test_dem.py
```

If you are updating documentation:

```text
doc/
└── source/
    └── user_guide/
        └── dem_processing.md
```

Follow the existing project structure and coding conventions when introducing new files.

### 8.1 Python Coding Standards

Contributors should follow standard Python development practices:

- Use clear, descriptive names for modules, functions, classes, and variables.
- Follow PEP 8 conventions for Python code.
- Write docstrings for public functions and classes.
- Use meaningful comments where the implementation requires scientific or computational explanation.
- Include type hints where appropriate.
- Avoid unnecessary duplication of code.
- Keep scientific calculations modular and reusable.
- Document equations, assumptions, units, and numerical methods used in scientific algorithms.

For scientific functions, docstrings should preferably describe:

- Purpose of the function.
- Input parameters and their units.
- Expected input data types and dimensions.
- Mathematical formulation or scientific method.
- Returned values and their units.
- References to relevant scientific publications, where applicable.

### 8.2 Documentation Standards

Documentation contributions should be written in Markdown (`.md`) and follow the existing Sphinx and MyST documentation structure.

When documenting scientific methods:

- Explain the scientific background.
- Describe the underlying mathematical equations.
- Define variables and units.
- Provide relevant scientific references.
- Include practical examples where possible.
- Ensure that code examples are consistent with the current package API.

## 9. Test Your Changes Locally

Before submitting a Pull Request, test your contribution.

For Python modules, use `pytest` to run the test suite.

Run all tests:

```bash
pytest
```

To run a specific test module:

```bash
pytest tests/relief/test_dem.py
```

If you are adding a new module, include appropriate unit tests covering:

- Normal input conditions.
- Boundary conditions.
- Invalid inputs.
- Missing or nodata values, where applicable.
- Expected numerical results.

For scientific algorithms, verify that numerical outputs are physically meaningful and consistent with the documented equations and assumptions.

For documentation changes, build the Sphinx website locally:

```bash
sphinx-build -E -a -b html doc/source doc/build/html
```

Open the generated website:

```bash
open doc/build/html/index.html
```

Check that the pages, equations, references, navigation, and code examples render correctly.

Do not submit code that has not been tested to the extent appropriate for the contribution.

## 10. Review Your Changes Using Git

After development, check which files have been modified:

```bash
git status
```

View the changes:

```bash
git diff
```

To see a summary of modified files:

```bash
git diff --stat
```

Ensure that only files relevant to your contribution are included.

Do not commit temporary files, generated build outputs, Python cache files, local environment files, or private data.

## 11. Commit Your Changes

Once the changes are ready and tested, stage the relevant files.

For example, to add a new DEM module and its tests:

```bash
git add src/thermoexhume/relief/dem.py
git add tests/relief/test_dem.py
```

Alternatively, stage all intended changes:

```bash
git add .
```

Review the staged changes:

```bash
git status
git diff --cached
```

Commit the changes with a descriptive message:

```bash
git commit -m "Implement DEM processing module"
```

Other examples:

```bash
git commit -m "Add unit tests for DEM processing"
```

```bash
git commit -m "Improve local relief documentation"
```

Commit messages should briefly describe what was changed.

## 12. Push Your Development Branch to GitHub

After committing, push your branch to GitHub.

For the first push of a new branch:

```bash
git push -u origin feature/dem-processing
```

For subsequent pushes:

```bash
git push
```

Replace `feature/dem-processing` with the actual name of your branch.

Your changes are now available on GitHub, but they have not yet been incorporated into `main`.

## 13. Create a Pull Request

A Pull Request (PR) is used to propose changes from a development branch into the stable `main` branch.

After pushing your branch:

1. Open the ThermoExhume GitHub repository:
   https://github.com/birajborgohain/thermoexhume
2. Navigate to **Pull requests**.
3. Click **New pull request**.
4. Select the correct source and destination branches.

For example:

- **Base:** `main`
- **Compare:** `feature/dem-processing`

The direction should be:

```text
feature/dem-processing  →  main
```

5. Click **Create pull request**.
6. Enter a descriptive title and provide a summary of the contribution.

### Suggested Pull Request Description

A Pull Request should include:

- **Purpose:** What is the objective of the contribution?
- **Changes:** Which modules, functions, tests, or documentation files were added or modified?
- **Scientific method:** What equations, assumptions, or algorithms were implemented, where relevant?
- **Testing:** Which tests were performed, and did they pass?
- **References:** Include relevant scientific publications where applicable.

For example:

**Title:** Implement DEM processing module

**Description:**

This Pull Request introduces a DEM-processing module for ThermoExhume.

Changes include:
- Addition of the DEM-processing functionality.
- Handling of raster metadata and nodata values.
- Addition of unit tests for DEM input and validation.
- Verification of the module using the local test suite.

Tests performed:
- `pytest tests/relief/test_dem.py`

## 14. Code Review and Merging

All Pull Requests targeting `main` will be reviewed by the ThermoExhume project maintainer.

The review process may include:

1. Checking the code structure and implementation.
2. Reviewing the scientific methodology and numerical assumptions.
3. Checking input validation and error handling.
4. Reviewing unit tests and numerical results.
5. Checking documentation and examples.
6. Requesting modifications or improvements where necessary.

The contributor may be asked to make additional changes.

To update an existing Pull Request, simply modify the code, commit the changes, and push them to the same development branch:

```bash
git add .
git commit -m "Address review comments"
git push
```

The new commits will automatically appear in the existing Pull Request.

Once the changes have been reviewed and are considered ready, the project maintainer will approve and merge the Pull Request into `main`.

**Contributors should not merge their own Pull Requests unless explicitly authorized by the project maintainer.**

## 15. Update Your Local Repository After Merging

After your Pull Request has been merged, update your local `main` branch.

First, switch to `main`:

```bash
git switch main
```

Pull the latest changes:

```bash
git pull origin main
```

You can now delete the local development branch if it is no longer needed:

```bash
git branch -d feature/dem-processing
```

The remote branch can also be deleted from GitHub after the Pull Request has been merged, provided no further work is needed on it.

For your next contribution, always start from the latest `main` branch and create a new development branch.

## 16. Reporting Issues and Suggesting Improvements

If you encounter a bug, unexpected numerical behaviour, installation problem, or documentation error, please report it through the GitHub Issues page:

https://github.com/birajborgohain/thermoexhume/issues

When reporting an issue, include:

- A clear description of the problem.
- Steps required to reproduce the issue.
- Relevant error messages or traceback.
- Python and ThermoExhume versions.
- Operating system and environment information.
- A minimal example or input dataset, where possible.
- Expected and actual behaviour.

For scientific or numerical issues, also include relevant equations, parameter values, units, and references where appropriate.

Before opening a new issue, check whether a similar issue has already been reported.

## 17. General Contribution Guidelines

To maintain a reliable and reproducible scientific software package, contributors are expected to follow these principles:

1. **Use development branches:** Do not develop directly on `main`.
2. **Keep contributions focused:** Each branch and Pull Request should address a clearly defined task.
3. **Test your code:** Run appropriate tests before submitting changes.
4. **Document scientific methods:** Explain equations, assumptions, units, and references.
5. **Maintain reproducibility:** Avoid undocumented changes to scientific parameters and numerical methods.
6. **Communicate clearly:** Describe your contribution and respond to review comments.
7. **Avoid unrelated changes:** Do not include unrelated modifications in a Pull Request.
8. **Respect the review process:** The project maintainer is responsible for reviewing and merging contributions into `main`.

## 18. Branch Management Summary

The following table summarises the recommended Git workflow.

| Branch | Purpose |
|---|---|
| `main` | Stable and tested version of ThermoExhume |
| `feature/` | Development of new functionality and Python modules |
| `bugfix/` | Fixing bugs and computational errors |
| `docs/` | Documentation and tutorial improvements |
| `tests/` | Adding or improving automated tests |
| `refactor/` | Improving existing code structure |

The `main` branch is the primary integration branch and should contain only reviewed and tested contributions.

All new functionality, bug fixes, tests, and documentation improvements should be developed in separate branches and submitted through Pull Requests.

---

**Thank you for contributing to ThermoExhume!**

Your contributions help improve the scientific capabilities, reliability, reproducibility, and usability of ThermoExhume for the wider research community.

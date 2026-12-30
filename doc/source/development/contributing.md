# Contributing to ThermoExhume

Thank you for your interest in contributing to **ThermoExhume**. Contributions from researchers, developers, and the scientific community are welcome.

This guide describes the recommended workflow for setting up the project, managing Python dependencies with `uv`, developing features, testing changes, using Git and GitHub, and submitting Pull Requests (PRs). It is written for contributors who may be new to collaborative Python package development.

## 1. Development workflow at a glance

ThermoExhume uses Git and GitHub for version control. The `main` branch is the primary integration branch and should contain reviewed, tested changes. Contributors should work on separate branches and submit changes through Pull Requests.

The standard workflow is:

1. Install Git, Python, `uv`, and (optionally) VS Code.
2. Clone the ThermoExhume repository.
3. Create and synchronize the local project environment with `uv`.
4. Open the project in VS Code and select the project's `.venv` interpreter.
5. Update the local `main` branch.
6. Create a descriptive feature, bug-fix, test, documentation, or refactoring branch.
7. Develop the change and add or update tests and documentation.
8. Add any new dependencies through `uv`.
9. Run tests and inspect the Git changes.
10. Commit and push the development branch.
11. Open a Pull Request targeting `main`.
12. Address review comments and push any required updates.
13. After the PR is merged, update the local `main` branch.

**Important:** Do not develop directly on `main`. Do not commit API keys, passwords, private data, local environment folders, or generated outputs.

## 2. Required software

Install the following tools before starting:

- **Git** — version control.
- **Python** — Python 3.12 is the current development environment. The package metadata specifies Python 3.10 or newer; use the version recommended by the project for development and testing.
- **uv** — project, dependency, and lockfile management.
- **GitHub account** — required to access the repository and submit Pull Requests.
- **Visual Studio Code (VS Code)** — recommended code editor; another editor may also be used.

Installation resources:

- Git: <https://git-scm.com/downloads>
- Python: <https://www.python.org/downloads/>
- uv: <https://docs.astral.sh/uv/getting-started/installation/>
- GitHub: <https://github.com/>
- VS Code: <https://code.visualstudio.com/>

Verify the installations:

```bash
git --version
python3 --version
uv --version
```

If you use a terminal where `python` is the Python 3 command, `python --version` is also suitable.

## 3. Clone the repository

Choose a directory in which to keep your development projects:

```bash
cd ~/Documents
```

Clone the repository:

```bash
git clone https://github.com/birajborgohain/thermoexhume.git
cd thermoexhume
```

Check the available branches and current branch:

```bash
git branch -a
git branch --show-current
```

Switch to `main`:

```bash
git switch main
```

If you do not have permission to push to the project repository, fork the repository on GitHub, clone your fork, and configure the original repository as the `upstream` remote. In that case, use your fork as `origin` when pushing your branch.

## 4. Set up the Python environment with uv

ThermoExhume uses `pyproject.toml` to declare project metadata and dependencies, and `uv.lock` to record the resolved dependency versions. These files should be committed to Git and kept synchronized.

From the repository root, create or synchronize the project environment and install the package with all optional dependency groups:

```bash
uv sync --all-extras
```

This command creates a project-local virtual environment named `.venv` if one does not already exist, installs the project and its declared dependencies, and uses `uv.lock` to reproduce the resolved environment.

Check the Python interpreter used by the project:

```bash
uv run python --version
uv run python -c "import thermoexhume; print(thermoexhume.__file__)"
```

Run commands through `uv run` to ensure that they use the project environment:

```bash
uv run pytest
```

### 4.1 Why use uv?

`uv` provides a consistent way to manage dependencies and reproduce the development environment across computers.

The main project files are:

| File | Purpose | Track in Git? |
|---|---|---|
| `pyproject.toml` | Project metadata and declared dependencies | Yes |
| `uv.lock` | Exact resolved dependency versions | Yes |
| `.venv/` | Local virtual environment containing installed packages | No |

Do not commit `.venv/`. It is machine-specific and can be recreated from `pyproject.toml` and `uv.lock`.

### 4.2 Install only selected dependency groups

For a standard development setup, the project can be synchronized with all extras:

```bash
uv sync --all-extras
```

If you only need a particular optional group, use the appropriate extra. For example:

```bash
uv sync --extra dev
uv sync --extra notebooks
```

The `dev` group contains development tools such as pytest and Ruff. The `notebooks` extra contains Jupyter-related tools. The exact groups are defined in `pyproject.toml`.

### 4.3 Select the interpreter in VS Code

1. Open the repository folder in VS Code.
2. Press `Cmd + Shift + P` on macOS, or `Ctrl + Shift + P` on Windows/Linux.
3. Select **Python: Select Interpreter**.
4. Select the interpreter located at:

   ```text
   thermoexhume/.venv/bin/python
   ```

5. For a Jupyter notebook, select the matching `.venv` Python kernel.

On Windows, the interpreter is typically located at `.venv\Scripts\python.exe`.

If VS Code does not show the environment, restart VS Code or use **Enter interpreter path** to select it.

## 5. Update the local main branch

Before starting a new task, update the local `main` branch:

```bash
git switch main
git pull origin main
```

If you are working from a fork, update from the upstream repository instead:

```bash
git fetch upstream
git switch main
git merge upstream/main
```

Synchronize the project environment after pulling changes that modify dependencies:

```bash
uv sync --all-extras
```

Start each new task from the latest `main` branch. This helps reduce merge conflicts and ensures that the work is based on the latest integrated version.

## 6. Create a development branch

Create a separate branch for each independent task. Use a descriptive name that indicates the purpose of the work.

| Prefix | Purpose | Example |
|---|---|---|
| `feature/` | New functionality or modules | `feature/dem-processing` |
| `bugfix/` | Bug fixes | `bugfix/raster-nodata` |
| `docs/` | Documentation | `docs/update-installation-guide` |
| `tests/` | Test additions or improvements | `tests/dem-validation` |
| `refactor/` | Code restructuring without intended behaviour changes | `refactor/relief-module` |

Create and switch to a new branch:

```bash
git switch -c feature/short-description
```

For example:

```bash
git switch -c feature/dem-processing
```

Confirm the active branch:

```bash
git branch --show-current
```

The new branch is based on the branch currently checked out. Therefore, make sure you have updated `main` before creating it.

## 7. Develop the feature

Follow the existing package structure when adding or modifying code. The main Python package is under `src/thermoexhume/`.

Typical contributions include:

- Adding a new Python module or component.
- Improving an existing function or class.
- Implementing or modifying a scientific algorithm.
- Adding unit tests.
- Fixing bugs or improving error handling.
- Improving documentation, examples, or Jupyter notebooks.

For example, a DEM-related feature may involve:

```text
src/
└── thermoexhume/
    └── relief/
        └── dem.py

tests/
└── relief/
    └── test_dem.py
```

Follow the existing naming conventions and module organization. Add tests for new functionality rather than relying only on manual testing.

### 7.1 Python and scientific coding standards

Contributors should:

- Use clear, descriptive names for modules, functions, classes, and variables.
- Follow PEP 8 conventions.
- Add docstrings to public functions and classes.
- Use type hints where appropriate.
- Avoid unnecessary code duplication.
- Keep scientific calculations modular and reusable.
- Explain scientific assumptions, equations, units, and numerical methods.
- Handle invalid inputs and expected failure conditions clearly.

For scientific functions, docstrings should describe the purpose, parameters and units, expected data types and dimensions, method or formulation, return values and units, and relevant scientific references.

### 7.2 Documentation standards

Write documentation in Markdown (`.md`) and follow the existing documentation structure.

When documenting a scientific method:

- Explain the scientific background.
- Describe the equations and define all variables.
- State units and assumptions.
- Cite relevant scientific publications.
- Include practical examples where possible.
- Ensure that code examples match the current package API.

## 8. Manage dependencies with uv

**Do not rely on installing a package manually into the environment.** If a package is required by the ThermoExhume source code or a supported project workflow, declare it in `pyproject.toml` using `uv`.

This keeps the dependency declaration and lockfile synchronized.

### 8.1 Add a core dependency

Use a core dependency when it is required for normal package functionality:

```bash
uv add package-name
```

For example:

```bash
uv add adjustText
```

This updates `pyproject.toml` and `uv.lock`, and installs the dependency in the project environment.

### 8.2 Add a development dependency

Use a development dependency for tools needed to test, lint, build, or maintain the package but not to use its core functionality:

```bash
uv add --dev package-name
```

For example:

```bash
uv add --dev pytest-cov
```

### 8.3 Add an optional dependency

Use an optional dependency for a feature or workflow that users may choose to install separately:

```bash
uv add --optional notebooks package-name
```

For example:

```bash
uv add --optional notebooks jupyterlab
```

The optional group name must match the group defined in `pyproject.toml`.

### 8.4 Synchronize and verify dependencies

After changing dependencies, synchronize the environment:

```bash
uv sync --all-extras
```

Check the dependency changes:

```bash
git diff -- pyproject.toml uv.lock
```

Run the test suite:

```bash
uv run pytest
```

**Important dependency-management principles:**

- Installing a package with `pip install` or `conda install` does not automatically add it to `pyproject.toml`.
- `uv add` is the recommended way to declare a new project dependency.
- Do not copy every package from a local environment into the project dependencies. Some installed packages may be unrelated to ThermoExhume.
- Do not manually edit `uv.lock`; let `uv` update it.
- Commit both `pyproject.toml` and `uv.lock` whenever dependency changes are part of the contribution.
- If a package is imported by the package during normal use, it generally belongs in core dependencies. If it is only needed for tests or development, use the development group.

## 9. Test your changes locally

Run the complete test suite before submitting a Pull Request:

```bash
uv run pytest
```

Run a specific test module when working on a particular component:

```bash
uv run pytest tests/relief/test_dem.py
```

To generate a coverage report:

```bash
uv run pytest --cov=thermoexhume --cov-report=term-missing
```

When adding a new module, tests should cover, as appropriate:

- Normal input conditions.
- Boundary conditions.
- Invalid inputs.
- Missing values and nodata handling.
- Expected numerical results.
- Error handling and failure conditions.

For scientific algorithms, check that numerical results are physically meaningful and consistent with the documented equations, units, and assumptions.

Run Ruff to check code style:

```bash
uv run ruff check .
```

If the project documentation has a configured build command, build it locally and check that pages, equations, references, navigation, and code examples render correctly. Follow the documentation instructions in the repository.

Do not submit code that has not been tested to the extent appropriate for the contribution. Report any known test failures in the Pull Request rather than claiming that all tests pass.

## 10. Review changes and check files before committing

Check the working tree:

```bash
git status
```

Review the changes:

```bash
git diff
git diff --stat
```

If dependencies changed, specifically inspect:

```bash
git diff -- pyproject.toml uv.lock
```

Make sure that only files relevant to the task are included. Do not commit:

- `.venv/` or other local virtual environments.
- `__pycache__/`, `.pyc` files, or generated package/build directories.
- Local editor settings unless the project explicitly intends to share them.
- API keys, passwords, tokens, or other credentials.
- Private or sensitive datasets.
- Large generated DEMs, raster files, or analysis outputs unless explicitly approved for version control.

For OpenTopography, keep the local API key file out of Git. Never paste an API key into source code, notebooks, issue reports, or Pull Requests. Check `.gitignore` before staging files.

## 11. Stage and commit your changes

Stage only the files relevant to the contribution. For example:

```bash
git add src/thermoexhume/relief/dem.py
git add tests/relief/test_dem.py
git add pyproject.toml uv.lock
```

Only stage `pyproject.toml` and `uv.lock` if they were changed as part of the contribution.

Review what is staged:

```bash
git status
git diff --cached
```

Commit with a concise, descriptive message:

```bash
git commit -m "Add DEM processing functionality"
```

Other examples:

```bash
git commit -m "Add tests for DEM validation"
git commit -m "Fix raster nodata handling"
git commit -m "Update installation documentation"
git commit -m "Add dependency for sample label plotting"
```

Avoid using `git add .` unless you have carefully checked the working tree and confirmed that no credentials, private data, or generated files will be staged.

## 12. Push the development branch to GitHub

For the first push of a new branch:

```bash
git push -u origin feature/short-description
```

For subsequent pushes to the same branch:

```bash
git push
```

Replace `feature/short-description` with the actual branch name.

Pushing a branch does not merge it into `main`. The changes remain isolated until a Pull Request is reviewed and merged.

## 13. Create a Pull Request

After pushing the branch:

1. Open the ThermoExhume repository: <https://github.com/birajborgohain/thermoexhume>
2. Select **Pull requests**.
3. Click **New pull request**.
4. Select the correct branches:
   - **Base:** `main`
   - **Compare:** your development branch, for example `feature/dem-processing`
5. Confirm the direction is:

   ```text
   feature/dem-processing  →  main
   ```

6. Click **Create pull request**.
7. Add a clear title and description.

### 13.1 Suggested Pull Request description

A useful Pull Request description should include:

- **Purpose:** What problem does the contribution solve?
- **Changes:** Which modules, functions, tests, dependencies, or documentation were added or modified?
- **Scientific method:** Which equations, assumptions, or algorithms were implemented, where relevant?
- **Dependencies:** Were any packages added, removed, or changed? If so, were `pyproject.toml` and `uv.lock` updated?
- **Testing:** Which tests and checks were run, and what were the results?
- **References:** Which scientific publications or technical resources support the implementation?

Example:

**Title:** Add DEM processing functionality

**Description:**

This Pull Request introduces DEM-processing functionality to ThermoExhume.

Changes include:
- Addition of the DEM-processing module.
- Handling of raster metadata and nodata values.
- Addition of unit tests for DEM input and validation.
- Updates to documentation and examples.

Testing:
- `uv run pytest`
- `uv run ruff check .`

## 14. Code review and responding to feedback

The project maintainer reviews Pull Requests targeting `main`. The review may include:

1. Code structure and implementation.
2. Scientific methodology and numerical assumptions.
3. Input validation and error handling.
4. Unit tests and numerical results.
5. Documentation and examples.
6. Dependency changes and reproducibility.

A contributor may be asked to make changes. To update an existing Pull Request, continue working on the same development branch, then commit and push the updates:

```bash
git add relevant/files
git commit -m "Address review comments"
git push
```

The new commits will automatically appear in the existing Pull Request.

The project maintainer is responsible for approving and merging contributions unless the contributor has explicitly been authorized to do so.

## 15. Update the local repository after a Pull Request is merged

After the Pull Request has been merged, update your local `main` branch:

```bash
git switch main
git pull origin main
```

Synchronize the environment in case the merged changes include dependency updates:

```bash
uv sync --all-extras
```

Optionally delete the local development branch once it is no longer needed:

```bash
git branch -d feature/short-description
```

The remote branch can also be deleted on GitHub after merging, provided no further work is needed on it.

For the next contribution, always start from the latest `main` branch and create a new development branch.

## 16. Reporting issues and suggesting improvements

Report bugs, unexpected numerical behaviour, installation problems, and documentation errors through GitHub Issues:

<https://github.com/birajborgohain/thermoexhume/issues>

Include:

- A clear description of the problem.
- Steps to reproduce it.
- Relevant error messages or traceback.
- Python and ThermoExhume versions.
- Operating system and environment information.
- A minimal example or input dataset, where possible.
- Expected and actual behaviour.

For scientific or numerical issues, also include relevant equations, parameter values, units, and references where appropriate. Do not include passwords, API keys, or other credentials in an issue. Check whether a similar issue has already been reported before opening a new one.

## 17. Branch management summary

| Branch | Purpose |
|---|---|
| `main` | Stable, reviewed integration branch |
| `feature/` | New functionality and Python modules |
| `bugfix/` | Bug fixes and computational corrections |
| `docs/` | Documentation and tutorial improvements |
| `tests/` | New or improved automated tests |
| `refactor/` | Code structure improvements |

The `main` branch should contain reviewed and tested contributions. New functionality, bug fixes, tests, and documentation improvements should be developed in separate branches and submitted through Pull Requests.

## 18. Quick reference: commands for a new contribution

The following is a compact workflow for contributors who have already installed Git, Python, and `uv`.

```bash
# Clone the repository (first-time setup only)
git clone https://github.com/birajborgohain/thermoexhume.git
cd thermoexhume

# Create/synchronize the project environment
uv sync --all-extras

# Update main before starting a new task
git switch main
git pull origin main
uv sync --all-extras

# Create and switch to a development branch
git switch -c feature/short-description

# Develop code, tests, and documentation...

# Add a dependency if the feature requires one
uv add package-name

# Or add development-only / optional dependencies
uv add --dev package-name
uv add --optional notebooks package-name

# Synchronize and test
uv sync --all-extras
uv run pytest
uv run ruff check .

# Review changes
git status
git diff
git diff -- pyproject.toml uv.lock

# Stage relevant files and commit
git add relevant/files
git commit -m "Describe the contribution"

# Push the branch
git push -u origin feature/short-description

# Open a Pull Request on GitHub:
# feature/short-description -> main

# After the PR is merged, update the local main branch
git switch main
git pull origin main
uv sync --all-extras
```

## 19. General contribution principles

To maintain reliable and reproducible scientific software:

1. **Use development branches:** Do not develop directly on `main`.
2. **Keep contributions focused:** Each branch and Pull Request should address a clearly defined task.
3. **Test your code:** Run appropriate tests before submitting changes.
4. **Document scientific methods:** Explain equations, assumptions, units, and references.
5. **Maintain reproducibility:** Keep dependency declarations and `uv.lock` synchronized.
6. **Communicate clearly:** Describe contributions and respond to review comments.
7. **Avoid unrelated changes:** Do not include unrelated modifications in a Pull Request.
8. **Protect credentials and data:** Never commit API keys, passwords, or private datasets.
9. **Respect the review process:** The project maintainer is responsible for reviewing and merging contributions into `main`.

---

**Thank you for contributing to ThermoExhume!**

Your contributions help improve the scientific capabilities, reliability, reproducibility, and usability of ThermoExhume for the wider research community.

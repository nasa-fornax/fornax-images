# AGENTS.md

## Project Overview

This repository contains Docker images for the [Fornax Platform](https://github.com/nasa-fornax/fornax-images). It produces JupyterHub computing environments for NASA science workflows. Each image is defined in its own directory with a `Dockerfile`.

## Repository Structure

- **`jupyter-base/`** – Custom JupyterLab base image matching the Jupyter docker-stacks `base-notebook`.
- **`fornax-base/`** – Base image all other Fornax images inherit from. Contains Jupyter and core science tools. Defines `ONBUILD` triggers that process `build-*` scripts, `conda-{env}.yml`, and `requirements-{env}.txt` files in child images.
- **`fornax-main/`** – Main Fornax image with multiple notebook kernels and demo notebook environments.
- **`fornax-hea/`** – High-energy astrophysics image (includes HEASoft).
- **`fornax-nb/`**, **`archive-nb/`** – Notebook environment images.
- **`fornax-jupyter/`** – Final Jupyter deployment image.
- **`env-*/`** – Software environment images (e.g., `env-core`, `env-heasoft`, `env-ciao`, `env-fermi`, `env-sas`, `env-assets`). These contain domain-specific tools and are built as intermediate layers.
- **`scripts/`** – Build tooling. `build.py` is the primary build script.
- **`tests/`** – Pytest test files, one per image (e.g., `test_fornax_base.py`), plus `common.py` with shared test utilities.
- **`introduction.md`**, **`changes.md`** – Shared documentation files copied into images during build.

## Image Build Order

```
jupyter-base → fornax-base → [science environment images] → env-assets → fornax-jupyter
```

The science environment images (`env-core`, `fornax-nb`, `archive-nb`, `env-heasoft`, `env-ciao`, `env-fermi`, `env-sas`, `fornax-main`, `fornax-hea`) can all be built **in parallel** after `fornax-base`, with one exception: `env-heasoft` and `env-sas` must be built together (sequentially, `env-heasoft → env-sas`).

After all science environment images are built, `env-assets` is built, followed by `fornax-jupyter`.

## Building Images

Use `scripts/build.py` for all build operations:

```bash
# Build a single image locally
python scripts/build.py --build <image-name>

# Build with a custom tag
python scripts/build.py --build --tag <tag> <image-name>

# Build and push to registry
python scripts/build.py --build --push <image-name>

# List software environment images
python scripts/build.py --list-envs

# Dry run (shows commands without executing)
python scripts/build.py --build --dryrun <image-name>
```

For local development, `local_build.sh` provides a convenience wrapper:

```bash
./local_build.sh build <image-name>          # build locally
./local_build.sh run <image-name> <tag>      # run interactively
```

Images are tagged as `ghcr.io/nasa-fornax/fornax-images/<image-name>:<tag>` (tag defaults to the current branch name).

## Running Tests

Tests use **pytest** and run inside the built Docker containers (the repo is mounted at `/opt/workspace/repo-code`). Each image has a corresponding test file in `tests/` (e.g., `test_fornax_base.py`).

```bash
# Run tests for the build scripts (no Docker required)
pytest -v tests/test_build_code.py

# Run tests for a specific image inside its container
docker run -i --rm -v .:/opt/workspace/repo-code \
  ghcr.io/nasa-fornax/fornax-images/<image-name>:<tag> \
  bash -c "pytest -s -v /opt/workspace/repo-code/tests/test_<image_name>.py"
```

The `tests/common.py` module provides `CommonTests` with shared helpers like `run_cmd()` for executing shell commands inside containers.

Test cache directory is configured to `/tmp/cache` via `tests/pytest.ini`.

In CI, tests can be skipped by including `[skip-tests]` in the commit message.

## CI/CD Workflows

Located in `.github/workflows/`:

- **`image-build.yml`** – Manually triggered (`workflow_dispatch`) workflow to build and push images. Accepts space-separated image names; quoted groups build serially. Tests run inline after each build (skippable with `[skip-tests]` in the commit message).
- **`run-tests.yml`** – Runs pytest inside built containers. Can be triggered manually (`workflow_dispatch`) or called from other workflows (`workflow_call`).
- **`check-build-code.yml`** – Runs `test_build_code.py` on pushes that modify `scripts/` or the build test file.
- **`release.yml`** – Creates a GitHub release, exports environment lock files to GitHub Pages, retags images, and triggers AMI release.
- **`ami-build.yml`** – Triggers AMI builds for specified images.
- **`clean-ecr.yml`** – Cleans up ECR images for a given tag.

## Coding Conventions

- **Python** is the primary scripting language (build scripts, tests).
- **No `pyproject.toml` or `setup.py`** – this is not an installable Python package. Dependencies are managed per-image via `requirements-{env}.txt` files and conda YAML files.
- **`uv`** is used for Python virtual environment management inside images (`uv venv`, `uv pip`).
- **Copyright headers** – All source files include `# Copyright 2026, University of Maryland, All Rights Reserved`.
- Environment paths follow the pattern `$ENV_DIR/<env-name>` (default `ENV_DIR=/opt/envs`).
- Notebook environments are named `py-{notebook-name}`.

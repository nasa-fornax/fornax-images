# AGENTS.md

This repository builds Docker images for the [Fornax Platform](https://github.com/nasa-fornax/fornax-images) — JupyterHub computing environments for NASA science workflows. Read `GLOSSARY.md` for domain terminology before making changes.

## Writing Style

Be brief and to the point. Write in plain human language — no filler, no jargon walls, no restating what the user already knows. Say what changed, why, and what to watch out for. If a sentence doesn't add information, cut it.

## Repository Map

```
jupyter-base/          # Foundation image (Ubuntu + JupyterLab base)
fornax-base/           # Shared base with ONBUILD triggers — all other images inherit from this
├── scripts/           # Shared setup scripts (setup-pip-env, setup-conda-env, etc.)
├── apt.txt            # OS packages
└── Dockerfile         # ⚠️ DANGER ZONE — ONBUILD triggers affect every downstream image

env-core/              # Core Python, R, Julia environments
env-heasoft/           # HEASoft environment
env-ciao/              # CIAO environment
env-fermi/             # Fermi tools environment
env-sas/               # SAS environment (depends on env-heasoft)
env-assets/            # Scratch-based collector — gathers notebooks, kernels, lock files

fornax-nb/             # Demo notebook environments
archive-nb/            # Archived notebook environments
fornax-main/           # ⚠️ LEGACY — multi-env image, planned for retirement
fornax-hea/            # ⚠️ LEGACY — multi-env HEA image, planned for retirement
fornax-jupyter/        # Final deployment image served to users

scripts/
├── build.py           # ⚠️ DANGER ZONE — primary build tool, do not break
├── ami-builder.py     # AMI build trigger
└── locks-index.py     # Lock file index generator

tests/
├── common.py          # Shared test helpers (run_cmd, CommonTests)
├── pytest.ini         # Pytest config (cache_dir = /tmp/cache)
├── test_build_code.py # Build script tests (no Docker required)
└── test_<image>.py    # Per-image tests (run inside containers)

.github/workflows/     # ⚠️ DANGER ZONE — CI/CD pipelines
docs/adr/              # Architecture Decision Records
GLOSSARY.md            # Domain terminology — read this first
```

## Image Dependency Graph

```
jupyter-base → fornax-base → ┬─ env-core ──────────┐
                              ├─ fornax-nb ─────────┤
                              ├─ archive-nb ────────┤
                              ├─ env-heasoft → env-sas ─┤
                              ├─ env-ciao ──────────┤
                              ├─ env-fermi ─────────┤
                              ├─ fornax-main (legacy)┤
                              └─ fornax-hea (legacy)─┤
                                                     ↓
                                                env-assets → fornax-jupyter
```

All science environment images build in parallel after `fornax-base`, except `env-sas` which requires `env-heasoft` first. After all complete, `env-assets` collects artifacts, then `fornax-jupyter` is built last.

## Build System

Use `scripts/build.py` for all build operations. Never call `docker build` directly.

```bash
# Build a single image
python scripts/build.py --build <image-name>

# Build with a custom tag
python scripts/build.py --build --tag <tag> <image-name>

# Dry run — shows commands without executing
python scripts/build.py --build --dryrun <image-name>

# List software environment images
python scripts/build.py --list-envs
```

For local development:

```bash
./local_build.sh build <image-name>
./local_build.sh run <image-name> <tag>
```

Images are tagged as `ghcr.io/nasa-fornax/fornax-images/<image-name>:<tag>`. Tag defaults to the current branch name.

## Running Tests

```bash
# Build script tests — no Docker required
pytest -v tests/test_build_code.py

# Image tests — run inside the built container
docker run -i --rm -v .:/opt/workspace/repo-code \
  ghcr.io/nasa-fornax/fornax-images/<image-name>:<tag> \
  bash -c "pytest -s -v /opt/workspace/repo-code/tests/test_<image_name>.py"
```

Each image has a corresponding `tests/test_<image_name>.py`. Shared helpers live in `tests/common.py`.

## Coding Conventions

- **Copyright header** — Every source file starts with: `# Copyright 2026, University of Maryland, All Rights Reserved`
- **Python style** — `snake_case` for functions/variables, `CamelCase` for classes. No type hints required.
- **Imports** — Standard library first, then third-party.
- **No pyproject.toml** — This is not an installable package. Do not create one.
- **Environment paths** — Follow `$ENV_DIR/<env-name>` (default `/opt/envs`).
- **Notebook environments** — Name them `py-{notebook-name}`.
- **Shell scripts** — Use `bash`. Include copyright header as a comment.

## Danger Zones

Do not modify these without explicit human approval. Changes here cascade across the entire build system.

| Path | Why it's dangerous |
|---|---|
| `fornax-base/Dockerfile` | ONBUILD triggers affect every downstream image |
| `jupyter-base/Dockerfile` | Upstream base — changes cascade everywhere |
| `scripts/build.py` | Build backbone — breaking it breaks all CI |
| `IMAGE_ORDER` in `build.py` | Build ordering — wrong order = broken builds |
| `.github/workflows/` | CI/CD pipelines — misconfiguration can push broken images |
| `fornax-jupyter/Dockerfile` | Final deployment image — directly user-facing |

## Legacy Images

`fornax-main` and `fornax-hea` use an older multi-stage copy pattern where multiple environments are assembled into one large image. These are kept for backward compatibility and are **planned for retirement**. Do not extend them or use them as a pattern for new images. You may still modify them if explicitly asked (e.g., version bumps, bug fixes).

## Common Tasks

### Adding a Python package to an existing environment

1. Find the image directory for the target environment (e.g., `env-core/`).
2. Add the package to the appropriate `requirements-{env}.txt` file.
3. Run `python scripts/build.py --build --dryrun <image-name>` to verify.

### Adding a new build script to a child image

1. Create a `build-<name>.sh` script in the image directory.
2. Start with the copyright header and `#!/bin/bash -e`.
3. The ONBUILD triggers in `fornax-base` will automatically copy and execute it during build.
4. Add a test in `tests/test_<image_name>.py` to verify the script's effects.

### Updating a tool version

1. Find where the version is pinned (Dockerfile, build script, requirements file, or conda YAML).
2. Update the version.
3. If the tool has a test, update the expected version in the test file.
4. Run `python scripts/build.py --build --dryrun <image-name>` to verify.

### Adding a test for an image

1. Open (or create) `tests/test_<image_name>.py`.
2. Import helpers from `tests/common.py` — use `CommonTests.run_cmd()` for shell commands.
3. Follow existing test patterns: check environment variables, file existence, tool versions.
4. Run locally with: `pytest -v tests/test_build_code.py` (for build script tests).

### Modifying CI workflows

1. Workflows live in `.github/workflows/`.
2. `image-build.yml` is the primary build workflow — triggered manually via `workflow_dispatch`.
3. `run-tests.yml` runs image tests — called by `image-build.yml` or triggered manually.
4. Test CI changes with `[skip-tests]` in the commit message to skip slow container tests.

## Verification Checklist

Run these before proposing any changes. Do not commit, push, or merge — leave changes for human review.

```bash
# Build script tests (no Docker required)
pytest -v tests/test_build_code.py

# If Dockerfiles were changed: verify the build command
python scripts/build.py --build --dryrun <image-name>
```

## Architecture Decisions

### ONBUILD pattern for child image setup

Child images that inherit from `fornax-base` get automatic environment setup through ONBUILD triggers in the base Dockerfile. A child image only needs to add a `build-*.sh` script, a `requirements-{env}.txt`, or a `conda-{env}.yml` file — the ONBUILD triggers copy these into `$HOME/build`, run the shared `setup-pip-env` / `setup-conda-env` scripts, execute any custom build scripts, then clean up. This means adding a new science environment is a matter of dropping files into a directory, not writing Dockerfile boilerplate.

The alternative was a shared Makefile or base script that each child image would call explicitly, but that pushes build convention enforcement onto the image author and invites divergence. ONBUILD keeps the convention in one place and makes it impossible to skip.

### Micromamba as the conda-compatible environment manager

We use micromamba instead of full conda or mamba. Micromamba is a single statically-linked binary — fast to download, fast to execute, and adds minimal image size. It handles everything we need: creating named environments, installing packages from conda-forge, and managing environment metadata.

This choice also keeps the door open for a future migration to pixi, which shares micromamba's resolver and single-binary philosophy but adds project-level dependency management.

Considered alternatives:
- **Full conda (Miniconda/Miniforge)**: significantly larger install, slower solver, includes components we don't use.
- **Mamba**: faster solver than conda but still ships a full Python runtime and conda infrastructure.

### uv for Python package installation

We use `uv pip` instead of plain pip for creating Python virtual environments and installing requirements. uv is dramatically faster than pip — often 10-50x — which matters when building multiple environments in CI where build time directly affects feedback loops and costs.

Considered alternatives:
- **pip**: standard, universal, but slow for large dependency trees typical in science environments.

## CI/CD Workflows

| Workflow | Trigger | Purpose |
|---|---|---|
| `image-build.yml` | `workflow_dispatch` | Build and push images |
| `run-tests.yml` | `workflow_dispatch` / `workflow_call` | Run pytest in containers |
| `check-build-code.yml` | Push (when `scripts/` changes) | Run `test_build_code.py` |
| `release.yml` | Manual | Create release, retag images, export locks |
| `ami-build.yml` | Manual | Trigger AMI builds |
| `clean-ecr.yml` | Manual | Clean up ECR images |

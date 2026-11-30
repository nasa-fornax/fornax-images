# Fornax Images

Docker images for the Fornax Platform — JupyterHub computing environments for NASA science workflows.

## Language

### Images

**Image**:
A Docker image produced by this repository. Each image is defined by a directory at the repo root containing a `Dockerfile`.
_Avoid_: container, package

**jupyter-base**:
Custom JupyterLab foundation **Image** based on Ubuntu, modeled on Jupyter's `base-notebook`. Defines the OS user and core directory conventions.

**fornax-base**:
Shared base **Image** that all other Fornax images inherit from. Supplies common tools, **ONBUILD Triggers**, and directory conventions.

**fornax-jupyter**:
Final deployment **Image** that assembles notebook assets and Jupyter configuration for serving to users.

**Science Environment Image**:
An intermediate **Image** that builds a domain-specific software **Environment** (e.g., `env-core`, `env-heasoft`, `env-ciao`, `env-fermi`, `env-sas`).
_Avoid_: software image, env image

**env-assets**:
A `scratch`-based collector **Image** that gathers **Notebooks**, **Kernels**, and **Lock Files** from other images. It does not contain a software **Environment** itself.

### Environments and Kernels

**Environment**:
A package installation prefix used to run software. Created by either a **Requirements File** (via `uv pip`) or a **Conda YAML** (via micromamba). Lives under `ENV_DIR`.
_Avoid_: venv, virtualenv, conda env (when speaking generically)

**Kernel**:
A Jupyter kernelspec that tells JupyterLab how to launch an **Environment**. The **Environment** is the runtime; the **Kernel** makes it selectable in notebooks.

**Notebook Environment**:
A per-notebook Python **Environment**, conventionally named `py-{notebook-name}`, built from that notebook's requirements.
_Avoid_: notebook kernel, notebook venv

**Default Environment**:
The **Environment** activated when a user opens a terminal. Set via `DEFAULT_ENV`; varies by **Image** (e.g., `python3`, `heasoft`, `sas`).

### Build Artifacts

**Build Script**:
A shell script named `build-*.sh` in a child image directory. Copied into the image and executed during build by **ONBUILD Triggers**.
_Avoid_: setup script, install script

**Requirements File**:
A pip requirements file named `requirements-{env}.txt`. Processed by `setup-pip-env` to create a Python **Environment** with `uv`.

**Conda YAML**:
A file named `conda-{env}.yml`. Processed by `setup-conda-env` to create a named **Environment** with **Micromamba**.

**Lock File**:
Recorded metadata about resolved **Environment** state, stored under `LOCK_DIR`.

### Tools

**Micromamba**:
Single-binary conda-compatible **Environment** manager used in the base image. Chosen for speed and minimal footprint.
_Avoid_: conda, mamba (when referring to the tool used in this repo)

**uv**:
Fast Python package installer used instead of pip. Creates **Environments** and installs **Requirements Files**.
_Avoid_: pip (when referring to the tool used in this repo)

### Build System

**ONBUILD Trigger**:
A deferred Dockerfile instruction in **fornax-base** that executes when a child image is built from it. Copies **Build Scripts**, **Requirements Files**, and **Conda YAMLs** into the build context and runs them.

**IMAGE_ORDER**:
The ordered list of **Images** in `scripts/build.py` that controls build, push, and retag sequence.

**Builder**:
The class in `scripts/build.py` that holds build parameters and implements image build, push, and retag operations.

**SOFTWARE_IMAGES**:
A derived subset of **IMAGE_ORDER** consisting of `env-*` and `*-nb` images, excluding **env-assets**.

### Paths

**ENV_DIR**:
Root directory for **Environments**, conventionally `/opt/envs`.

**NOTEBOOK_DIR**:
Directory for notebook content, set to `/opt/notebooks`.

**KERNEL_DIR**:
Directory for Jupyter **Kernel** specs, set to `/opt/jupyter/share/jupyter/kernels`.

**LOCK_DIR**:
Directory for **Lock Files**, set to `/opt/envs/lock`.

**MAMBA_ROOT_PREFIX**:
**Micromamba**'s root prefix, normally `$ENV_DIR/base`. Its `envs` symlink points to `ENV_DIR` so **Environments** can be addressed by name.

**SUPPORT_DATA_DIR**:
Alias and mount location for calibration and reference data, `/opt/support-data` linking to `/support-data`.

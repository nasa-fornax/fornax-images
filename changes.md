<!--
Copyright 2026, University of Maryland, All Rights Reserved
-->

# Latest Changes

## dev
- Add how-to notebooks to ~/fornax-notebooks
- Merge the XMM sas environment to heasoft. A symlink sas -> heasoft is added for backward compatibility. The user does not change code.
- Consolidate the demo notebook environment to a demo_notebooks environment.
- Add an environment for the spherex_spectrophotometry notebook.
- Upgrade fermi-tools to 2.5.4.
- Upgrade ciao to 4.19.0.
- Update fornax-labextension to 0.1.32:
  - Add Webspec and info icons under Tools in the Launcher.
  - Add Xspec plotting tool to the launcher.
- Jupyterlab now starts from / instead of home directory. The latter is the preferred dir (#245).
- Add a symlink to `/collaboration` in the home directory.
- Add notebook-intelligence extension along with HEASARC MCP.
- Pre-install copilot and claude CLI.
- Add xspec-compilers to the heasoft environment for xspec local models.
- Upgrade fviewer to 0.5.2 with more plotting features.

## 26.1204
- (Hot fix): Fix mast-tutorial kernel name.

## 26.1203
- Upgrade heasoft to 6.37.1.
- Upgrade Julia to 1.10.14.
- Change the location of the support data to /support-data.
- Update fornax-labextension to 0.1.31:
  - Add Search box for documentation to jupyter lab top-right area.
  - Add the rendered notebooks to the launcher.
  - Fix the visibility of notebook kernels in the launcher.
  - Add icons for kernel description to the launcher.
- Bump jdaviz to jdaviz >= 5.1.

## 26.1027
- Update fornax-labextension to 0.1.25:
  - Add MAST schema browser to the launcher.
  - Add a warning when saving read-only notebooks.
- Update fviewer to 0.4.0 with several enhancements and fixes.
- Make Jupytext notebooks save all their metadata by default.
- Bug fixes:
  - Fix the value PYTHON_VERSION

## 26.0914
- Expose the MAST and IRSA environments in the Jupyterlab launcher.
- Upgrade the default python to 3.13.
- Update fornax-labextension to 0.1.22: Change the label Introduction to Tutorials.
- Add s3archive script to help efficiently archive data to ~/s3-storage.
- Bug fixes and enhancements:
  - Firefly now uses IRSA's cloud backend.

## 26.0814
- Hotfix for the missing /opt/support-data symlink.

## 26.0731
- Bug fixes and enhancements:
  - Security updates.
  - Fix issue where some ciao tasks fail with numpy>=2.5 (#192).
  - Use scratch for jupyter local files instead of ~.

## 26.0717
- Upgrade fermitools to 2.5.1 and fix the fermipy dependencies.
- Add a symlink to /scratch in the home folder.
- Bug fixes and enhancements:
  - Fix files permissions in the /opt/envs
  - Fix cotnainer time zone.
  - Fix oom_watch script.
  - Update the repo url for mast notebooks.

## 26.0703
- Add Fermi GBM environment.
- Security updates

## 26.0630
- Build infrastructure refactor to separate the environments.
- Add an experiment script to watch for and stop out-of-memory processes.
- Bug fixes:
  - Fix 'Open in a New Browser Tab'.
- Launcher style enhancements (fornax_labextension==0.1.21).

## 26.0608
- Add MAST notebooks.
- Updates Fornax notebooks to pull new fixes.

## 26.0520
- Bug fixes:
  - Update fornax-labextension fix culling bug.
- Updates to help with xspec interactive sessions: 
  - Add xspec jupyterlab extension for plotting.
  - Enable help commands inside terminals.
- Add a beta version of the fviewer: the fits image and table viewer

## 26.0423
- Bug fix:
  - Missing jupyter_keepalive

## 26.0401
- Update fornax-labextension to 0.1.17, which includes:
  - Absorb jupyter_cpu_alive
  - Style changes for the launcher.
  - Disable terminal culling when a there CPU activity.
- Install jdaviz in the main jupyter environment.

## 26.0302
- Add tex processing with tectonic and enable exporting notebooks as pdf.
- Add the environment for SPHEREx Source Discovery Tool.

## 26.0223
- Add ML tools to the python3 environments.
- Expose the image version as a variable FORNAX_SOFTWARE_VERSION.
- Make standard compilers available by default.
- Disable notebook-updates to avoid confusion with the installed environments.

## 26.0204
- Add a kernel warmer script

## 26.0202
- Update heasoft to 6.36 and ciao to 4.18.0
- Add basic astronomy packages to julia
- Add archive notebooks for IRSA and HEASARC.
- Update Fornax menu to separate the introduction from changelog and use markdown viewer (labextension: 0.1.14).

## 26.0119
- Add R and Julia environments
- CALDB now uses data from AWS S3.

## 26.0112
- Fix user names in some environment variables.

## 26.0109
- Updates to support FSX user storage.
- Update fornax-labextension to open spawn page in the same tab (v0.1.9) and display HTM files (v0.1.10).

## 25.1120
- Update fornax-labextension to open hub links (hub control and logout) in the page (v0.1.8).
- Make setup-conda-env and setup-pip-env generic.
- Updates to the deployment infrastructure (kernel files in the images).
- Terminals now call ~/.bashrc (#125).
- Several fixes and updates:
  - Add pip to the jupyter environment for extension installs.
  - Fix tractor install.
  - Fix `%pip` in notebooks (#122).
  - Update lsdb in the ztf environment.
  - Add terminal culling.

## 25.1006
- Add XMM SAS software to the high energy image.
- Add s3fs to python3 and the high energy environments.
- remove notebook-intelligence as it slows startup.
- Updates to support the software AMI.

## 25.0923
- Install notebook-intelligence extension for AI code assistance.
- Add conda/mamba alias that point the user to micromamba (issue #101).
- make folders in the notebooks folder writable; files are read-only. Fix #98
- Move all apt installs to fornax-base to allow portability to fornax-slim #95
- Allow user-installed extensions in code-server to persist #102

## 25.0904
- Fix vscode extension

## 25.0903
- Rebuild to pick the new deployed notebook kernels: `ztf_ps1_crossmatch` and `spectra_collector`.
- Make the fornax-notebooks read-only. Modified notebooks need to be saved elsewhere.
- Bug fixes (issues #87, #86).

## 25.0829
- Add 'Update Notebooks' to Fornax menu (fornax-labextension = 0.1.5).
- Fix Firefly and dask installations.
- Fix calibration database CALDB setup for the heasoft and ciao environments in the high energy image.
- Update kernels for renamed notebook light_curve_generator -> light_curve_collector.
- Build updates to allow for portable software environments (through AMI) and a slim final container image.

## 25.0821
- Update fornax-labextension to get the updated links.
- Add ciao and fermitools to the high energy image.
- Add `/opt/support-data` that points to a sharing location for data used by the software.

## 25.0714
- Fix notebook scrolling jumps (caused by jupyterlab-myst) by setting a default windowing mode in the notebook app.
- Change location of installed software to allow for portability. Lock files are now
  under `LOCK_DIR=$ENV_DIR/lock`
- Add a script `update-notebooks.sh` that the user can run instead of doing the update
  at startup (can slow the startup).

## 25.0630
- Switch to using a separate environment for each notebook. Each notebook has a matching
  environment (or kernel) with a name that starts with `py-`, e.g. `py-multiband_photometry`,
  `py-light_curve_classifier`. These can be selected from the kernel drop down menu when the 
  notebook is launched. To activate one of these environments on the terminal, run:
  `source /opt/envs/py-multiband_photometry/bin/activate` for `py-multiband_photometry` for example.
- Add fornax-labextension, which adds a Fornax top menu, items in the Launcher, and controls the
  display of the `py-*` kernels in the launcher.
- Jupyterlab is run in the conda base environment. The default kernel `python3` contains 
  general astronomy tools (now managed with pip instead of conda).
- Lock files that list the packages in each environment are stored in the folder `$LOCK_DIR`.
  The same files are also available on github for every image release.


## 25.0504
- Fix openvscode-server by using jupyter-openvscodeserver-proxy instead of jupyter-vscode-proxy.
- Update packages to the latest possible.

## 25.0320
- Add jdaviz (and dependencies) to support JWST notebooks.
- Update python to 3.12 (and iupyterlab==4.3.6, jupyterhub==5.2.1, notebook==7.3.3).
- Update various other packages to the latest.

## 24.1126
- The primary conda environment is changed to `notebook`. It is the environment
where the notebooks should be run. With this change, the dask extension should
work naturally.
- Added the openvscode extension.
- Updates to prevent sessions with CPU activity from being stopped. The policy now is:
    - If there is CPU activity, the notebook will not be stopped, even if the browser
    is closed.
    - If there is no activity (e.g. the notebook or browser tab is closed),
    the session terminates after 15 min. 
- The notebooks are updated automatically using `nbgitpuller` and they are
stored in the user's home directory. The update policy for `nbgitpuller`can be found
[here](https://nbgitpuller.readthedocs.io/en/latest/topic/automatic-merging.html#topic-automatic-merging).
The summary is:
    - 1. A file that is changed in the remote repo but not in the local clone will be updated.
    - 2. If different lines are changed by both the remote and local clone, the remote
    changes will be merged similar to case 1.
    - 3. If the same lines are changed by both the remote and local clone, the local
    changes are kept and the remote changes are discarded.
    - 4. If a file is deleted locally but still present in the remote repo, it will be restored.
    - 5. If a new file is added in the locall clone, and the remote repo has a new file with
    the same name, the local copy will be renamed by adding `_<timestamp>`, and the remote copy
    will be used.
If the user has a file (it can be empty) called `.no-notebook-update.txt` in their home
directory, then `nbgitpuller` will not be used and the notebook folder in the home
directory will **not** be updated.
- Switched to using conda yaml files to keep track of the installed software.
#!/bin/bash
# Copyright 2026, University of Maryland, All Rights Reserved

# Copy archive-specific notebooks
set -eu

# if NOTEBOOK_DIR is not defined; return or exit
if test -z $NOTEBOOK_DIR; then
    # since this script is sourced, we return
    echo "NOTEBOOK_DIR not defined; returning ..."
    return 0
fi

# First clone them
bash /usr/local/bin/clone-notebooks.sh irsa
bash /usr/local/bin/clone-notebooks.sh mast
bash /usr/local/bin/clone-notebooks.sh heasarc

## -------- START IRSA notebooks -------- ##

# setup the kernel
cd $NOTEBOOK_DIR/irsa-tutorials
# remove packages already in the jupyter env
sed -i -e '/jupytext/d' -e '/jupyterlab-myst/d' -e '/firefly-extensions/d' requirements-irsa-tutorials.txt
# mv requirements-irsa-tutorials.txt requirements-py-irsa-tutorials.txt
# setup the environment
setup-pip-env <<< yes

# fix kernel names for irsa
for nb in `find . -name '*.md'`; do
    $JUPYTER_DIR/bin/jupytext --set-kernel irsa-tutorials $nb
done

# SPHEREx is special
cd $NOTEBOOK_DIR/irsa-tutorials
cd spherex/spherex_source_discovery
mv conda-spherex_sdt.yml conda-py-spherex_sdt.yml
setup-conda-env <<< yes

nb=spherex_source_discovery_tool_demo.md
$JUPYTER_DIR/bin/jupytext --set-kernel py-spherex_sdt $nb
# --- #
cd $NOTEBOOK_DIR/irsa-tutorials
cd spherex/spherex_spectrophotometry
mv conda-spherex_spt.yml conda-py-spherex_spt.yml
setup-conda-env <<< yes

nb=spherex_spectrophotometry_tool.md
$JUPYTER_DIR/bin/jupytext --set-kernel py-spherex_spt $nb
## -------- END IRSA notebooks -------- ##


## -------- START HEASARC notebooks -------- ##
# All notbeooks are using the heasoft environment for now.

## -------- END HEASARC notebooks -------- ##

## -------- START MAST notebooks -------- ##

# setup the kernel
cd $NOTEBOOK_DIR/mast-tutorials
setup-pip-env <<< yes

# fix kernel names for mast
for nb in `find . -name '*.ipynb'`; do
    jq '.metadata.kernelspec = {"display_name": "mast-tutorials", "language": "python", "name": "mast-tutorials"}' $nb > temp.ipynb
    mv temp.ipynb $nb
done
## -------- END MAST notebooks -------- ##

rm -rf /tmp/*
#!/usr/bin/bash
# Copyright 2026, University of Maryland, All Rights Reserved


# exit on failure; error on undefiend vars; print commands
set -eux
set -o pipefail

# Location of support data
if [ -z $SUPPORT_DATA_DIR ]; then
    echo "ERROR: SUPPORT_DATA_DIR not defined"
    exit 1
fi

# Variables
FERMITOOLS_VERSION=2.5.4
FERMIPY_VERSION=1.5

# install Fermitools
WORKDIR=/tmp/fermi
mkdir -p $WORKDIR
cd $WORKDIR

rm -rf * > /dev/null 2>&1

cat <<EOF > conda-fermi.yml
name: fermi
channels:
  - fermi
  - conda-forge
dependencies:
  - fermitools=$FERMITOOLS_VERSION
  - fermipy=$FERMIPY_VERSION
  - pip
  - pip:
    - pytest
EOF

# Use the yml to create the ciao env
bash /usr/local/bin/setup-conda-env  <<< yes


# (re)move data files;
bash /usr/local/bin/map-data.sh $ENV_DIR/fermi/share/fermitools/refdata fermitools-${FERMITOOLS_VERSION}

# clean
cd $HOME
rm -rf $WORKDIR

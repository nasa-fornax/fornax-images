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


HEASOFT_ENV=$ENV_DIR/heasoft
UBUNTU_VERSION=${SAS_UBUNTU_VERSION:-24.04}
SAS_VERSION=${SAS_VERSION:-22.1.0}
XMMSAS_DIR=$HEASOFT_ENV
TAR_FILE="https://heasarc.gsfc.nasa.gov/FTP/xmm/software/sas/${SAS_VERSION}/Linux/Ubuntu${UBUNTU_VERSION}/sas_${SAS_VERSION}-Ubuntu${UBUNTU_VERSION}.tgz"
# TAR_FILE="https://xmm-tools.cosmos.esa.int/external/xmm_sas/sas/${SAS_VERSION}/Linux/Ubuntu${UBUNTU_VERSION}/sas_${SAS_VERSION}-a8f2c2afa-20250304-ubuntu${UBUNTU_VERSION}-gcc13.3.0-x86_64.tgz"

SAS_PERL=$HEASOFT_ENV/bin/perl
SAS_PYTHON=$HEASOFT_ENV/bin/python


# Download and extract XMM-SAS tarball
mkdir -p $XMMSAS_DIR
cd $XMMSAS_DIR
wget -q $TAR_FILE -O sas_${SAS_VERSION}.tgz
tar -xzf sas_${SAS_VERSION}.tgz
rm sas_${SAS_VERSION}.tgz
micromamba run -p ${HEASOFT_ENV} ./install.sh
SAS_DIR=`ls -d ${XMMSAS_DIR}/xmmsas_*`

# init scripts
cat <<EOF >$HEASOFT_ENV/etc/conda/activate.d/z_activate_xmmsas.sh
#!/bin/bash
# heasoft initialization already done by the heasoft activation script

export SAS_PERL=$SAS_PERL
export SAS_PYTHON=$SAS_PYTHON
export LD_LIBRARY_PATH="\$LD_LIBRARY_PATH:\$ENV_DIR/heasoft/lib"

export SAS_DIR=$SAS_DIR
export SAS_CCFPATH=\$SUPPORT_DATA_DIR/xmm_ccf
# activate sas, but don't print everything to stdout
source \$SAS_DIR/sas-setup.sh > /dev/null

EOF

cat <<EOF > $HEASOFT_ENV/etc/conda/activate.d/z_activate_xmmsas.csh
#!/bin/csh
# heasoft initialization already done by the heasoft activation script

setenv SAS_PERL $SAS_PERL
setenv SAS_PYTHON $SAS_PYTHON
setenv LD_LIBRARY_PATH "\$LD_LIBRARY_PATH:\$ENV_DIR/heasoft/lib"

setenv SAS_DIR $SAS_DIR
setenv SAS_CCFPATH \$SUPPORT_DATA_DIR/xmm_ccf
# activate sas, but don't print everything to stdout
source \$SAS_DIR/sas-setup.csh > /dev/null

EOF

# clean

## --- Move data files to SUPPORT_DATA_DIR --- ##
bash /usr/local/bin/map-data.sh $SAS_DIR/lib/data xmmsas-${SAS_VERSION}/

# remove unneeded files
rm -r sas_python_packages.txt $SAS_DIR/doc
rm -rf $SAS_DIR/lib/python/pysas
## ------------------------------------------- ##

## add packages needed for sas to heasoft env -- ##
micromamba install -p $HEASOFT_ENV -c conda-forge ghostscript -y
micromamba clean --all --yes
micromamba run -p $HEASOFT_ENV pip install xmmpysas --no-cache-dir
# Update the lock file for heasoft env to include xmmpysas
micromamba env export -p $HEASOFT_ENV > $LOCK_DIR/heasoft-lock.yml
cp $LOCK_DIR/heasoft-lock.yml $HEASOFT_ENV/heasoft-lock.yml
## --------------------------------------------- ##

# For backward compatibility, create a symlink sas environment to heasoft
ln -s $HEASOFT_ENV $ENV_DIR/sas
# an the kernel too
cp -r $JUPYTER_DIR/share/jupyter/kernels/heasoft $JUPYTER_DIR/share/jupyter/kernels/sas
sed -i 's/"display_name": "heasoft"/"display_name": "sas"/' $JUPYTER_DIR/share/jupyter/kernels/sas/kernel.json

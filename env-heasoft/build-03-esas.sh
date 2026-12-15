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


HEASOFT_ENV=/opt/envs/heasoft


## add packages needed for esas to heasoft env -- ##
micromamba install -p $HEASOFT_ENV -c conda-forge davidt3::esass4dr1 -y
micromamba clean --all --yes
# Update the lock file for heasoft env to include esass4dr1
micromamba env export -p $HEASOFT_ENV > $LOCK_DIR/heasoft-lock.yml
cp $LOCK_DIR/heasoft-lock.yml $HEASOFT_ENV/heasoft-lock.yml
## --------------------------------------------- ##

## add caldb ##
printf "\nexport SASS_CALVERS=\$CALDB/data/SRG/caldb4DR1/data/erosita/calvers.indx" >> $HEASOFT_ENV/etc/conda/activate.d/post_heasoft_esass_activate.sh

## cleanup
# Don't need this and it saves ~35MB
rm -r $HEASOFT_ENV/eSASS4DR1/external/Healpix_3.50/doc

## supress activation messages; source .. > /dev/null and comment out echo statements
sed -i 's|^\([[:space:]]*source .*\)|\1 > /dev/null|g' $HEASOFT_ENV/etc/conda/activate.d/post_heasoft_esass_activate.sh
sed -i 's|^\([[:space:]]*source .*\)|\1 > /dev/null|g' $HEASOFT_ENV/etc/conda/activate.d/post_heasoft_esass_activate.csh
sed -i 's|^\([[:space:]]*echo .*\)|#\1|g' $HEASOFT_ENV/etc/conda/activate.d/post_heasoft_esass_activate.sh
sed -i 's|^\([[:space:]]*echo .*\)|#\1|g' $HEASOFT_ENV/etc/conda/activate.d/post_heasoft_esass_activate.csh
#!/bin/bash
# Copyright 2026, University of Maryland, All Rights Reserved

# Create environments for the fornax howtos.


# exit on failure; print commands
set -ex
set -o pipefail

# First clone them
bash /usr/local/bin/clone-notebooks.sh fornax-howtos

# This is a place holder. Currently using mast-tutorials for the howtos;
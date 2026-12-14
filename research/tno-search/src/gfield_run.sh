#!/bin/bash
# Whole-field shift-and-stack search of the 2015 g-band field (RA 135.76, Dec -2.38; ecliptic latitude -18.4 deg):
# nights 57039 and 57040, third night 57041, all exposures. CCD 28 was searched in the pilot (gfield_pilot.sh).
# Summary lines go to dt/field_57039.log.
cd "$(dirname "$0")"
export DT_FIELD=135.76,-2.38 DT_BANDS=g:0.7 DT_MINEXP=60 DT_INJ_MAG=22.5,25.5 DT_THREADS=4 DT_KEEP=1 DT_NIGHTS=57039,57040,57041
export DT_DL="$PWD/../data/dl_dt_g"   # own download folder: the drivers delete raw frames by CCD number
CCDS=$(seq 1 62 | grep -vxE '2|28|61' | paste -sd,)
exec ../venv/bin/python -I dt_field.py "$CCDS" >> dt/field_driver_57039.out 2>&1

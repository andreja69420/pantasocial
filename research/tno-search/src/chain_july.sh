#!/bin/bash
# After the June shift-and-stack field search, search the same field on the July nights (a second, independent
# search; and a month-long arc for anything found in June). DT_KEEP (share of exposures used) comes from the environment.
cd "$(dirname "$0")"
until grep -q "FIELD DONE" dt/field.log 2>/dev/null; do sleep 120; done
DT_NIGHTS=58696,58697,58698 ../venv/bin/python -I dt_field.py > dt/field_driver_58696.out 2>&1

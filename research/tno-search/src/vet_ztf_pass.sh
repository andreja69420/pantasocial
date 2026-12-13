#!/bin/bash
# Second-stage check for ZTF tracks that pass alert vetting: missing nights inside the arc.
# usage: vet_ztf_pass.sh tracks.csv track_index vmag
cd "$(dirname "$0")"
../venv/bin/python -I -c "
import pandas as pd; T=pd.read_csv('$1'); T.iloc[[$2]].to_csv('_one.csv',index=False)"
VET_PAD=0.5 VEST=$3 ../venv/bin/python -I vet_tracks.py _one.csv ztf _one_vet.csv 2>/dev/null | tail -1

# Searching public survey data for unknown objects beyond Neptune

Started 2026-12-13, after the Planet Nine search in `../planet-nine/`. That
search found no Planet Nine. This one looks for smaller bodies between Neptune
and about 110 au that nobody has catalogued yet.

## Status

**No new object found. All searches were stopped on 2026-12-14 at 13:50 UTC.** Coverage when stopped:

| Search | Done | Result |
|---|---|---|
| ZTF alerts, bulge | 179 of 179 patches | Quaoar recovered; nothing new |
| ZTF alerts, anticenter | 145 of 404 patches | nothing new |
| DECam catalog, dense bulge | 57 of 57 patches | every track rejected as chance alignment |
| DECam catalog, ecliptic fields | 22 of 124 patches (group 1 of 5) | 9 known TNOs found and named on their own, including the extreme TNO (765047) 2013 RA109; every other track rejected |
| Shift-and-stack, 2019 bulge field | 8 of 58 CCDs, two nights each | nothing unknown; one single-night candidate failed night 2 |
| Shift-and-stack, 2015 g-band field | 2 of 60 CCDs, two nights each | nothing unknown |

`candidate_log.md` lists every track that reached review and why it was rejected. The stacking searches were the
best remaining chance: each CCD reaches r ≈ 24.3 (bulge) or r ≈ 25.0 (g field) at half completeness, and about
a rough estimate from published TNO counts put about 0.1 unknown bodies on each CCD, so the 10 CCDs searched
held about one on average. Per-CCD summaries are in `results/shiftstack_field_*.log`; `src/dt_field.py` resumes a
field run where it stopped, skipping the CCDs already in its log.

**The search recovered Quaoar on its own.** Quaoar (50000) is a known body
about 43 au away. The ZTF search linked it in 2019, 2025 and 2026, with fit
residuals of 0.1″ and its true inclination of 8.0°. The JPL check named it.
This is the end-to-end test on a real distant object in the crowded bulge,
and it passed.

Quaoar also exposed two faults in the automatic vetting, now fixed:

- ALeRCE's detection records carry no known-object name, so the "known" flag
  could never fire. Each track that passes alert vetting now goes to the JPL
  Small-Body Identification API (`src/jpl_known.py`).
- ZTF sends no alerts at all from some crowded images. On Quaoar's other
  nights, the images that missed it held no other alerts nearby either. The
  missing-nights test now counts only images that produced at least one other
  alert in the same CCD quadrant. With that rule Quaoar's p-value went from
  0.001 to 0.08. The one object rejected earlier by this test (RA 257.47,
  Dec −19.44) still fails at p ≈ 5×10⁻⁸. Tracks are auto-rejected only below
  10⁻⁴ (`src/triage_ztf.py`).

**DECam chance alignments.** In the dense bulge, 4-detection DECam tracks occur
at the rate chance predicts. A control reran the densest window with one
night's timestamps moved 2 days, so no real body could link through it. It gave
29 tracks against 23 real, with the same fit residuals and inclinations
(`src/control_window.py`, `results/control_8993_58663_t0.csv`). Real bodies there
are seen several times a night: every linkable synthetic body had at least 8
detections. So the bulge run now keeps only tracks with 5 or more detections or
nights (`TNO_MINDET=5`). A body seen exactly once on each of 4 nights can't be
told from chance in these fields.

**DECam anchors.** Even with the 5-detection rule, the densest windows spent
hours pairing every detection with every other. A credible DECam body is seen
more than once a night, so every pair must now include an anchor: a detection
with a same-night companion 30 s to 4 h apart that could be the same body
(at most 1″ + 5″/h of motion, `anchors` in `src/tlink.py`, `TNO_ANCHOR=1`). In
the densest window 8.5% of detections are anchors, which leaves about 16% of the
pairs. Every linkable synthetic body has anchors on 3 or more nights
(`src/anchor_check.py`). The injection test recovers all 7 linkable bodies
(table above). The first 10 bulge patches ran before this change. They found
everything the anchor rule would, except in 14 windows where they hit the
12-million pair limit at 29–32 au; those patches get a rerun at the end.

**DECam speed.** Some DECam windows in the bulge produce close to a million
candidate clusters. That had stalled two patches for hours. Two fixes, both
checked before use:

1. Clusters are looked up by row position instead of searching the whole
   window again for each one.
2. A line screen runs before the orbit fit: a straight line in the shifted
   frame, distance free within ±6%, 1.2″ tolerance (`screen_line` in
   `src/tlink.py`).

On the worst window, the screen passes 659 of 22,792 candidate sets and keeps
every set that also survives the later distance and bound-orbit checks
(`src/bench_lost.py`). It also keeps all 95 synthetic DECam windows (worst
0.29″) and every Quaoar track (worst 0.47″) (`src/val_screen.py`).

**DECam pixel-level test.** The first DECam track with 5 detections (RA 277.63,
Dec −28.34, 2019, fit 43 au) was unknown to JPL. It was then tested in the
pixels. These bulge fields were observed 20–150 times a night, so
`src/stack_diff.py` fetches small NOIRLab cutouts of every exposure on a night,
subtracts a template made from exposures taken 2+ days away (which removes the
stars), and median-stacks the differences along the predicted motion. A fake
source of the track's own brightness, injected before subtraction, shows what a
real object would give. Without subtraction, crowding limits a 53-exposure stack
to z ≈ 20.1. With it, the limit is z ≈ 22.4.

For this track, the stack along the path gives −1.3σ where the injected source
gives +11.7σ. A second night gives 0.0σ against +12σ (r) and −0.4σ against +24σ
(z). It is a chance alignment of single-exposure blips. Every DECam track that
passes triage now gets this verdict automatically (`src/stack_vet_nsc.py`,
called from `src/triage_nsc.py`). The 4-detection tracks shelved as chance-level
are being tested the same way (`src/stack_queue.py`): this is the one test that
can pick out a body caught only once a night.

**Shift-and-stack search of the 2019 bulge time series.** In 2019 DECam observed
one bulge field (RA 277.13°, Dec −28.30°, about 5° from the ecliptic and near
opposition) 130–180 times a night on several nights. A body too faint to be
detected in any single exposure can still show up when the exposures are
shifted along its motion and added. `src/dtrack.py` does this for one CCD and
one night:

- Every z, r and VR exposure is resampled onto one pixel grid. A template made
  from the deepest exposures of nights at least 2 days away is matched in
  seeing and subtracted, and the difference is matched-filtered into a flux map
  (stored as float16 on disk, so memory stays near 1 GB).
- Crowded-field noise is far from uniform: near stars the difference images
  scatter several times more than on sky (more than 2× for about 35% of pixels
  in the pilot CCD). Each pixel gets its own variance from the median, over six
  time bins, of its scatter during the night. A moving body crosses a pixel
  within two bins, so it can't raise that median. Pixels are then weighted by
  inverse variance instead of being masked. An earlier version masked noisy
  pixels outright: it removed 39–40% of the CCD and recovered 27 and 20 of 40
  synthetic bodies on the two pilot nights, against 33 and 31 now.
- The weighted maps are summed over 162 motions (0.6–5″/h westward along the
  ecliptic, ±1″/h across), and every peak gets a light curve along its own
  path. Cuts: S/N ≥ 7, consistent flux across six time bins, signal from both
  halves of the night, and a sharp motion (the S/N must drop at motions
  0.75″/h off). Only the strongest peak within 10″ is kept, because a bright
  body also peaks more weakly at neighbouring motions.
- `src/dt_confirm.py` carries each night-A candidate a day forward on its
  measured motion and stacks night B around the prediction.
  `src/dt_confirm3.py` uses the night-A and night-B positions to fix the motion
  and tests night C in a small box. `src/dt_field.py` runs all of this CCD by
  CCD over the field with 40 synthetic bodies per CCD (r = 21.5–24.5, added to
  the raw pixels before anything else), and frees about 20 GB of disk after
  each CCD.

Pilot on CCD 28, nights of 2019 June 23/24 and 24/25 (`results/shiftstack_ccd28_*.csv`):

| | Night 1 | Night 2 |
|---|---|---|
| Synthetic bodies passing all cuts | 33 of 40 | 31 of 40 |
| r 21.5–23.5 | 25 of 26 | 22 of 26 |
| r 23.5–24.5 | 8 of 14 | 9 of 14 |
| False candidates passing all cuts | 0 | 0 |

32 of the 35 synthetic night-1 candidates reappear on night 2 at S/N ≥ 6.
Night-1 candidates that aren't synthetic reach S/N ≈ 2 there (the highest of
46 in the earlier masked run was 5.75), so S/N ≥ 6 on the second night plus a
third night is the bar for a real body. A single exposure reaches r ≈ 22.6 at
5σ. The stack finds bodies about 1.5–2 magnitudes fainter, in a field that wide TNO
surveys avoid because of the crowding.

Whole-field run (`src/dt_field.py`, nights of June 23/24 and 24/25; CCDs 2
and 61 are dead):

| CCD | Synthetic found, night 1 | Night 2 | Synthetic reappearing at S/N ≥ 6 | Other night-1 candidates reappearing |
|---|---|---|---|---|
| 1 | 34 of 40 | 32 of 40 | 35 of 38 | none |
| 3 | 34 of 40 | 33 of 40 | 34 of 35 | none |
| 4 (70% of exposures) | 30 of 40 | 33 of 40 | 27 of 30 | none |
| 5 (70%) | 31 of 40 | 35 of 40 | 31 of 32 | none |
| 6 (70%) | 35 of 40 | 35 of 40 | 34 of 35 | none |
| 7 (70%) | 33 of 40 | 32 of 40 | 35 of 36 | 1 of 1 tested, S/N 3.2 on night 2 (see `candidate_log.md`) |
| 8 (70%) | 30 of 40 | 32 of 40 | 30 of 31 | 0 of 2 (best S/N 2.8) |

From CCD 4 on, each night uses its deepest 70% of exposures (`DT_KEEP=0.7`,
about 127 instead of 181). Downloads, not computing, set the pace while the
cutout service is slow. On the depth list this costs about 0.10 mag of stack
depth, which loses roughly 14% of bodies per CCD, against 30% fewer frames to
fetch. The 8.9-hour span of the night is kept. At the faint end (r 24.0–24.5), synthetic bodies are found 5 of
18 times on CCD 4 with 70% of exposures, against 13 of 26 on CCDs 1 and 3 with all of them: not yet a
significant difference, and tallied as more CCDs finish.

**Second field: the 2015 g-band time series.** DECam also observed one field at RA 135.76°, Dec −2.38° 132–153
times a night (70–80 s in g) on 8 consecutive nights in January 2015. It is 18° from the ecliptic, where TNOs are
sparser, but uncrowded, and a single exposure reaches g ≈ 24.2 (r ≈ 23.5 for TNO colours). Pilot on CCD 28,
nights of 2015 January 17/18 and 18/19 (`src/gfield_pilot.sh`, `results/shiftstack_gfield_ccd28_*.csv`):

| | Night 1 | Night 2 |
|---|---|---|
| Synthetic bodies passing all cuts | 30 of 40 | 25 of 40 |
| r 22.5–24.5 | 24 of 25 | 21 of 25 |
| r 24.5–25.0 | 3 of 5 | 2 of 5 |
| r 25.0–25.5 | 3 of 10 | 2 of 10 |
| False candidates passing all cuts | 0 | 0 |

29 of the 30 synthetic bodies that passed night 1 reappear on night 2. None of the 15 other night-1 peaks does
(the highest reaches S/N 4.4). Completeness falls to half near r ≈ 25.0, about 0.7 mag deeper than in the bulge
and fainter than Rubin's single visits. The whole field is now running alongside the bulge (`src/gfield_run.sh`,
all exposures, third night January 19/20).

| g-field CCD | Synthetic passing all cuts, night 1 | Night 2 | Synthetic reaching S/N ≥ 6 on both nights | Other night-1 candidates reappearing |
|---|---|---|---|---|
| 28 (pilot) | 30 of 40 | 25 of 40 | 29 of 40 (S/N ≥ 5) | none of 15 |
| 1 | 13 of 40 | 16 of 40 | 25 of 40 | none of 6 |

On CCD 1, at the corner of the camera, most synthetic bodies that fail a night fail the motion-sharpness cut.
That cut checks that a body's S/N drops when it is stacked at a motion 0.75″/h off. It was tuned on the
bulge's 9-hour nights; on these 4-hour nights, with the softer image quality at the camera's edge, a real body's
S/N drops less (median ratio 0.72 for synthetic bodies on CCD 1, against 0.36–0.52 in the bulge). The cut
only sorts the "passing all cuts" counts, though: the cross-night test takes every night-1 candidate with
S/N ≥ 6.5 and signal in both halves of the night, so it does not gate discoveries. End to end, 25 of 40
synthetic bodies on CCD 1 are found on both nights.

The pilot first downloaded nothing usable. DECam's CCDs 2 and 61 were dead in 2015, and the processed files then
leave them out, so the cutout service's extension 28 held CCD 29. `src/dtrack.py` now reads the CCD number in each
reply and corrects the extension. The first whole-field attempt then failed on CCD 1 with a truncated frame:
the night being searched and the next night's prefetch can fetch the same template at once, and both wrote the
same temporary file. Each download now writes its own temporary file and must arrive complete, and each field
has its own download folder, because the driver deletes a CCD's raw frames by CCD number when it is done.

The first pass at the cross-night test also caught one false match worth
recording. A strong "two-night candidate" (S/N 8.1, then 8.9) was a weaker
peak of a bright synthetic body at a neighbouring motion, matched on both
nights. The 10″ strongest-peak rule above removes such peaks.

## Where I'm looking, and why there

An independent search published in November 2026 (Cerati, arXiv:2611.14330,
"OrbitSift") already linked most of the NOIRLab Source Catalog DR2 sky that
was observed on four or more nights. It left two gaps that this search targets:

1. **Crowded Milky Way fields.** That paper skipped tiles with more than 60,000
   detections per square degree ("3,711 of the 4,193 with four or more nights").
   Those tiles are where the ecliptic crosses the Milky Way: the bulge in
   Sagittarius (RA ≈ 250–285°) and the anticenter in Taurus–Gemini
   (RA ≈ 60–130°). Most deep surveys for distant bodies avoided both.
2. **Bright objects in ZTF alerts, 2018–2026.** ZTF images the northern sky
   every few nights. A body brighter than about V = 19.5 in these crowded
   fields would set off alerts on many nights, and this archive had not been
   searched for slow-moving distant bodies.

| Search | Data | Sky | Depth |
|---|---|---|---|
| ZTF bulge | ALeRCE one-night alert objects, 2018–2026 | 179 nside-32 patches at Dec > −30°, near the ecliptic | V ≲ 19.5 |
| DECam bulge | NSC DR2 one-night detections, 2013–2019 | 57 dense patches (>60,000 detections per square degree) | V ≲ 20–21.5 |
| ZTF anticenter | ALeRCE alerts (downloaded and prepared; linking starts after the bulge) | 404 patches at RA 50–135°, ecliptic latitude within 12°, galactic latitude within 25° | V ≲ 19.5 |
| DECam ecliptic, lighter fields | NSC DR2 | 124 patches already on disk | V ≲ 23 |

## Method

`src/tlink.py` is a single-season linker in the HelioLinC style:

- **Distance trials.** For each trial distance d from 29 (DECam) or 25 (ZTF)
  to 110 au, every detection is moved to distance d along its line of sight.
  This removes Earth's reflex motion, so within a 60-day window a body at that
  distance moves almost in a straight line in ecliptic coordinates.
- **Pairing.** Pairs of detections from different nights must move prograde,
  within 45° of the ecliptic, at 0.15–1.45 times the circular speed at d. Each
  pair gives a position at the window's centre and a velocity. Pairs from one
  body agree, and clusters in that 4-D space become candidate tracks. Brightness
  must also agree to within 1.5 mag.
- **Cleanup and fit.** A straight-line check in the shifted frame (4″) removes
  most chance clusters. A full two-body orbit fit with outlier clipping
  (rms ≤ 0.35″ for DECam, 0.6″ for ZTF) follows. The track must be bound, at
  20–160 au, and seen on at least 4 nights.
- **Windows.** Windows are 60 days long and start every 12 days.

`src/run_ztf_tno.py` runs the linker over a patch and its eight neighbours.
The data source (ZTF or NSC) and the tolerances are set by environment
variables.

**Vetting**

- `src/ztf_vet_tno.py` fetches every alert's detections from ALeRCE. It rejects
  a track if any detection has drb < 0.5, if the detections within one night
  move faster than 8″ per hour, or if the brightness (converted to V) spans
  more than 1.5 mag.
- `src/triage_ztf.py` sends tracks that pass to `src/jpl_known.py` (JPL check
  at the first and last alert). If the object isn't known, it runs the
  missing-nights test.
- `src/known_check.py` queries the JPL Small-Body Identification API at the
  track's epochs, from site I41 (ZTF) or W84 (DECam).
- `src/vet_tracks.py` predicts the orbit at every other image of the survey
  and counts nights the body should have been seen but wasn't.

## Tests

`src/inject_ztf.py` plants synthetic bodies at 30–70 au into the real
detection lists. It uses the real image epochs and depths, a 40% chance of a
ZTF alert per covering image (measured on Quaoar during the Planet Nine work)
and 65% for DECam. It then runs the same search.

| Test | Linkable (≥4 nights in 60 days) | Recovered |
|---|---|---|
| ZTF patch 8479, 60-day windows (`results/inject_ztf_8479_seed3.csv`) | 26 of 60 | 23 (88%) |
| ZTF patch 8479, first version with 45-day windows | 10 of 33 | 6 (60%) |
| DECam patch 9377, before the large-cluster fix (`results/inject_nsc_9377_seed2.csv`) | 7 of 50 | 4 (57%) |
| DECam patch 9377, current code: anchors, 5-detection rule, line screen (`results/inject_nsc_9377_seed2_anchor.csv`) | 7 of 50 | 7 (100%), in 483 s instead of 956 s |

The DECam test exposed a fault. Bodies with about 100 detections, from nights
with many exposures, were thrown away as oversized clusters. The fix keeps them
and fits at most 3 detections per night. The runs listed above use the fixed
code.

The end-to-end check on a real object passed: the ZTF search recovered Quaoar
(V ≈ 18.9, 43 au) in three seasons (see Status).

## Credit

A new object would be reported to the Minor Planet Center (MPC) with its DECam
(W84) or ZTF (I41) positions. For archival DECam data, the MPC asks that the
archive's reviewer on its Singletons and Archival Observations Committee be
contacted before submission. Discovery credit goes to the earliest
observations, from at least two nights, that can be identified when the
designation is assigned. The discoverer may propose a name once the object is
numbered, but not their own.

The Rubin Observatory (MPC code X05) has been finding faint TNOs in this part
of the sky since its first images in June 2025. JPL lists two Rubin TNOs near
the 2019 bulge field: (2025 MU387) at V ≈ 22.3 and (2025 MO395) at V ≈ 21.5.
Both have only one month of observations, from 2025, and orbit uncertainty 8–9
(on a 0–9 scale), so their 2019 positions are poorly known and no one has
matched them to the 2019 DECam data. A body found in the 2019 images may
therefore be an earlier sighting of a recent Rubin discovery rather than a new
object. Each one will be projected forward to 2025–2026 and compared with Rubin
designations near that position, not only checked with JPL's position lookup.

## Files

Paths in the scripts point to the session's scratch directory, where the
downloaded data lives (NSC pixel files from `../planet-nine/src/pixel_pull.py`,
ZTF alerts from `../planet-nine/src/ztf_pull.py`).

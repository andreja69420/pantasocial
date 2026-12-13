# Searching public survey data for unknown objects beyond Neptune

Started 2026-12-13, after the Planet Nine search in `../planet-nine/`. That
search found no Planet Nine. This one looks for smaller bodies between Neptune
and about 110 au that nobody has catalogued yet.

## Status

**No new object found so far.** The searches are still running. As of
2026-12-13 21:30 UTC, ZTF has finished 44 of 179 bulge patches and DECam 4 of
57 dense bulge patches. Every track so far has been rejected or is not
credible; see `candidate_log.md` for each one and why.

- ZTF tracks are checked automatically. Any alert with a real/bogus score
  (drb) under 0.5 rejects the track, and so does motion within a night faster
  than 8″/h. A track is also rejected when ZTF imaged the path on many other
  nights in the arc but saw nothing there (`auto_rejected.txt` in the scratch
  run).
- DECam tracks are checked by hand: is the brightness consistent across the
  detections, are the image shapes real, and do other deep exposures that
  cover the path show nothing?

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
| ZTF anticenter | ALeRCE alerts (downloading) | 404 patches at RA 50–135°, ecliptic latitude within 12°, galactic latitude within 25° | V ≲ 19.5 |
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
  a track if any detection has drb < 0.5 or if the detections within one night
  move faster than 8″ per hour. It flags the track as known if ZTF tagged an
  alert with a catalogued solar-system object.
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

The DECam test exposed a fault. Bodies with about 100 detections, from nights
with many exposures, were thrown away as oversized clusters. The fix keeps them
and fits at most 3 detections per night. The runs listed above use the fixed
code.

There is also an end-to-end check on a real object. Quaoar (V ≈ 18.8, 43 au)
crossed six of the ZTF bulge patches in 2017–2026, and the ZTF search should
recover it on its own.

## Credit

A new object would be reported to the Minor Planet Center (MPC) with its DECam
(W84) or ZTF (I41) positions. For archival DECam data, the MPC asks that the
archive's reviewer on its Singletons and Archival Observations Committee be
contacted before submission. Discovery credit goes to the earliest
observations, from at least two nights, that can be identified when the
designation is assigned. The discoverer may propose a name once the object is
numbered, but not their own.

## Files

Paths in the scripts point to the session's scratch directory, where the
downloaded data lives (NSC pixel files from `../planet-nine/src/pixel_pull.py`,
ZTF alerts from `../planet-nine/src/ztf_pull.py`).

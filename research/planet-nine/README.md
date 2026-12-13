# Searching for Planet Nine with public data

Work done on 2026-12-13 in a cloud container, using public archives only:
NOIRLab Source Catalog DR2 (NSC), IRAS, AKARI, AllWISE, 2MASS, DES DR2, Gaia
DR3, JPL Horizons, the JPL Small-Body Database, IMCCE SkyBoT, the Fink
broker's Rubin alert archive, ZTF public alerts from the ALeRCE broker, IRSA's
ZTF image metadata and moving-object search, the Brown & Batygin (2021) Planet
Nine reference population, and arXiv.

## Bottom line

**Planet Nine was not found.** Nobody has found it as of December 2026, and
this search didn't either. Here is what can be said with high confidence:

1. **The one published candidate pair (Phan et al. 2025, IRAS 1983 + AKARI 2006)
   is not a planet.** Confidence: well above 90%. Details in section 1.
2. **My own search of 5,271 deg² of DECam sky found no Planet Nine.** It used
   NOIRLab Source Catalog one-night detections from 2013–2019 in 1,570 HEALPix
   pixels. Injection tests show it would have caught 13.3% of the reference
   Planet Nines that earlier surveys left open. 32 tracks passed all the
   automated cuts. Every one fails independent checks that real distant
   bodies pass. The only one that fits a Planet Nine-like orbit has three
   detections that a real body would not leave (section 2). Allowing 4-night
   tracks, in the pixels where every such track could be ruled out, adds
   1.5% more.
3. **The 2026 Rubin alerts show no Planet Nine in the 893 deg² I could search.**
   I ran the same pipeline on alerts from the Rubin Observatory (section 4).
   It adds 0.5% of the remaining reference planets.
4. **ZTF's public alerts from 2018–2026 show no Planet Nine in the 604 deg² of
   crowded Milky Way sky I searched.** This is where a bright planet (V < 20.8)
   was least tested (section 4). Six tracks passed the cuts. All six fail
   because a real body that bright would have set off alerts on 88–207 more
   nights, and only 0–5 such nights exist. The search adds 2.9% of the
   remaining reference planets.
5. **Planet Nine is not ruled out.** Together with the earlier ZTF, DES and
   Pan-STARRS searches, about 82% of the Brown & Batygin reference population
   is now excluded. Getting past 90% is not possible with public data today
   (section 4).

A confident "found it" would need a body detected on many nights, with one orbit
that fits every detection and a consistent brightness. Nothing in this work
comes close.

![Searched sky and completeness](results/coverage_map.png)

## 1. Testing the IRAS–AKARI candidate (Phan et al. 2025, PASA; arXiv:2504.17288)

The candidate pair:

| | name | RA, Dec (deg, J2000) | epoch |
|---|---|---|---|
| IRAS | F02211-4844 | 35.74075, −48.5125 | coadd of scans, 1983-06-26 … 1983-09-01 |
| AKARI | MUSL J0220440-491247 | 35.18379, −49.2135 | 2006-12-26 |

The two positions are 47.5′ apart. They lie at ecliptic latitude −57° and
galactic latitude −62°, inside the Dark Energy Survey (DES) footprint.

Results:

* **The orbit would have to be retrograde, so it cannot be Planet Nine.**
  I linked the two detections with two-body orbits, including Earth's parallax
  at both epochs and light-time (`src/geometry.py`). Every bound solution has
  inclination 100–117°, and no bound orbit exists beyond about 700 au.
  Planet Nine as hypothesized must be prograde, with i ≈ 16°, to explain the
  clustering it was proposed for.
* **The paper's motion argument leaves out parallax.** Across the IRAS scan
  window Earth's motion alone would move a 500–700 au object by 4.7–6.5′. The
  paper assumes about 18″. Yet the FSC lists a compact source (95% error
  ellipse 18″ × 7″).
* **The IRAS source has a plausible static counterpart.** That is the dusty
  star-forming galaxy 2MASX J02230106-4830402 = AllWISE J022301.05-483040.5:
  - W4 = 6.90 ± 0.07, about 14 mJy at 22 µm; W2−W3 = 3.8.
  - Typical f60/f22 ratios of 10–25 predict 0.14–0.36 Jy at 60 µm. IRAS
    measured 0.24 Jy.
  - It lies 33″ from the FSC position, almost exactly along the error
    ellipse's major axis. That is about 4.5σ formally, so it is plausible but
    not proven as the counterpart.

  WISE sources this bright at 22 µm number about 6.6 per deg² locally. A galaxy
  that bright would sit at about 0.3–0.4 Jy at 90 µm, below the AKARI
  bright-source limit. So "not seen by AKARI at the IRAS position" does not show
  the source moved.
* **Decisive: no optical counterpart in DES.** The source would be 7–17 M⊕ at
  200–700 au, and its far-infrared flux implies R ≳ 2.5 R⊕. For any reasonable
  albedo it must be V ≈ 19.5–22.5, well within single DES exposures. I tried
  2,500 orbits consistent with both infrared detections.
  - Each orbit puts the body on 8–23 NSC/DES nights in 2013–2018 (median 17),
    across about 4 observing seasons (`src/cand_expect.py`).
  - Among the 61,987 NSC objects in the predicted area, 18,359 are one-night
    detections. No allowed orbit matches more of them than shuffled-epoch noise
    does: 6 nights within 20″, against noise of 8–9 (`src/cand_match2.py`).
  - An independent blind linker over 180–2000 au found nothing longer than 5
    nights (`src/run_link.py`). Those short tracks are consistent with chance
    links.
  - **Sensitivity check:** the same NSC one-night-object method recovers known
    distant TNOs on almost every night they were imaged. 2015 BP519 (55 au,
    V = 21.8) came back on 23 nights, median offset 0.24″. 2014 UZ224 (92 au,
    V = 23.2) came back on 20 nights, median offset 0.12″
    (`src/validate.py`, `results/validate_*.csv`).

So a real planet on any orbit that fits both infrared detections would have
shown up in DES many times over. It isn't there.

## 2. Independent search of the remaining Planet Nine parameter space

**Where to look.** Brown & Batygin's reference population has 100,000 simulated
Planet Nines drawn from the orbital constraints. ZTF, DES and Pan-STARRS have
already excluded 78.3% of them. The remaining 21,740 are what is left to test.

* 20% of them sit within 8° of the galactic plane.
* 17% are fainter than V = 23.
* Only 30% fall on sky that DECam imaged on 8 or more separate nights in
  2013–2019.

That last group is what a public single-epoch catalog can search.

**Data.** NOIRLab Source Catalog DR2 one-night objects (`deltamjd < 1 d`), which
cover all public DECam, Mosaic3 and 90Prime imaging. A Planet Nine at 300–1400
au moves more than 1″ between nights. So in NSC every night it appears as a new
"short-lived" object. On the server I drop any object within 2″ of a
persistent source (1″ in the crowded-field re-search below). Where a pixel holds
too many detections, the magnitude limit is raised until the count fits the
cap. The cap is 80,000 by default, and 100,000–250,000 in the galactic-plane
and crowded-field runs. Injections face the same limit.

**Method** (`src/search_pixel.py`), per HEALPix nside-32 pixel (3.36 deg²):

1. **HelioLinC-style linking.** For trial heliocentric distances d from 280 to
   1400 au, uniform in 1/d, remove Earth's parallax for each d. Pair detections
   from different nights, cluster pairs in (position, velocity) space, and keep
   clusters spanning at least 4 nights.
2. **Orbit fitting.** Fit a full two-body orbit with light-time to each cluster.
   Extend it by prediction to the other observing seasons, and refit.
3. **Injection.** In every pixel, inject the actual remaining reference-
   population Planet Nines through the real exposure list. This uses each
   exposure's footprint, 95% depth, seeing, and solar colors, with centroid
   noise of 0.6 FWHM/SNR. The synthetic detections then face the same losses
   as the real ones: the pixel edge, the 2″ static-source veto (from the
   measured density of persistent sources), and the crowded-cell mask.

   **Coverage calibration.** NSC DR2 does not hold a measurement from every
   exposure that covers a position, because of CCD gaps, rejected CCDs and
   field edges. The injections assumed 90% of covering exposures measure a
   source. I measured the real share on 281 point sources (19 < r < 20.5) in 36
   random searched pixels: 76.9% of 6,157 star-exposures (`src/cal_stars.py`).
   Eris (70%) and Gonggong (79%) agree. Every completeness number below
   includes the correction: injected nights are thinned by 0.769 / 0.90, as if
   each night had a single exposure, which is conservative.

   **Crowded fields.** In the 160 pixels with the densest persistent sources
   (above 230,000 per deg², mostly around the galactic bulge), a 2″ veto
   removes 20–60% of all positions. I downloaded these pixels again with a 1″
   veto and searched them again (`src/run_v1.sh`, then `src/run_v1b.sh` with
   a 150,000-detection cap to save time). Where that run finished, its
   injections set the completeness. Real tracks from both runs were vetted.
   Some pixels kept their 2″ result:
   - 28 bulge pixels with more than 30 nights, which hold 171 remaining
     planets. A 1″ run there takes 10–30 minutes per pixel.
   - any pixel whose 1″ run ran out of memory or time.
4. **Uniform final cuts, applied to real and synthetic tracks alike:**
   - at least 5 nights
   - orbit-fit RMS ≤ 0.30″
   - magnitude scatter ≤ 0.8
   - fitted distance 230–1400 au
   - at least 5 nights whose detections are PSF-like, meaning catalog FWHM
     within 0.65–2.4× the exposure seeing.

   All 46 NSC detections of the known TNOs 2015 BP519 and 2014 UZ224 fall in
   0.76–2.13×. An assumed 3% loss per detection is charged to completeness.

   A 4-night minimum would raise completeness from 13.3% to 15.1%
   (`src/aggregate_n4.py`), but it leaves 13,076 real tracks in 723 pixels to
   vet before the PSF test. The main search keeps 5 nights. A later 4-night
   extension counts only the pixels where every 4-night track could be ruled
   out (**4-night extension**, below).
5. **Vetting of every surviving real track.** Each test has been checked on
   real distant bodies (Eris, Gonggong, 2015 BP519, 2014 UZ224) or on
   simulated Planet Nines, so that it does not reject genuine ones.
   - **Photometric consistency** (`src/vet_phot.py`). A planet keeps its
     brightness within one band, and its same-night colours must be roughly
     solar.
   - **Same-night consistency** (`src/vet_cat.py`). A Planet Nine detection
     must reappear in the other deep exposures that covered the same spot that
     night. A track is rejected if at least 2, and at least 40%, of its
     detections are single-exposure events. The real TNOs trip this flag on
     2 of 46 detections, so a real 5-night track is rejected with probability
     below 2%.
   - **Bound-orbit test** (`src/vet_orbit.py`). Planet Nine is bound, so some
     bound orbit must fit within 0.30″.
   - **Known-body match** with IMCCE SkyBoT (`src/vet_skybot.py`). This was
     checked on Eris first: it is returned 0.07″ from its predicted position.
   - **Planet Nine-like orbit** (`src/vet_deep.py`). Some orbit with
     a = 250–1500 au, e ≤ 0.7 and i ≤ 40° must fit within 0.30″. The test
     accepted 12 of 12 simulated reference Planet Nines observed on the same
     epochs as a real track, with 0.2″ noise (`src/val_p9fit.py`).
   - **Missing nights** (`src/vet_deep.py`). The fitted orbit is predicted onto
     every other DECam night that covered the path at least 0.5 mag deeper than
     needed. A real body is measured on such a night with probability
     0.769 × (share surviving the static veto). The track is rejected if it
     was seen this rarely with P < 0.001. Checked on Eris: seen on 27 of 36
     deep nights, P = 0.46, so it is kept.
   - **Forced photometry on Legacy Survey DR10 single-exposure images**
     (`src/vet.py`), where DR10 holds the exposures involved.

   `src/vet_new.py` runs all of these except the image check on every new
   surviving track and keeps one table of verdicts.

**End-to-end checks on real bodies** (`src/validate_blind.py`). I ran the same
linker and fitter blind on NSC data around the 2013–2019 paths of two known
distant bodies. Only the distance grid was moved to bracket each body. No
ephemeris was used until the final comparison.

| body | V | true distance | detections within 2″ of JPL Horizons | nights / seasons | orbit RMS | fitted distance |
|---|---|---|---|---|---|---|
| Eris | 18.7 | 96.3 au | 27 of 27 (median 0.07″) | 26 / 6 | 0.024″ | 96.3 au |
| Gonggong | 21.3 | 87.4 au | 8 of 8 (median 0.07″) | 7 / 1 | 0.050″ | 87.1 au |

Gonggong exposed a flaw in the first version of the fitter. A single-season
orbit is loose enough to absorb one stray detection in a different season. Here
that was an unrelated object 56′ away, fit to 0.02″. Absorbing it pushed the
residuals of the true detections to 0.3–0.7″ and the distance to 119 au.

The fix: an extension to other nights is refused if it makes the fit to the
existing detections worse. Detections that sit far off the orbit are clipped
and the orbit refit. After the fix, the injected Planet Nines were recovered as
before. Every pixel was searched, or searched again, with the fixed code.

### Results

| tier | sky | pixels | deg² | remaining Planet Nines inside | expected caught |
|---|---|---|---|---|---|
| 1 | densest remaining Planet Nines, ≥ 8 DECam nights | 150 | 504 | 2,268 | 723 (32%) |
| 2 | all other sky with \|b\| > 8° and ≥ 8 nights | 1,047 | 3,515 | 5,305 | 1,887 (36%) |
| 3 | 5–7 DECam nights | 296 | 994 | 2,262 | 110 (5%) |
| 4 | galactic plane, \|b\| < 8°, ≥ 5 nights | 77 | 258 | 1,133 | 174 (15%) |
| **all** | | **1,570** | **5,271** | **10,968 (50.5% of 21,740)** | **2,894 = 13.3% of the remaining population** |

Ten pixels were too crowded to search even at a bright magnitude limit. They
count as 0% caught. In the 131 crowded pixels re-searched with the 1″ veto,
injected recovery rose from 3.4% to 13.5%.

Completeness of injected Planet Nines by brightness:

| V | 15–21 | 21–22 | 22–22.5 | 22.5–23 | 23–23.5 | > 23.5 |
|---|---|---|---|---|---|---|
| recovered | 19% | 41% | 36% | 16% | 8% | 0% |

By the number of nights a planet falls on a usable exposure: 47% for 5 or
more nights, 62% for 7 or more, and 80% for 10 or more. Many of the brightest
reference planets sit in crowded fields near the galactic plane, which is why
the brightest bin is low.

**Surviving real tracks.** 220 real tracks passed the orbit cuts, and 32 of
them also passed the point-source test. All 32 have exactly the minimum of five
nights, and every one fails at least one vetting test. 31 of the 32 fail the
Planet Nine-like orbit test, and 28 fail two or more tests.

Ten came from the 2″ search (three of these were found again at 1″):

| pixel | RA, Dec (deg) | fitted distance | why it is not Planet Nine |
|---|---|---|---|
| 3194 | 162.18, +28.38 | 292 au | colours not solar (g − r ≈ −1, one day apart); best Planet Nine-like orbit 2.5″; seen on only 5 of 15 deep nights (P = 0.0008) |
| 3821 | 127.86, +22.61 | 566 au | 3 of 5 detections are known main-belt asteroids (2015 BQ136, 2002 VL85, 2002 ER90); 2 single-exposure; no bound orbit; seen on 5 of 21 deep nights |
| 6095 | 42.90, +0.23 | 425 au | 3 of 5 single-exposure; best Planet Nine-like orbit 8.3″; seen on 8 of 176 deep nights |
| 7587 | 278.00, −13.65 | 298 au | best Planet Nine-like orbit 1.5″, where the free fit needs e ≈ 0.99 and i ≈ 71°; crowded field that also yields chance tracks when scrambled |
| 8865 | 272.93, −26.91 | 328 au | no bound orbit (1.45″); best Planet Nine-like orbit 2.1″ |
| 8865 | 272.41, −26.62 | 352 au | only a retrograde orbit fits (i ≈ 147°); best Planet Nine-like orbit 3.0″ |
| 8866 | 274.96, −26.04 | 389 au | g magnitudes range over 19.5–21.1; 2 of 5 single-exposure; no bound orbit |
| 9122 | 274.90, −28.31 | 280 au | 2 of 5 single-exposure; no bound orbit (1.55″) |
| 9123 | 277.96, −27.98 | 417 au | colours not solar (z − y ≈ 1.6, same night); 3 of 5 single-exposure; no bound orbit |
| 9505 | 273.55, −33.12 | 341 au | 2 of 5 single-exposure; only polar orbits fit (i ≈ 88°); its two g measurements differ by 1.4 mag |

Seven of the ten lie in crowded fields within 2–9° of the galactic plane. Six of
those are within 10.2° of the galactic centre.

The other 22 were found only in the 1″ re-search. They sit in 8 crowded bulge
pixels (8 tracks in pixel 9123, 4 each in 8605 and 9122), 1.8–13.9° from the
galactic plane and within 19° of the galactic centre. Tests they fail:

| test | tracks failing (of 22) |
|---|---|
| Planet Nine-like orbit | 21 |
| same-night (≥ 2 single-exposure detections) | 19 |
| bound orbit | 14 |
| missing nights | 9 |
| photometry | 5 |
| known asteroid | 2 (2015 UU48 in pixel 9123, 2004 RK117 in pixel 9761) |

20 of the 22 fail two or more tests. One of the two that fail only one test is
the second track in pixel 7587 (277.77, −13.64). Its best Planet Nine-like orbit
misses by 3.3″, and the free fit needs e ≈ 0.97.

**The one track that fits a Planet Nine-like orbit.** Pixel 8605, RA 261.37,
Dec −23.91 (l = 1.8°, b = +6.5°), 293 au, V ≈ 20.8. A bound orbit with a = 256 au,
e = 0.48 and i = 37° fits its five detections to 0.25″. Its photometry is
consistent, it matches no known body, and the missing-nights test does not
exclude it (seen on 5 of 9 deep nights, P = 0.4). It is rejected because three
of its five detections are single-exposure events:
- 2013-03-09: it appears in one of six back-to-back 50 s r-band exposures taken
  within 7 minutes. Each of the six reaches 1.5 mag fainter than the detection.
- 2018-05-12 and 2019-04-30: it is a z-band detection close to the z limit,
  with nothing in the same night's g, r and i exposures. Those would have shown
  a body of solar colour with at least 0.6 mag to spare.

The measured catalogue availability is 77% per exposure. With that, a real
body would leave this pattern with probability below 10⁻⁶. Even if
availability were as low as 60%, the probability would be about 10⁻⁴. The same five epochs also produced
three other tracks within 0.3° in this pixel, all rejected. That is what chance
alignments of one-off detections look like in a crowded field.

The full verdicts are in `results/vet_master.csv`.

**How many such tracks chance alone produces** (`src/count_scramble.py`). I
re-ran the search in 30 random pixels on time-scrambled real detections. Whole
nights were moved to other nights' epochs, so no real moving object survives.
- In 10 crowded pixels, 3 chance tracks passed every cut, about 0.3 per pixel.
  One of them came from pixel 7587.
- In 20 uncrowded pixels, none did.

I repeated the control on the 1″ re-search data (`src/run_scramble_v1.sh`):
- In the 10 pixels where the real 1″ search left 25 tracks, the scrambled data
  left 87.
- In 14 other randomly chosen 1″ pixels (a 15th was too crowded to search),
  2 chance tracks passed. That projects to about 17 over the other 117
  searchable 1″ pixels, where the real search left none.
- I ran the Planet Nine-like orbit test on the 87 chance tracks
  (`src/vet_scramble_p9.py`), and 5 of them (6%) pass it. Among the 32 real
  tracks, 1 passes.

So chance alignments in crowded fields fully account for the surviving tracks,
including one that fits a Planet Nine-like orbit. The 1″ veto keeps more real
detections, and with them more chance tracks.

**4-night extension** (`src/vet_n4.py`, `src/vet_n4_p9.py`,
`src/vet_n4_pix.py`, `src/n4_aggregate.py`). Requiring 4 nights instead of 5
raises the injection completeness from 13.3% to 15.1%, but brings 12,856 real
4-night tracks. A pixel takes the higher completeness only if every real
4-night track in it is ruled out.
- 138 pixels gain completeness and hold no 4-night track at all, so they
  count at once.
- In the 109 other pixels with something to gain, I downloaded the NSC
  detections again and vetted tracks one at a time. A pixel stops at its first
  track that survives both tests, since one such track already leaves it open.
  - **Missing nights**, as in `vet_deep.py`, counting only nights whose
    prediction stays inside the pixel. A track is rejected when a real body
    would be seen on so few deep nights with P < 0.001. This rejected 292 of
    the 670 tracks tested. In crowded fields an unrelated detection often sits
    at the prediction, so the test is weak there.
  - **Planet Nine-like orbit**, with the same limits as before. All 94
    simulated reference Planet Nines placed on real 4-night epochs pass it.
    340 tracks failed it.
  - 71 pixels were cleared. 38 stopped at a track that passes both tests.
- **Pan-STARRS1 precovery of those 38 tracks** (`src/ps1_check.py`,
  `src/ps1_refit.py`, `src/ps1_expect.py`). PS1 imaged all sky north of
  Dec −30° many times in 2010–2014. For each track I downloaded every PS1
  object with at most 3 detections along the predicted 2010–2014 path. I then
  asked whether any lie on the orbit at their own mean epoch, and whether they
  can share one orbit with the DECam detections.
  - Calibration on Sedna (V 21.0, r ≈ 20.7 in 2010–2014; `src/ps1_known.py`):
    PS1 objects within 2″ of the JPL ephemeris fall on 30 nights.
  - Scaled to each track's brightness, assuming solar colours, and to the
    share of epochs it predicts to within 20″, a real body would appear on
    9–34 nights for 25 of the tracks. None shows more than one night that fits
    one orbit with its DECam detections. A path shifted 30″ off does as well.
    These 25 are rejected, which also clears the two pixels where they were the
    last open track.
  - 13 stay open. For 3, PS1 should show only 3–8 nights (r 21.4–22.3). 5 are
    too faint or too poorly predicted for PS1, and 5 lie south of Dec −30°.
    Nothing marks them out from the chance tracks that crowded fields produce
    in large numbers. Their pixels do not count toward completeness.
  - ZTF cannot test them: most bulge images reach only about V 19.5
    (`src/dec_ztf_check.py`).
- **What it adds.** 323 of the 21,740 remaining reference planets (1.48%),
  from 211 pixels.

**Result files** (`results/`):
- `pixel_summary.csv`: per pixel, the injected and recovered planets, the
  remaining reference planets, and the veto used.
- `final_injections.csv`: every injected planet and whether it was recovered.
- `final_real_tracks.csv`: real tracks passing all cuts, with their orbit
  states.
- `vet_master.csv`: every vetting verdict.
- `scramble_counts.csv`, `scramble_counts_v1.csv`: the false-positive
  control for the 2″ and 1″ data.
- `scramble_p9_v1.csv`: the Planet Nine-like orbit test on the 1″ chance
  tracks.
- `crowded_kept_2arcsec.csv`: crowded pixels whose 1″ re-search was too slow,
  so they keep the 2″ result.
- `rubin_targets.csv`, `rubin_pixel_summary.csv`, `rubin_injections.csv`:
  the Rubin alert search's pixels, completeness and injected planets
  (section 4).
- `rubin_tracks_before_cuts.csv`: every real and scrambled-time Rubin track
  before the final cuts, and whether it passes them.
- `ztf_targets.csv`, `ztf_pixel_summary.csv`, `ztf_injections.csv`: the ZTF
  alert search's pixels, completeness and injected planets (section 4).
- `ztf_real_tracks.csv`, `ztf_vet.csv`: the six real ZTF tracks that pass
  the cuts and their vetting. `ztf_scr1_tracks.csv` and `ztf_vet_scr1.csv`
  are the same for the scrambled-time control.
- `ztf_deep3809.csv`: the night-by-night check of the one ZTF track that fits
  a Planet Nine-like orbit.
- `ztf_calibration.csv`: ZTF alert rates for Quaoar and 2002 MS4 against how
  far each image's limit lies below the body's brightness.
- `pixel_summary_n4.csv`: the same as `pixel_summary.csv` for a 4-night
  minimum. `pixel_summary_dec.csv` is the DECam completeness per pixel after
  the 4-night extension.
- `vet_n4_pixels.csv`, `vet_n4_tracks.csv`: the 4-night extension's verdict
  per pixel and per tested track. `n4_ps1_resolved.csv` lists the pixels
  cleared by the Pan-STARRS1 check.
- `n4_stop_ps1.csv`, `n4_stop_refit.csv`, `n4_stop_ps1_verdict.csv`: the
  Pan-STARRS1 precovery check of the 38 tracks that survived, and
  `ps1_sedna.csv` its calibration on Sedna.
- `coverage_map.png`: the sky map. It shades each pixel by the share of its
  remaining reference planets that at least one search (DECam, Rubin or ZTF)
  would have recovered.

## 3. Other literature predictions checked

* **arXiv:2606.00612 (a = 510 au, e = 0.39, i = 19.5°, Ω = 107.7°,
  7.1 M⊕).** This paper places the planet in "lower Taurus" or "upper Libra".
  - On that orbit, Taurus is near perihelion (about 311 au). The planet would
    then be V ≈ 19, and the combined ZTF + Pan-STARRS 95%-completeness limit
    there is V = 20.25–21.25. So those placements are already excluded.
  - Libra is near aphelion (709 au, V ≈ 22.4). That is deeper than the ZTF and
    Pan-STARRS limits, so it is still open. This search cannot close it: the
    predicted Libra position (RA 237–240°, Dec −4° to −5.3°) has only 3–6 DECam
    nights in NSC DR2. That is too few for a multi-night orbit link.
* **Rowan-Robinson 2022 IRAS candidate (arXiv:2111.03831), about 225 au, 3–5 M⊕,
  near RA 315°, Dec +64° (galactic latitude 12°).** The author's own Pan-STARRS
  follow-up found nothing, and he rated the candidate as probably not real. The
  ZTF + Pan-STARRS completeness map has no value there, and DECam does not
  reach Dec +64°. So I could add no independent test.

## 4. How confident is "not found"?

Three separate claims, with different confidence:

1. **The IRAS–AKARI candidate is not Planet Nine.** Well above 90%
   (section 1).
2. **None of the tracks my search turned up is Planet Nine.** Very high
   confidence:
   - All 32 fail at least one test that real distant bodies pass. The tests
     were checked on Eris, Gonggong, 2015 BP519, 2014 UZ224 and simulated
     Planet Nines.
   - 28 of the 32 fail two or more.
   - 31 fail the Planet Nine-like orbit test. The one that passes it has three
     detections that a real body would leave with probability below 10⁻⁶.
   - The scrambled-time control shows that crowded fields produce such tracks
     by chance: more of them than the real search found. 6% of these chance
     tracks also fit a Planet Nine-like orbit.
   - The 4-night extension leaves 13 Planet Nine-like 4-night tracks that
     Pan-STARRS1 could not test: too faint, too poorly predicted, or too far
     south. Their pixels are not counted as searched, and nothing marks them
     out from chance tracks.
3. **Planet Nine does not exist.** Not established, and public data cannot
   establish it today. Use the Brown & Batygin reference population as the map
   of where the planet could be:
   - ZTF, DES and Pan-STARRS already exclude 78.3% of it.
   - This search catches an expected 13.3% of the remaining 21.7%, which is
     another 2.9% of the whole population. The 4-night extension adds 1.5%,
     the Rubin alert search 0.5% and the ZTF alert search 2.9%, for 18.2% of
     the remaining planets in all.
   - Together, about 82% of reference Planet Nines would have been detected by
     at least one of these searches. About 18% of the hypothesis is untested.

   Suppose you gave Planet Nine even odds before any survey. These
   non-detections lower that to about 15%. The odds move, but the planet is not
   excluded.

**Where it can still hide:**

* **In the galactic plane.** About 20% of the remaining population is there.
  Crowding defeats single-epoch catalogs; even after the 1″ re-search,
  completeness there is low. Difference-image alerts cope with crowding, but
  ZTF's alerts reach only V ≈ 20 there, and ALeRCE has no ZTF alerts south of
  Dec ≈ −29°.
* **Fainter than V ≈ 23.** That is 17% of the remaining population, below what
  single DECam exposures reach.
* **On sky DECam imaged on fewer than 5 nights in 2013–2019.** This is most of
  the northern sky.
* **Inside the searched pixels.** About three quarters of the injected planets
  were missed, mostly because they fell on too few usable nights.

**Where to look next.** Weight each remaining reference planet by the chance
that every search so far missed it. Then 57% of what is untested lies in one
box: RA 2h–8h, Dec 0° to +30°, across Aries, Taurus, Orion and Gemini. That is
2,578 deg², or 6% of the sky, centred near RA 5.0h, Dec +16°.
- There the planet would be near aphelion: median V ≈ 22.4, about 650 au away.
- 90% of the box has fewer than five DECam nights, and a third of it lies
  within 10° of the galactic plane.
- It is at opposition in December.

Rubin Observatory's Legacy Survey of Space and Time images the southern sky
every few nights, deeper than any single DECam exposure used here. It is
expected to settle the question.
- Its alerts have reached public brokers since February 2026. The Fink broker
  holds 17.4 million of them from about 6,300 visits.
- Fink's anonymous cone search returns every object in the cone, but cones
  wider than about 1.5° time out. A search of the whole stream needs a
  registered bulk-transfer account, which I did not have. I searched the
  parts Rubin observed often enough instead.

**Rubin alert search** (`src/rubin_targets.py` to `src/rubin_aggregate.py`):
- **Targets.** I took the nside-32 pixels whose centres lie within 1.75° (one
  LSSTCam field radius) of pointings on at least 5 Rubin nights: 267 pixels.
  I downloaded one 1.4° cone per pixel. The six densest timed out, so for
  those I used 16 cones of 0.4°.
- **Detections.** I kept alert objects seen on one night only, with SNR ≥ 5,
  positive flux, no dipole and no known-object match: 962,523 detections in
  266 pixels, 893 deg². One pixel had no alerts. Pointing centres and 5σ
  depths come from the alerts themselves.
- **Same pipeline.** Linking, orbit fits and final cuts are those of the DECam
  search. 178 planets were injected into the 76 pixels that hold remaining
  reference planets.
- **Validation.** I injected Gonggong's 12 Rubin detections from 8 nights in
  2026 into real alert data. They came back as one 7-night track with
  0.016″ rms at 89.8 au.
- **Result: no real track passes the cuts.**
  - 70.8% of the injected planets were recovered: 74–79% at V 21–23, 26%
    fainter than V 23.
  - Before the cuts there was one real track, in the ELAIS-S1 deep field. It
    has 4 nights and one detection 2 mag brighter than the other three, so it
    fails both the night and photometry cuts.
  - With time scrambled (seed 1), the same data gave 41 chance tracks before
    the cuts, all in deep fields, and none after.
- **What it adds.** 103 of the 21,740 remaining reference planets (0.47%) would
  have been caught here and not by the DECam search. It is little because in
  2026 Rubin mostly watched sky DECam had already covered, and no alert lies
  within 5° of the Taurus–Orion box's centre. Remaining reference planets with
  at least 5 Rubin nights hold 0.7% of the untested weight.
- **Taurus–Orion check.** Later on 13 December I probed Fink with 1° cones at
  30 grid points across the box (RA 2h–8h, Dec +5°, +15° and +25°;
  `src/fink_probe.py`). None holds a single alert, while the same probe gives
  about 47,000 alerts each in the ELAIS-S1 and ECDFS deep fields. Rubin had not
  yet sent alerts from the box.

**ZTF alert search** (`src/ztf_targets.py` to `src/ztf_vet.py`). A planet
brighter than V ≈ 21 should show up in ZTF's public alerts. These come from
difference images, so crowding matters less than in single-epoch catalogs.
Brown & Batygin's ZTF search (2022) used the early public data releases. The
alerts I used run from June 2018 to 13 December 2026.
- **Targets.** I took the nside-32 pixels north of Dec −32° where remaining
  reference planets brighter than V 20.8, weighted by the chance that every
  search so far missed them, add up to at least 2: 255 pixels, 856 deg². 97%
  of that weight lies within 40° of Galactic longitude 0°, where crowding left
  the DECam search weak and the ZTF + Pan-STARRS limit is only V 17–18.75.
- **Detections.** For each pixel I downloaded every ALeRCE alert object and
  kept those whose detections all fall on one night. I dropped objects with
  earlier detections at the same spot (`ndethist` more than 2 above `ndet`).
  Positions come from ALeRCE and times from the mid-point of each object's
  detections.
  - ALeRCE has few alerts from 2018 and only part of 2019–2020. It is
    complete from 2021.
  - It holds no alerts south of Dec ≈ −29°, so 75 of the 255 pixels are empty
    even where IRSA has images. That leaves 180 pixels, 604 deg².
  - A cone centred exactly on RA 0 makes the ALeRCE API fail (HTTP 500), so
    the download shifts such centres by 0.36″.
- **Images and depth.** IRSA's image table gives every ZTF image overlapping
  each pixel with its 5σ limit, seeing and quality flags. I kept public images
  (`ipac_gid` 1) with no quality flags, on nights when ALeRCE holds alerts for
  the pixel.
- **Calibration on real bodies** (`src/ztf_calib.py`,
  `results/ztf_calibration.csv`). IRSA's moving-object search lists the ZTF
  images that covered Quaoar (V 18.8) and 2002 MS4 (V 20.4). I then looked
  for an ALeRCE alert within 3″ of the predicted position in each image.
  - Partnership and Caltech images give no public alerts (0 of 874 for
    Quaoar). Flagged images give almost none (12 of 134).
  - Of clean public images, Quaoar sets off an alert in 1% when it is fainter
    than the image limit, 12% when it is 0–0.5 mag brighter, and 34%, 39% and
    44% when it is 0.5–1, 1–1.5 and 1.5–2 mag brighter. Bad seeing lowers the
    rate: 54% below 2″, 25% above 3″.
  - 2002 MS4 sits at or below the limit and gave 3 alerts in 1,127 clean
    public images, as the Quaoar rates predict.
  - The injections therefore need a planet at least 0.5 mag brighter than an
    image's limit, and then give it a 40% chance of an alert per image. The
    measured rate for such images is 37.5%, so the completeness below may be
    a few percent optimistic.
- **Same pipeline.** Linking, orbit fits and final cuts are those of the DECam
  search. The magnitude-scatter cut moves to vetting, because the linker sees
  placeholder magnitudes. 2,926 planets were injected into the 180 pixels.
- **Result: six real tracks pass the cuts, and all six fail vetting**
  (`src/ztf_vet.py`, `results/ztf_vet.csv`).
  - Five are toward the Galactic anticentre (RA 6.2h–6.5h, Dec +19° to +23°)
    and one toward the bulge (RA 19.1h, Dec −25°).
  - For each, I predicted the orbit on every usable image night and looked for
    an alert within 3″. A real body at their brightness (V 18.5–19.6) should
    have set off alerts on 88–207 more nights. There are 0–5, and the chance
    of so few is below 1 in 20,000 for every track.
  - Three tracks include a negative difference, meaning a star that faded, not
    a new source. Two have night-to-night brightness scatter above 0.8 mag.
    Five do not fit a Planet Nine-like orbit.
  - The one that does fit (RA 93.85°, Dec +21.49°, 521 au) got a further
    check (`src/ztf_deepcheck.py`, `results/ztf_deep3809.csv`). I ran a fresh
    10″ ALeRCE cone at the predicted position on each of the 473 nights with
    an image there. No alert appears except on the track's own nights, and its
    first detection is a negative difference.
- **Completeness.** 22.8% of the injected planets were recovered: 55% at
  V 15–20, 7% at V 20–20.8, none fainter. Bulge image limits are about V 20.2.
- **Scrambled time** (seed 1, on 47 randomly chosen pixels that hold alerts).
  One chance track passes the cuts and fails vetting the same way (209
  expected alert nights, 0 seen). Scaled to 180 pixels, that is about 4
  chance tracks; the real search found 6. Within counting noise, chance
  alone explains the real tracks.
- **What it adds.** 639 of the 21,740 remaining reference planets (2.94%)
  would have been caught here and by neither the DECam nor the Rubin search.
- **Other routes that did not work.** Fink's ZTF API and NOIRLab's image
  archive were unreachable from this container. DECaPS DR1 single-epoch
  photometry, built for crowded fields, is on Data Lab, but its footprint
  holds only 0.9% of the untested weight.

**Catalogued objects.** Rubin's own solar-system pipeline links moving objects
and reports them to the Minor Planet Center. As of 13 December 2026, JPL's
Small-Body Database lists no body brighter than Eris (H = −1.26). A Planet Nine
of 5–10 Earth masses would have H ≈ −5 to −7, so no catalogued object is a
candidate.

## Reproducing

Code is in `src/`. The scripts expect a sibling `data/` directory, which is
gitignored. The full search downloads about 10 GB. Python 3.13 with numpy,
scipy, astropy, pandas, healpy and requests.

1. `src/refpop.py`, `src/cov_refpop.py`: reference population, remaining
   parameter space, DECam coverage.
2. `src/pixel_pull.py`: download NSC one-night objects for target HEALPix
   pixels. The persistent-source flag is computed on the server, within
   `P9_VETO_ARCSEC` (default 2″). `src/static_density.py` gives the
   persistent-source density per pixel.
3. `src/search_pixel.py`: inject synthetic Planet Nines, link, fit orbits,
   report tracks. The runners are `src/run_list.sh`, `run_list3.sh`,
   `run_list4.sh`, `run_v1.sh` and `run_v1b.sh`. They claim pixels with lock directories, so
   several can run at once. `P9_SCRAMBLE=1` runs the false-positive control
   (`src/run_scramble.sh` and `src/run_scramble_v1.sh` for the 2″ and 1″ data,
   `src/count_scramble.py`, `src/vet_scramble_p9.py`).
4. `src/aggregate.py`: uniform final cuts, completeness, and the surviving
   real tracks.
5. `src/vet_new.py`: vetting. It calls `vet_summary.py` (photometry,
   same-night, bound orbit), `vet_skybot.py` and `vet_deep.py`.
6. Calibration and validation: `src/cal_stars.py`, `src/cal_avail.py`
   (coverage), `src/validate_blind.py` (Eris, Gonggong end to end),
   `src/val_deep.py`, `src/val_p9fit.py`.
7. `src/make_figure.py`: the sky map.
8. `src/geometry.py`, `src/predict.py`, `src/cand_*.py`, `src/validate.py`:
   the IRAS–AKARI candidate test.
9. Rubin alerts:
   - `src/rubin_targets.py` picks the pixels.
   - `src/fink_pull.py`, `src/fink_pull_split.py` and `src/run_split_loop.sh`
     download them from Fink.
   - `src/rubin_prep.py` converts them to the NSC format.
   - `src/run_rubin.sh` and `src/run_rubin_loop.sh` search them.
   - `src/rubin_aggregate.py` gives the cuts and completeness;
     `rubin_aggregate.py scr1` gives the scrambled control.
   - `src/val_rubin_gg.py` is the Gonggong test.

   The `lsst` field radius in `search_pixel.py` is 1.75°. `src/fink_probe.py`
   checks a grid of points for any Rubin alerts.
10. ZTF alerts:
    - `src/ztf_targets.py` picks the pixels.
    - `src/ztf_pull.py` downloads the ALeRCE alert objects and `src/ztf_exp.py`
      the IRSA image list for each pixel.
    - `src/ztf_prep.py` converts them to the NSC format.
    - `src/run_ztf.sh` and `src/run_ztf_loop.sh` search them, with
      `P9_AVAIL=0.40`. The scrambled control runs on the pixels listed in
      `data/ztf_scramble_sample.txt` (a copy is in `results/`).
    - `src/ztf_aggregate.py` gives the cuts and completeness;
      `ztf_aggregate.py scr1` gives the scrambled control.
    - `src/ztf_vet.py` vets tracks that pass, and `src/ztf_deepcheck.py`
      checks one track night by night.
    - `src/most_parse.py` and `src/ztf_calib.py` give the Quaoar and 2002 MS4
      calibration.

    `search_pixel.py` reads `P9_AVAIL`, the chance that a covered image deep
    enough for the planet yields a detection (default 0.9). Its `ztf` field
    radius is 0.485°.
11. 4-night extension:
    - `src/aggregate_n4.py` gives the 4-night completeness and tracks.
    - `src/pixel_pull.py` downloads the NSC detections again for the pixels in
      question.
    - `src/run_vet_n4.sh` runs `src/vet_n4_pix.py`, which combines
      `src/vet_n4.py` (missing nights) and `src/vet_n4_p9.py` (Planet Nine-like
      orbit). `vet_n4_p9.py --validate` tests the orbit check on simulated
      Planet Nines.
    - `src/ps1_check.py`, `src/ps1_refit.py` and `src/ps1_expect.py` run the
      Pan-STARRS1 precovery check, calibrated with `src/ps1_known.py` on a
      JPL Horizons ephemeris of Sedna.
    - `src/dec_ztf_check.py` is the ZTF check.
    - `src/n4_aggregate.py` gives the gain and writes `pixel_summary_dec.csv`,
      which `src/make_figure.py` uses for the map.

Data access goes through the Astro Data Lab query manager (anonymous). The TAP
endpoint was saturated during this work.

## Sources

* Phan et al. 2025, *A Search for Planet Nine with IRAS and AKARI Data*,
  arXiv:2504.17288
* Brown & Batygin 2021, *The Orbit of Planet Nine*, arXiv:2108.09868; reference
  population at data.caltech.edu/records/8fjad-x7y61
* Brown, Holman & Batygin 2024, *A Pan-STARRS1 Search for Planet Nine*,
  arXiv:2401.17977
* Belyakov et al. 2022, DES limits, arXiv:2203.07642
* Nidever et al. 2021, NOIRLab Source Catalog DR2
* Berthier et al. 2006, SkyBoT, the IMCCE virtual-observatory solar-system
  body identifier
* arXiv:2606.00612, *The Mass, Orbit and Location of Planet Nine Derived from
  Classical Astrophysics*
* Fink broker, Fink/LSST object API (api.lsst.fink-portal.org), alert
  statistics for 2026
* JPL Small-Body Database query API (ssd-api.jpl.nasa.gov), queried
  13 December 2026
* Brown & Batygin 2022, *A Search for Planet Nine Using the Zwicky Transient
  Facility Public Archive*, AJ 163, 102
* ALeRCE broker ZTF API (api.alerce.online/ztf/v1); Förster et al. 2021
* IRSA ZTF image metadata (IBE) and Moving Object Search Tool (MOST)
* Schlafly et al. 2018, DECaPS DR1
* Pan-STARRS1 DR2 through the MAST catalog API (catalogs.mast.stsci.edu);
  Chambers et al. 2016, Flewelling et al. 2020
* JPL Horizons API (ssd.jpl.nasa.gov), ephemeris of (90377) Sedna

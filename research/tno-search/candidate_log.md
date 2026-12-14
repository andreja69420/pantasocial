# Candidate log (every track that reached manual review)

| Source | Where / when | Verdict | Why |
|---|---|---|---|
| ZTF bulge, patches 3681/3682 | RA 95.28, Dec +22.47, 2026 Sep–Nov | rejected | first alert moves 57"/h within the night (an asteroid); the other three alerts have drb 0.0001–0.009 (artifacts) |
| ZTF bulge, 8607/8608 | RA 268.34, Dec −22.04, 2025 May | rejected | 2 of 4 alerts have drb < 0.5 |
| ZTF bulge, 8612/8613 | RA 282.01, Dec −24.46, 2025 Jul | rejected | 2 of 4 alerts have drb < 0.5 |
| ZTF bulge, 8363 | RA 301.47, Dec −20.38, 2026 Jun–Aug | rejected | alerts real (drb ≥ 0.9998) but brightness ranges over 3 mag (g 17.7–19.7, i 15.5); ZTF covered the path on 31 other nights inside the 43-day arc, expected ~23 alerts, found 1 |
| ZTF bulge, 8475 | RA 257.47, Dec −19.44, 2026 Jun | rejected | 20 covered nights inside the arc, expected ~12 alerts, found 0 |
| DECam bulge, 9242 track 0 | RA 255.24, Dec −29.47, 2018 Mar–May | rejected | magnitudes 19.4–21.5 inconsistent; 4 covered nights within ±60 d show nothing (p = 3e-5) |
| DECam bulge, 9242 track 1 | RA 255.47, Dec −29.35, 2018 Mar–May, 30.4 au fit | unconfirmed, not credible | the r-band detection has FWHM 0.2" (a cosmic ray) and is 1.5 mag too bright; the other three are at the image limit (z ≈ 21.0); no known object nearby; too few deep exposures to test further |
| ZTF bulge, 8100 (tracks 28–36) | RA 280.8–281.5, Dec −14.9, 2025 Apr–May (7 nights) and 2026 Jul–Aug (up to 16 nights) | **known: (50000) Quaoar** | JPL Small-Body Identification puts Quaoar 0.1–0.2" from the detections (V = 18.9). The search linked it in both seasons with fit residuals of 0.09–0.13" and inclination 8.0°, Quaoar's own. This is the end-to-end check: a real distant object in the crowded bulge comes out of the search |
| ZTF bulge, 8097 (track 44) | RA 272.0, Dec −15.3, 2019 Jun, 4 nights | probably Quaoar (JPL check pending) | lies on Quaoar's path seven years earlier, V = 18.9, inclination 8.0° |
| DECam bulge, 8993 (23 tracks) | RA 276.7–277.8, Dec −27.4 to −28.5, 2019 Jun–Jul (one 60-day window) | rejected or untestable | all 23 have exactly 4 detections on 4 nights at V ≈ 20.5–21.8 (the image limit), with orbits up to e = 0.99 and i = 139°. 7 fail the missing-nights test against other DECam exposures within ±60 d (p 0.04 to 1e-6). The other 16 had no other DECam coverage and cannot be tested; a false-alarm control on the same window decides how to treat them |

## DECam bulge: chance alignments (control, 2026-12-14)

Every DECam bulge track so far (37 from patches 8993, 9506, 9118 and 8991) has exactly 4 detections on 4 nights, at
V ≈ 21–21.8, the image limit. To measure the chance rate, `control_window.py` reran the densest window
(patch 8993, 2019 Jun–Jul, 39,046 detections on 12 nights) with the busiest night's timestamps moved 2 days
earlier. Positions and coverage stay the same, but no real body could link through that night. The control gave
**29 tracks against 23 real**, all with 4 detections and the same rms (median 0.25″ vs 0.22″) and the same share
of inclinations above 40° (10 of 29 vs 10 of 37). So these tracks occur at the rate chance predicts, and none is
evidence of a body. Real bodies in DECam bulge data are seen in several exposures a night (every linkable
synthetic body had 8 or more detections), and the control made no track with more than 4. From here on, only
DECam bulge tracks with 5+ detections or 5+ nights are reviewed (`triage_nsc.py`); 4-detection tracks go to
`nsc_noise.txt`. The limitation: a body caught exactly once on each of 4 nights in these fields can't be told
from chance.

## DECam bulge: pixel-level test with difference-image stacks (2026-12-14)

The bulge fields here were observed by a time-domain programme (object name MISHAPS_F1) with 20–150 exposures a
night. That allows a direct test in the pixels. `stack_diff.py` fetches small NOIRLab cutouts of every exposure
on a night around the predicted path. It subtracts a median template built from 20 same-band exposures taken
2+ days away, when the object is arcminutes off the stamp. It then median-stacks the differences along the
predicted motion. The null comes from the same stack along 40 wrong rates. A fake source of the track's own
magnitude, added to the science stamps before subtraction, shows how strongly a real object would appear.
Without subtraction, crowding limits a 53-exposure stack to z ≈ 20.1, no deeper than one exposure. With it,
the limit is z ≈ 22.4.

| Track | Where / when | Verdict | Why |
|---|---|---|---|
| DECam bulge, 9250 track 37 (= 9122 track 38) | RA 277.63, Dec −28.34, 2019 Jun 30 – Aug 15; 5 detections on 4 nights; fit 43 au, a = 39, e = 0.22, i = 50°, rms 0.33″ | **rejected** (pixel level) | Unknown to JPL, so it was tested in the pixels. Night 2019 Jul 2, z band, 53 exposures over 7.2 h, the track's own 2 left out: the stack along the path gives **−1.3σ**; the injected z = 20.86 source gives **+11.7σ**. A second night (2019 Aug 1) rejects it independently: r stack 0.0σ (injected r = 21.82: +12.0σ, 29 exposures), z stack −0.4σ (injected: +24.0σ, 60 exposures). The two own detections are real flux in their single exposures (z 20.7 and 21.5 in the differences), but nothing follows the orbit through the night's other exposures. Earlier signs agreed: the two r-band nights pull the fit 0.5″ in opposite directions, and all five detections are 0.4–0.9 mag below their exposures' 95% depth |

### Shelved 4-detection DECam tracks: difference-stack verdicts (running, `stack_queue.py`)

The 37 four-detection bulge tracks shelved as chance-level now each get the same pixel test on their detection
nights with the most exposures. A real body caught once a night at the limit would still stand out in the stack.
Verdicts are in `results/stack_verdicts.tsv`. So far, from patch 8993 (2019 Jun–Jul), tracks 2, 3, 4, 5, 7 and
8 are **rejected**: the stack along each path gives −2.1σ to +0.5σ, while an injected source of the track's own
brightness gives +12σ to +94σ. Track 6 and the two 2018 tracks from patch 9242 can't be tested: their path
misses the cutout-safe part of a CCD, or the night has fewer than 8 exposures in one band.

## What the Quaoar recovery changed

1. **ALeRCE's detection records carry no known-object name** (`ssnamenr` is always empty), so the "known" flag in
   `ztf_vet_tno.py` could never fire. Every track that passes alert vetting now goes to the JPL Small-Body
   Identification API at its first and last alert (`jpl_known.py`).
2. **The missing-nights test was too harsh for ZTF in crowded fields.** It gave Quaoar p = 0.001: ZTF imaged its
   position on 7 other nights inside the arc and ALeRCE holds no alert from it on any of them (`missed_nights.py`).
   Those images also hold no other one-night alerts nearby (`img_alerts.py`), so ZTF evidently sent no alerts from
   them at all. The test now counts an image only if it produced at least one other alert in the same CCD quadrant.
   With that rule Quaoar gets p = 0.08. The object at RA 257.47, Dec −19.44 (2026 Apr–Jun) stays rejected with
   p ≈ 5e-8: 19 alert-producing nights inside its arc, none with a detection. JPL knows no object there either.
   Tracks are now auto-rejected only below p = 1e-4 (`triage_ztf.py`).

## ZTF bulge: finished 2026-12-13 ~23:55 UTC

179 patches, 244 tracks (including duplicates from neighbouring patches and overlapping windows).
118 tracks were rejected at alert level (artifacts with drb < 0.5, fast movers, inconsistent brightness). Of the
126 that passed, 114 are Quaoar, found in 2019, 2025 and 2026. The other 12 are one object at RA 257.47,
Dec −19.44, which fails the missing-nights test. **No new object in the ZTF bulge.** Pluto (V ≈ 14.4)
was never inside the downloaded patches (RA 290–309°, Dec −21.5 to −23.6, in 2018–2026), so it is not a test here.

## ZTF anticenter (running)

| Source | Where / when | Verdict | Why |
|---|---|---|---|
| ZTF anticenter, 2652 (track 10) | RA 81.36, Dec +33.11, 2019 Dec, 6 nights, fit 36.7 au, i = 14.7° | **known: (84922) 2003 VS2** | JPL match; a plutino at V ≈ 19.7, near ZTF's limit. Second real object recovered without help |
| ZTF anticenter, 3290 (track 903) | RA 75.11, Dec +25.92, 2026 Oct 5 – Nov 30, 4 nights, fit 34.2 au, a = 273, e = 0.88, i = 24°, V ≈ 19.6 | rejected: **four different known asteroids** | Passed alert vetting (drb ≥ 0.99), the first/last-alert JPL check and the missing-nights test (p = 0.01), so it reached review. Checked one by one, each alert is a different main-belt asteroid, 0.13–0.40″ away: (63715) 2001 QL212, (158134) 2001 FT64, (167412) 2003 WQ131, (295837) 2008 VC3. The r-band alerts also differ by 1.25 mag. `jpl_known.py` now checks every alert when no single body fits, and such tracks are auto-rejected (KNOWN-PARTS) |
| ZTF anticenter, 3294 (track 910) | RA 85.95, Dec +24.03, 2026, 6 nights, fit 39.2 au, a = 75.9, e = 0.52, i = 29.2°, V ≈ 20.1 | **known: (145451) Rumina (2005 RM43)** | JPL match. Third real distant object recovered without help |

## DECam ecliptic fields (running)

| Source | Where / when | Verdict | Why |
|---|---|---|---|
| DECam ecliptic, 6976 (track 0) | RA 1.28, Dec −6.65, 2017 Sep 21 – Nov 27, 4 detections on 4 nights, fit 53.3 au, e = 0.70, i = 37.7°, rms 0.13″ | rejected: brightness | On the r scale the detections read 22.4, 21.7, 18.4 and 19.8: a 3.9-mag spread from four unrelated sources (one of them 3.9″ wide). Also never seen on 7 other nights that covered the predicted path (p = 8×10⁻⁵) |
| DECam ecliptic, 6976 (track 1) | RA 1.23, Dec −7.60, 2017 Sep 21 – Nov 27, 4 detections on 4 nights, fit 33.7 au, e = 0.65, i = 39.2°, rms 0.06″ | rejected: brightness | g 21.2 but r 23.2 and 23.4 (a real body is brighter in r than in g), z 20.3: a 2.9-mag spread on the r scale |
| DECam ecliptic, 6848 (track 2) | RA 3.50, Dec −5.93, 2013 Aug 31 – Oct 10, 5 detections on 5 nights, fit 43.3 au, a = 39.4, e = 0.10, i = 22.3°, rms 0.01″ | **known: (469372) 2001 QF298** | JPL match 0.1″ from the first detection; a plutino at V ≈ 21.7 (detections g 21.8–22.1, r 21.5, z 21.3). Seen on 1 of 3 other covered nights (p = 0.08). First real distant body recovered without help by the DECam search |
| DECam ecliptic, 6721 (track 12) | RA 4.35, Dec −4.72, 2016 Sep, 4 detections on 4 nights, fit 39.6 au, a = 45.0, e = 0.17, i = 6.5°, rms 0.04″ | **known: (2014 QX510)** | JPL match 0.2″; a classical Kuiper-belt object at V ≈ 23.1. Identified automatically by the new triage check. Shows the DECam search reaches real bodies at V ≈ 23 with only 4 detections |
| DECam ecliptic, 6212 (track 34) | RA 10.45, Dec −1.35, 2014 Nov, 5 detections on 5 nights, fit 42.7 au, a = 60.0, e = 0.51, i = 5.4°, rms 0.05″ | **known: (2013 RE109)** | JPL match 0.2″, V ≈ 22.7. Identified automatically |
| DECam ecliptic, 6597 (track 42) | RA 17.20, Dec −5.19, 2014 Nov, 6 detections on 5 nights, fit 37.7 au, a = 50.7, e = 0.37, i = 19.5°, rms 0.04″ | **known: (2014 TB86)** | JPL match 0.1″, V ≈ 22.4. Identified automatically |
| DECam ecliptic, 6341 (track 53) | RA 18.91, Dec −2.51, 2018 Oct, 4 detections on 4 nights, fit 37.0 au, a = 40.4, e = 0.22, i = 9.6°, rms 0.05″ | **known: (836666) 2012 TD324** | JPL match 0.0″, V ≈ 22.7. Identified automatically |
| DECam ecliptic, 5958 (track 54) | RA 17.42, Dec +0.77, 2013 Sep 2 – Oct 7, 4 detections on 4 nights, fit 30.2 au, a = 24.0, e = 0.36, i = 12.2°, rms 0.08″ | rejected: single-exposure blips | Brightness consistent (g 23.2, g 23.8, z 23.0, i 22.5) and the motion speeds up toward October opposition as it should. But each detection is one measurement. On Oct 7, the 3 other i and 4 r exposures within 33 minutes were 0.6–0.7 mag deeper than needed and show nothing within 4″, though the i detection is 1 mag above the limit. The Oct 6 z detection is narrower than the seeing (0.51″). Also unseen on 3 other covered nights (p = 0.005) |
| DECam ecliptic, 5958 (track 55) | RA 18.77, Dec +0.27, 2013 Oct – Nov, 10 detections on 6 nights, fit 36.9 au, a = 47.4, e = 0.28, i = 32.3°, rms 0.10″ | **known: (2013 RP124)** | JPL match 0.0″, V ≈ 22.7. Identified automatically |
| DECam ecliptic, 5958 (track 61) | RA 18.52, Dec −0.70, 2013 Oct 8 – Nov 22, 4 detections on 4 nights, fit 36.2 au, a = 65.0, e = 0.80, i = 11.4°, rms 0.29″ | rejected: residuals and missing repeats | Residuals of 0.29″ are three times those of the real bodies above (0.01–0.10″). On Nov 4 the 380 s r exposures an hour before and after the r = 23.9 detection were 0.6 mag deeper than needed and show nothing on the path. No other night covered it |
| DECam ecliptic, 5958 (track 63) | RA 18.45, Dec −0.00, 2013 Oct 7 – Nov 22, 4 detections on 4 nights, fit 31.2 au, a = 19.6, e = 0.99, i = 127.6°, rms 0.28″ | rejected: residuals, noise-level detection | Residuals 0.28″, about three times those of real bodies. The Oct 8 detection is g 24.6, fainter than that exposure's 95% depth (24.2), so it is most likely noise. The 4 r exposures minutes earlier that night were 0.8 mag deeper than the track's median brightness needs and show nothing. The retrograde near-parabolic orbit alone would not rule it out: comet Bernardinelli–Bernstein was found at 29 au on such an orbit |
| DECam ecliptic, 6342 (track 77) | RA 18.36, Dec +0.20, 2013 Sep – Oct, 4 detections on 4 nights, fit 35.9 au, a = 18.4, e = 0.98, i = 167.9°, rms 0.30″ | rejected: residuals | Residuals 0.30″, three times the largest of the nine known bodies recovered (0.10″). No other night or same-night exposure covered it, so nothing else can test it |
| DECam ecliptic, 6342 (track 82) | same detections as track 61, linked again from the neighbouring patch | rejected (duplicate of track 61) | |
| DECam ecliptic, 6342 (track 83) | same detections as track 63, linked again from the neighbouring patch | rejected (duplicate of track 63) | |
| DECam ecliptic, 6342 (track 91) | RA 20.05, Dec −1.15, 2014 Nov, 4 detections on 4 nights, fit 28.8 au, a = 29.2, e = 0.25, i = 36.2°, rms 0.01″ | **known: (309239) 2007 RW10** | JPL match 0.0″, V ≈ 21.4. A body sharing Neptune's orbit (a quasi-satellite of Neptune). Identified automatically |
| DECam ecliptic, 6343 (track 185) | RA 22.49, Dec −3.83, 2014 Oct, 6 detections on 5 nights, fit 31.3 au, a = 67.7, e = 0.54, i = 26.9°, rms 0.04″ | **known: (883538) 2016 SE56** | JPL match 0.1″, V ≈ 22.2. A scattered-disc object near perihelion. Identified automatically |
| DECam ecliptic, 6343 (track 186) | RA 22.44, Dec −4.18, 2014 Oct, 4 detections on 4 nights, fit 46.5 au, a = 473, e = 0.90, i = 12.4°, rms 0.03″ | **known: (765047) 2013 RA109** | JPL match 0.1″, V ≈ 22.9. An extreme TNO (a ≈ 460 au, perihelion ≈ 46 au), one of the bodies in the Planet Nine clustering studies. The 4-detection fit alone recovers its very elongated orbit. Identified automatically |

These two showed that the linker, which compares brightness only pair by pair, can chain unrelated sources in the
lighter ecliptic fields, where nights have too few exposures for the pixel stack. `src/triage_nsc.py` now
rejects any DECam track whose detections span more than 1.5 mag on the r scale (typical TNO colours: r = g − 0.7,
i + 0.3, z + 0.4), and gives ecliptic tracks the missing-nights test automatically (rejected below p = 10⁻⁴).

Tracks 54 and 61 added a same-night part to that test. A detection that is a single NSC measurement should repeat
on the other exposures of its night, within 3 h, that covered the predicted spot with at least 0.5 mag to spare.
A real body's repeats appear in NSC as chunks of 1–4 consecutive exposures listed at their mean time, so any
short-lived NSC object on the path whose time span overlaps the exposure counts. Each exposure counts as covered
with probability 0.65, as for other nights (chip gaps, dead CCDs, blends). On the 8 known bodies recovered so far,
the combined p is never below 0.0098; (2013 RP124) repeats on 7 of 9 such exposures. Track 54 drops to p = 10⁻⁵,
below the 10⁻⁴ cut (`src/vet_tracks.py`, `src/vt_sametest.sh`; per-exposure detail with `src/vt_detail.py`).

Tracks 61, 63, 77 and 82 all fit with residuals near 0.3″, so `src/triage_nsc.py` now also rejects any DECam track
above 0.2″. The nine tracks matched to known bodies fit to 0.015–0.10″ (median 0.044″), while about half of all
ecliptic tracks sit at 0.24–0.34″.

## Shift-and-stack field runs

| Source | Where / when | Verdict | Why |
|---|---|---|---|
| Bulge 2019, CCD 7, night 1 | RA 277.779, Dec −27.606, 2019 June 24, r ≈ 23.6, S/N 9.2, motion 2.1″/h west and 0.75″/h across the ecliptic | rejected: no second night | Passed every night-1 cut, but nearly all its signal came in the second half of the night (S/N 3.2, then 9.0). On night 2, carried forward on its own motion, the best peak in the search box was S/N 3.2, at the box corner; a real body this bright gives about 9. No known TNO or Centaur within 0.1° (JPL), and the nearest of the 208 known near the field, including Rubin's, was 54′ away. Most likely a variable source or a residual artefact |


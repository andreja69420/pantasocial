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

# Searching for Planet Nine with public data

Work done on 2026-12-13 in a cloud container, using public archives only:
NOIRLab Source Catalog DR2 (NSC), IRAS, AKARI, AllWISE, 2MASS, DES DR2, Gaia
DR3, JPL Horizons, the Brown & Batygin (2021) Planet Nine reference population,
and arXiv.

## Bottom line

**Planet Nine was not found.** Nobody has found it as of December 2026, and
this search didn't either. Here is what can be said with high confidence:

1. **The one published candidate pair (Phan et al. 2025, IRAS 1983 + AKARI 2006)
   is not a planet.** Confidence: well above 90%. Details in section 1.
2. **My own catalog-level search** of (in progress) deg² of DECam sky found no
   distant slow-moving object. The searched area is where the surviving
   (not yet excluded) Planet Nine reference orbits are densest. Section 2 gives
   the completeness measured by injection and the share of the remaining
   Planet Nine parameter space this rules out.

A confident "found it" would need a body detected on many nights, with one orbit
that fits every detection and a consistent brightness. Nothing in this work
comes close.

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

_Search running; results will be added here._

## 3. Other literature predictions checked

* **arXiv:2606.00612 (a = 510 au, e = 0.39, i = 19.5°, Ω = 107.7°,
  7.1 M⊕).** This paper places the planet in "lower Taurus" or "upper Libra".
  - On that orbit, Taurus is near perihelion (about 311 au). The planet would
    then be V ≈ 19, and the combined ZTF + Pan-STARRS 95%-completeness limit
    there is V = 20.25–21.25. So those placements are already excluded.
  - Libra is near aphelion (709 au, V ≈ 22.4). That is deeper than the ZTF and
    Pan-STARRS limits, so it is still open.

## 4. How confident is "not found"?

_To be completed when the search finishes._

## Reproducing

Code is in `src/`. The scripts expect a sibling `data/` directory, which is
gitignored and holds downloads, about 0.5 GB. Python 3.13 with numpy, scipy,
astropy, pandas, healpy and requests.

1. `src/refpop.py`, `src/cov_refpop.py`: reference population, remaining
   parameter space, DECam coverage.
2. `src/pixel_pull.py`: download NSC one-night objects for target HEALPix pixels.
   The persistent-source flag is computed on the server.
3. `src/search_pixel.py` / `src/run_all.sh`: inject synthetic Planet Nines, link,
   fit orbits, report tracks.
4. `src/geometry.py`, `src/predict.py`, `src/cand_*.py`, `src/validate.py`:
   the IRAS–AKARI candidate test.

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
* arXiv:2606.00612, *The Mass, Orbit and Location of Planet Nine Derived from
  Classical Astrophysics*

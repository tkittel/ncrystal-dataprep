# Data collection: size against precision

What it costs to describe the ENDF/B-VIII.1 data up to 1 keV, at different precision. No choice is made. Numbers are from `output/collect.txt` and `output/compare_published.txt`, made by `scripts/collect_summary.py` and `scripts/compare_published.py`.

## Method

- The resonances are those of ENDF. Below 20 eV, its tables of cross sections are replaced by constant scattering and 1/v absorption, with a few exceptions, see section 8 of [process_study.md](process_study.md). U235 has individual resonances only up to 100 eV.
- The average over the thermal motion is that of a free gas, as in NJOY (same section).
- Data up to 2 keV is used. The fits go to 1.1 keV, with the resonances up to 1.2 keV, and precision is judged up to 1 keV. This avoids edge effects.
- Per nuclide, one smooth background plus one term per resonance is fitted to absorption, scattering and b (b only up to 100 eV), at 1, 50 and 293.15 K together. It is then checked from 0.1 to 1200 K.
- The background is powers of sqrt(E) plus the tails of two terms above the range (8 numbers per curve). Very broad bumps are added only where needed.
- Resonances are dropped, weakest first, as long as the errors stay within the targets.

## Size

As 4 byte numbers, in total for all nuclides. Largest error, relative to the nuclide itself:

| 0-5 eV | 5-20 eV | 20-100 eV | 100-1000 eV | Size |
|---|---|---|---|---|
| 0.1% | 0.1% | 0.1% | 0.1% | 318 kB |
| 1% | 1% | 1% | 1% | 291 kB |
| 1% | 1% | 20% | 20% | 262 kB |
| 1% | 1% | 1% | smooth only | 119 kB |
| 1% | 1% | 5% | smooth only | 110 kB |
| 5% | 5% | 20% | smooth only | 95 kB |
| 1% | 1% | smooth only | smooth only | 54 kB |
| 1% | smooth only | smooth only | smooth only | 31 kB |

- The upper energy decides the size, not the precision: a resonance is either included or not, and once included it is precise. A coarser target saves little, unless resonances are left out.
- Most of the size is between 100 eV and 1 keV.
- U233 and U235 alone take 44 kB of the 291 kB, and 15 kB of the 119 kB. A coarser target for uranium hardly helps, as nearly all resonances are still needed.
- For the nuclides with a natural abundance, judging errors on the natural element instead saves about 12% up to 1 keV and 22% up to 100 eV, but makes rare isotopes in enriched materials less precise.
- "Smooth only" means that resonances are left out, so the errors at each of them are large. Resonances up to 50% above the last range with a target are included where needed. Without them, those just above 100 eV give errors of more than 5% below it for about 60 nuclides.
- Rounding all numbers to 4 bytes is harmless (at most 0.5% for the worst nuclide, Gd152).

## Accuracy reached

- With all resonances, the largest error of the median nuclide is below 0.01% in all ranges, from 0.1 to 1200 K.
- The 1% target is missed by no nuclide below 5 eV, 3 at 5-20 eV and 9-10 in each range above. The reason is mostly the ENDF data itself:
  - Rare isotopes with little data: Ca46 (83%), and S33, Hg204 and Os184 (up to 2.5%).
  - Steps in the (n,alpha) table: Zn64 (4%, at 354 eV) and Nd143 (2%, at 100 eV).
  - Averages where resolved resonances end: Lu176, W180, Ba132, Ta180, Dy156, Pm147 and Pa231 (up to 5%).
- Cu63 is the only case where the file asks for the energy shift of p-wave resonances, which is included: 0.003 eV for the narrow one at 401.8 eV. Without it, errors there are 9% at 1 K. In Zr96, NJOY gives a 3% smaller neutron width for the resonance at 301.3 eV than the file has (2% error).
- Requiring the precision at 1 K rather than only at room temperature changes the size by about 1%.

## Limits of ENDF

- For 46 nuclides the resolved data ends below 1 keV, among them Eu151 (100 eV), Lu176 (102 eV), Gd155 (183 eV), Hf177 (250 eV), Gd157 (307 eV) and Sm149 (520 eV). Above, only averages are known. ENDF often has a step there, typically 10-40% on average, and more for rare isotopes. A soft step is used in the fits.
- The precision is not judged within 25% of these energies.
- Lu176 has an error in the elastic cross section at 200 eV (1.918 b between 19.9 b at 140 eV and 18.3 b at 300 eV, while the total and capture give 19.2 b). It is corrected in `collect.py`.

## Published values

- **b of the rare earths** (Lynn and Seeger 1990, through the fits of Von Dreele 2024): the energy dependent part agrees well with ENDF. The real part mostly differs by a constant, about 0.8 fm for Er167 and Yb168, 1 fm for Gd155, 2 fm for Lu176 and 1-2 fm for Eu151. This supports keeping the existing b at 2200 m/s and taking only the energy dependence from ENDF. For Sm149 and Eu151 the fits lack resonances near 0.9 and 1.1 eV.

Absorption at 2200 m/s, for strong absorbers:

| Nuclide | NCrystal | ENDF | Published |
|---|---|---|---|
| Cd113 | 20.60 kb | 19.86 kb | 20.6(4) (Mughabghab 2003), 20.06 (Kopecky 2009), 19.98(33) (Volev 2013) |
| Sm149 | 42.08 kb | 40.14 kb | 40.14(60) (Mughabghab 2003) |
| Gd155 | 61.1 kb | 60.9 kb | 62.2(22) (Mastromarco 2019) |
| Gd157 | 259 kb | 253 kb | 239.8(93) (Mastromarco 2019) |
| Dy164 | 2.84 kb | 2.65 kb | 2.65(7) (Mughabghab 2003) |

- The newer measurements of Cd113 support ENDF, or a value about 1% above it. The last two Cd values are derived in `scripts/compare_published.py`: from the parameters of the 0.178 eV resonance alone, and from the total cross section of natural Cd.
- Several more nuclides in NCrystal are more than two standard deviations from Mughabghab 2003, where ENDF is not: Ti49, Ga69, Ga71, Br81, Sn117, Ba130, Er170, Tm169, Yb171, Yb174 and Os192. ENDF has nearly the same numbers as Mughabghab for many of them, so the two are hardly independent.
- **Dy164:** Block et al. 2016 (Table 7) measured 2980(10) b, and print 2981 b for ENDF. ENDF has 2650 b at 2200 m/s, so both are probably averages over a thermal spectrum (a factor 1.128). The measurement then supports about 2650 b.

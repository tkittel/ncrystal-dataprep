# Be

Decided: absorption 8.3 mb at 2200 m/s, for natural Be and Be9 (NCrystal
patch `080500-atomdb-beryllium-absorption.patch`). Sears 1992 had 7.6(8) mb.

![capture](capture.svg)

- 8.3 mb is the weighted mean of the three precise measurements of the
  9Be capture itself, which impurities in the sample can not affect:
  8.30(12) mb, chi2 0.4 for 2. They are Conneely et al. 1986 (prompt gamma,
  doi:10.1016/0168-9002(86)91026-0), Firestone and Revay 2016 (prompt
  gamma, doi:10.1103/PhysRevC.93.054306) and Wallner et al. 2019
  (activation and AMS, doi:10.1103/PhysRevC.99.015804).
- Left out of the mean:
  - Methods measuring the absorption of the whole sample (open points), as
    they include the absorption of its impurities.
  - Marin-Lambarri et al. 2020 (9.7(5) mb,
    doi:10.1103/PhysRevC.102.044601): its neutron flux was not measured
    with the samples, and it gives no error budget.
  - The element-specific measurements before 1986 make no difference, with
    errors of 1 to 3 mb.
- Other selections (weighted means, from `capture.py`):

  | Selection | Mean | chi2 |
  | --- | --- | --- |
  | Conneely 1986, Firestone 2016, Wallner 2019 | 8.30(12) mb | 0.4 for 2 |
  | the same, Conneely scaled to the 14N standard of 80.0 mb (77.2 mb used) | 8.33(12) mb | 2.0 for 2 |
  | all element-specific except Marin-Lambarri 2020 | 8.29(12) mb | 1.4 for 5 |
  | all element-specific | 8.36(11) mb | 8.1 for 6 |
  | all | 8.45(11) mb | 27.9 for 10 |

- The source of 7.6(8) mb can not be traced. Older values scatter from 6.0
  to 10.2 mb.
- Absorption is 1/v: 9Be has no resonance below 622 keV.
- ENDF/B-VIII.1 refitted its 9Be capture to the modern measurements.
- Effect: totals of Be below the Bragg cut-off (beyond 4 Aa) +8.5% at 20 K
  and +7% at 77 K, unchanged at room temperature. BeO likewise.
- No transmission data of cold Be can test the value: all are 35% or more
  higher than NCrystal 4.4.6, from impurities of the Be samples of the
  1950s to 1980s.

Incoherent cross section: kept at 0.0018 b, as in Sears 1992. Mughabghab
2018 has 0.004(1) b, which would raise the totals of Be below the Bragg
cut-off by 9% (5 Aa) and 6% (8 Aa) at 20 K.

- Glaettli et al. 1987 (doi:10.1007/BF01292403) measured the spin
  dependence of 9Be directly, by pseudomagnetic precession, which
  impurities other than hydrogen can not affect: b+ - b- = +0.24(7) fm,
  sigma_inc 0.0017(10) b. Hydrogen would lower the value, but only if its
  relaxation time matched that of 9Be. The error is mostly from the
  Korringa constant of Be.
- 0.004(1) b is from Scherm and Schmatz 1964 (doi:10.1515/zna-1964-0310):
  the scattering of Be of 99.98% purity (BeO up to 3000 ppm) below the
  Bragg cut-off at low temperature, rising from 4.1 mb at 6.7 Aa to 6.2 mb
  at 11.3 Aa from BeO inclusions, extrapolated to 4(1) mb at zero
  wavelength. The authors call it an upper limit of the spin-incoherent
  cross section, as it includes impurities (by their estimate, 0.2 at% O
  gives about 10 mb).
- Mughabghab's own b+ 7.87(4) and b- 7.63(4) fm give 0.0017 b.

Coherent scattering length: kept at 7.79(1) fm, as in Sears 1992 (from an
unpublished transmission measurement, Waschkowski et al. 1978, recommended
by Koester et al. 1991).

- The totals at 0.5 to 10 eV of Koester and Waschkowski 1973 (6.149 b) and
  Harvey et al. 1982 (6.149 to 6.151 b), corrected for capture, the
  neutron-electron scattering length and binding, give 7.770 fm (7.774 to
  7.776 fm with the binding of the Be_sg194 model). Mughabghab 2018 has
  7.778(3) fm from the same data, uncorrected.
- 7.77(2) fm, with the error mostly from the unknown BeO content of the
  samples (sintered Be has up to 1.5 wt%), is 1.3 sigma from 7.79 fm.
  It would lower Bragg peaks by 0.5%, and no measured data of Be can
  tell the two apart.
- Other direct values are far less precise: Bragg diffraction 7.74(10) fm
  (Wilkinson 1961), older ones 7.57 to 8.9 fm. No interferometry.

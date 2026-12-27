# Be

Decided: absorption 8.3 mb at 2200 m/s, for natural Be and Be9 (NCrystal
patch `080500-atomdb-beryllium-absorption.patch`). Sears 1992 had 7.6(8) mb.

![capture](capture.svg)

- The three precise measurements of the 9Be capture itself (prompt gamma,
  activation with AMS), which impurities in the sample can not affect, give
  8.30(12) mb (weighted mean, chi2 0.4 for 2): Conneely et al. 1986
  (doi:10.1016/0168-9002(86)91026-0), Firestone and Revay 2016
  (doi:10.1103/PhysRevC.93.054306), Wallner et al. 2019
  (doi:10.1103/PhysRevC.99.015804). 8.33(12) mb with the 1986 value scaled
  to the 14N standard of 80.0 mb (Conneely et al. used 77.2 mb). Marin-Lambarri et al. 2020
  (doi:10.1103/PhysRevC.102.044601) gives 9.7(5) mb, with a flux not
  measured with the samples. With it: 8.37(12) mb, chi2 7.0 for 3.
- The source of 7.6(8) mb can not be traced. Older values scatter from 6.0
  to 10.2 mb. Methods measuring the absorption of the whole sample include
  its impurities.
- Absorption is 1/v: 9Be has no resonance below 622 keV.
- ENDF/B-VIII.1 refitted its 9Be capture to the modern measurements.
- Effect: totals of Be below the Bragg cut-off (beyond 4 Aa) +8.5% at 20 K
  and +7% at 77 K, unchanged at room temperature. BeO likewise.
- No transmission data of cold Be can test the value: all are 35% or more
  higher than NCrystal 4.4.6, from impurities of the Be samples of the
  1950s to 1980s.

Open:

- sigma_inc: 0.0018(9) b (Sears, from Glaettli et al. 1987) or 0.004(1) b
  (Mughabghab 2018, contradicting his own b+ and b-). At 20 K below the
  Bragg cut-off it matters as much as the absorption.
- b: 7.79 fm, or 7.77(2) fm from the epithermal totals of Koester and
  Waschkowski 1973 and Harvey et al. 1982 (-0.5% on Bragg peaks).

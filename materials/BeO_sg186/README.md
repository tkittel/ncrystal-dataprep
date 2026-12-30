# BeO_sg186

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, so there is no quick fix.
- **Proposed, not applied** (`output/BeO_sg186.ncmat`): the same data lines
  (cell, sites, ENDF/B-VIII.0 VDOS curves) with a header following
  `docs/ncmat_style.md` (`matutils.with_header`). The validation page is
  written for it, so its curves are those of the file of NCrystal 4.4.6.
- The VDOS curves are kept: phonondb mp-2542 (PBEsol, Born charges) and the
  Materials Project mp-2542 (pheasy) agree with them within 1% in mean
  phonon energy and within 0.1% in total cross section, and neither is
  closer to the measurements overall. None agrees with the calorimetry of
  Furukawa and Reilly (1968) within its uncertainty. The file is 13.2%
  below it at 20 K, within 2.4% at 40 and 50 K and 5.1% above it at 100 K.
  phonondb is 3.2% above it at 20 K and 9 to 13% above it from 30 to 80 K,
  the Materials Project (with its Born charges) 14.8% at 20 K and 12 to
  18% from 30 to 80 K. The branches of phonondb are 3 to 6% below
  those measured by neutron scattering (Ostheller et al. 1968) on average.
- Measured total cross sections: only Fermi, Sturm and Sachs (1947, EXFOR
  11248002 and 11248003, BeO powder at room temperature). Above 30 meV the
  file is within 1.4% of them.
- Displacements at room temperature from gamma-ray diffraction (Downs,
  Ross and Gibbs 1985): the file is 5.3% (Be) and 4.7% (O) below them.
- Upstream data problems found: the |q| column of the LA branch along
  [0001] in Table I of Ostheller et al. uses the qmax of [01-10] (see
  Sources), and 6 of the 8 COD entries of Hazen and Finger with uij break
  U12 = U11/2 (see Structure).

## Review of the existing file

- Structure: Wyckoff 1963 (COD 9008861), a = 2.698, c = 4.38 Aa, z(O) =
  0.378. It agrees with the single crystal X-ray refinements of Hazen and
  Finger (1986) at room temperature (a = 2.6983, c = 4.3776 Aa, z(O)
  0.3771 to 0.3784 for five crystals, COD 9014120, 9014858, 9014411,
  9014346, 9015191): density 3.0084 against 3.0093 g/cm3, Bragg cross
  sections within 0.16 to 0.23% (`results/plots/structures.svg`), Be-O distances
  1.647 to 1.656 against 1.647 to 1.655 Aa. The relaxed cell of mp-2542
  (a = 2.6943, c = 4.3760 Aa) is 0.4% smaller in volume (Bragg 0.66%).
- Compatible entries listed: COD 1010943 (Aminoff 1925: a = 2.685,
  c = 4.369 Aa, density +1.2%, Bragg cross sections 1.9% from the file)
  and COD 1010526 (Zachariasen 1925: a = 2.694, c = 4.393 Aa, same volume,
  Bragg 0.68%), and mp-2542. The proposed header lists the three
  anisotropic room temperature refinements of Hazen and Finger,
  Zachariasen 1925 and mp-2542, and drops Aminoff 1925.
- Composition, sites and space group are right. Both sites are 2b (3m).
- VDOS: those of ENDF/B-VIII.0 (Brown et al. 2018), from the files
  tsl-BeinBeO.leapr and tsl-OinBeO.leapr, calculated by the LEIP group of
  North Carolina State University with VASP (GGA, 2x2x2 supercell, 3x3x2
  k mesh, 400 eV) and the PHONON code (Hawari 2008, OSTI 934786).
  ENDF/B-VIII.1 keeps the same phonon spectra. Grids from 1 meV (Be) and
  4 meV (O) to 150 meV. Both curves have a tail up to 148 meV, above the
  highest measured phonon (E1 LO, 135.8 meV), with 1.3% (Be) and 0.7% (O)
  of the modes above 136 meV. phonondb ends at 134 meV.
- Header problems (fixed in the proposed header): the tool name
  ncrystal_onlinedb2ncmat, title capitalisation and no mineral name
  (bromellite, docs/titles.md), no phase range (alpha-BeO up to the
  alpha-beta transition at 2373(15) K, NIST-JANAF Be-044), no book data of
  the Wyckoff reference, no publication for the VDOS curves, the Materials
  Project address without www, and no statement on the uij.

## Sources

- Structure: COD 9008861 (Wyckoff), 1010526, 1010943, the ten entries of
  Hazen and Finger 1986 (J. Appl. Phys. 59, 3728, doi 10.1063/1.336756):
  room temperature crystals 1 to 3 (9014120, 9014858, 9014411, with uij)
  and crystals 1 and 2 in the pressure cell (9014346, 9015191, Uiso), and
  one crystal at 543, 763, 963, 1073 and 1183 K (9015790, 9015050,
  9016112, 9014809, 9014057). mp-2542 (CIF).
- Phonons: phonondb mp-2542 (NIMS MDR dataset
  5a14f80b-4436-4bad-845a-57362adef6b6, PBEsol, Born charges, 4x4x2
  supercell), force constants, Born charges and dielectric tensor of the
  Materials Project mp-2542 (pheasy, applied by `phonons.load_mp`).
- Heat capacity: NIST-JANAF Be-044 (below 298 K the values of Furukawa and
  Reilly), and Furukawa and Reilly, NBS Report 9905 (1968) 28,
  doi 10.6028/nbs.rpt.9905 (open): adiabatic calorimetry on 77.354 g of
  sintered BeO (crystallites about 3e-6 m) from 15.6 to 370 K, stated
  uncertainty 0.1% above 100 K and 5 to 10% at 15 K, smoothed values in
  their Table 2 (transcribed, input/furukawa1968_table2.csv, 15 to 373.15
  K, printed to 0.001 cal/(K mol), so with few digits below 40 K, where
  they were adjusted to the extrapolation below 15 K). It agrees with
  NIST-JANAF within 0.02% at 100, 200 and 298.15 K. Their text gives the Debye
  temperature at 0 K of their extrapolation below 15 K, 1269 K, and that
  of Gmelin (1966), 1400(10) K, whose Cp is about 20% above theirs from 15
  to 75 K (Kelley 1939: +45% at 55 K, fine powder). Both are used here only
  as quoted there.
- Displacements: Hazen and Finger 1986 (X-ray, uij in COD). Downs, Ross and
  Gibbs, Acta Cryst. B 41 (1985) 425, doi 10.1107/S0108768185002403:
  neutron (1.075 Aa, strong extinction) and 103 keV gamma-ray diffraction
  on a single crystal at room temperature, several refinement models, and
  a comparison with earlier refinements (Tables 1 and 3, transcribed,
  input/downs1985_table1.csv and downs1985_table3.csv). Used here: Ueq =
  (2 U11 + U33)/3 of the gamma-ray refinement GSF-HO (high order data) and
  of the neutron refinement, and U = B/(8 pi^2) of the earlier neutron
  refinements of Pryor and Sabine 1964 (powder) and Sabine and Hogg 1969
  (single crystal) as given in Table 3.
- Phonons measured: Ostheller, Schmunk and Kearney, report IN-1129 (1968),
  doi 10.2172/4508063 (open): inelastic neutron scattering on a single
  crystal at room temperature, TA, LA and LO along [01-10] and TA, TO and
  LA along [0001] (Table I, transcribed, input/ostheller1968_table1.csv,
  40 points, no uncertainties of the energies). The |q| column of the LA
  branch along [0001] (0.4034 to 1.3446 1/Aa) is q/qmax x 1.3446, the qmax
  of [01-10], while the report's Figure 4 plots these points at q/qmax x
  0.7177 (about 0.215 to 0.72 1/Aa), in the same panel as the TA and TO
  branches along [0001]. With the printed |q| the LA branch would start
  with a slope of 43 meV Aa, below that of the TA branch (47) and half
  that of C33 (84.3). So the printed column is taken as a misprint and
  q/qmax x 0.7177 is used: the LA branch then starts at 80.6 meV Aa, 4.5%
  below the C33 slope at its first point (xi = 0.15). Its text gives the
  intercept of the low optical branches at the zone centre, 40.9(0.75) meV,
  and quotes the infrared and Raman frequencies of Loh (Phys. Rev. 166
  (1968) 673): 340, 684(9.5), 725, 1095 and 1085 1/cm (E2, E2, E1 TO,
  E1 LO, A1 LO). Loh is used only as quoted there.
- Elastic constants: Bentle, J. Am. Ceram. Soc. 49 (1966) 125, abstract:
  C11 = 470, C12 = 168, C13 = 119, C33 = 494, C44 = 153 GPa (ultrasonic
  pulse echo, room temperature).
- Total cross sections: EXFOR has only Fermi, Sturm and Sachs (Phys. Rev.
  71 (1947) 589), 11248002 (velocity selector, 45 points, 2.7 to 200 meV)
  and 11248003 (crystal spectrometer, 12 points, 28 to 501 meV), BeO
  powder at room temperature. A search of the EXFOR index for BeO, Be-O
  compounds and BERYLLIUM OXIDE found nothing else at thermal energies
  (Walton et al. 1960 mention BeO but compiled other samples, 12593003 is
  one Be point from BeO). Element checks: Harvey et al. 1982 (13733002,
  sintered Be, 1 to 9.7 eV) and Melkonian 1949 (11150005, O2 gas).
- Not found open: measured inelastic spectra or a phonon density of
  states of BeO (Begum et al. 1962, cold neutrons 100 to 1000 K), total
  cross sections at other temperatures and microstructures (Zhezherun et
  al. 1963), and the inelastic X-ray dispersion of Bosak et al. 2008 (the
  repository page asks for a bot check). See papers_wanted. Also closed,
  calculations only: Al-Qasir et al. 2015, Zergoug et al. 2026, IRMA 2026.

## Structure

The structure of the file is kept (see Review). Its cell is within 0.06%
of the room temperature cell of Hazen and Finger.

Displacements: both sites are on the 3-fold axis (U11 = U22 = 2 U12,
U13 = U23 = 0). phonondb gives nearly isotropic tensors at 293 K
(anisotropy 0.037 for Be, 0.007 for O, below `ANISO_THRESHOLD`), the
Materials Project 0.042 and 0.002. The X-ray refinements of Hazen and
Finger scatter between crystals (anisotropy of Be 0.03 to 0.21, of O 0.07
to 0.29, and U33/U11 of Be from 0.81 to 1.05), and 6 of the 8 COD entries
with uij break U12 = U11/2 (symmetrised here): 9014120 (O), 9014411 (O),
9014858 (Be and O), 9016112 (Be and O), 9014809 (Be and O) and 9014057
(Be), by 0.00013 to 0.00014 Aa^2 except Be in 9014809 (0.00043 Aa^2).
The gamma-ray refinement of Downs et al. gives U33/U11 of 0.91 (Be) and
0.97 (O). With any of these shapes
the Bragg cross sections at 293 K change by at most 0.06% rms
(`results/plots/uij.svg`), so no uij are given.

## Dynamics

### Candidates

| | file (ENDF/B-VIII.0) | phonondb mp-2542 | Materials Project mp-2542 |
| --- | --- | --- | --- |
| mean energy Be, O (meV) | 84.0, 69.0 | 84.8, 68.9 | 84.6, 68.7 |
| msd at 293 K, Be, O (Aa^2) | 0.00413, 0.00311 | 0.00414, 0.00321 | 0.00420, 0.00325 |
| msd at 20 K, Be, O (Aa^2) | 0.00315, 0.00218 | 0.00313, 0.00220 | 0.00315, 0.00220 |
| Cv / Cp - 1 at 20, 30, 40, 50 K | -13.2%, -7.8%, -2.4%, -0.7% | +3.2%, +8.9%, +12.6%, +11.6% | +14.8%, +17.1%, +17.9%, +14.9% |
| Cv / Cp - 1 at 60, 80, 100 K | +1.9%, +4.6%, +5.1% | +11.8%, +10.7%, +8.5% | +13.9%, +11.8%, +9.2% |
| Cv / Cp - 1 at 200, 298.15 K | +2.8%, +0.6% | +1.7%, -0.2% | +2.1%, +0.1% |
| S(298.15 K) / measured - 1 | +2.6% | +2.4% | +2.9% |
| Debye temperature from Cv at 20, 30, 40 K | 1289, 1279, 1253 K | 1217, 1210, 1194 K | 1174, 1181, 1176 K |
| branches / neutron data - 1 (mean per branch) | none | -6.3% to -3.3%, LA [0001] +4.0% | -9.6% to -2.3%, LA [0001] +0.8% |
| Ueq / gamma-ray (Downs) - 1, Be, O | -5.3%, -4.7% | -5.1%, -1.9% | -3.9%, -0.5% |
| total xs / Fermi - 1 above 30 meV | -1.4%, 0.0% | -1.4%, 0.0% | -1.4%, 0.0% |

The msd are those of NCrystal from the curves (dense q mesh). phonopy's
own msd on its coarser mesh (35x35x19) are 1.5 to 2% lower (phonondb Be
0.00408, O 0.00315).

phonondb has no imaginary modes. Its zone-centre energies against the
measured ones: E2 low 40.1 meV (neutron 40.9(0.75), Raman 42.2: -2.0% and
-4.9%), E2 high 86.8 (84.8(1.2): +2.3%), E1 TO 91.1 (89.9: +1.4%), E1 LO
134.3 (135.8: -1.0%), A1 LO 132.8 (134.5: -1.3%). The Materials Project,
with its Born charges: E2 low 40.0, E2 high 87.0 (+2.6%), E1 TO 90.5
(+0.7%), E1 LO 134.1 (-1.2%), A1 LO 132.6 (-1.4%). The
settings of both calculations differ from that of the file (phonondb: c
reversed, the Materials Project: origin shifted), matched with
`phonons.match_setting`.

Sound velocities (wave vector 0.02 1/Aa) against those of the elastic
constants of Bentle and the density of the file (3.008 g/cm3):

| wave | elastic constants (km/s) | phonondb | Materials Project |
| --- | --- | --- | --- |
| LA [001] (C33) | 12.81 | -1.7% | -7.5% |
| TA [001] (C44) | 7.13 | -5.7% | -13.9% |
| LA [100] (C11) | 12.50 | -3.3% | -3.0% |
| TA [100] pol. [010] (C66) | 7.09 | -0.1% | -2.3% |
| TA [100] pol. [001] (C44) | 7.13 | -6.0% | -11.2% |

The two C44 waves of phonondb differ (6.73 and 6.70 km/s), and the second
changes from 6.0 to 6.7 km/s between 0.005 and 0.04 1/Aa (LA [100] from
12.5 to 11.9 km/s): the calculation is not reliable very close to Gamma
along a. The branches measured by Ostheller et al. are the better test.
The mean sound velocity of the elastic constants, 8059 m/s, gives a Debye
temperature of 1260 K at 0 K, which agrees with the 1269 K of the
extrapolation of Furukawa and Reilly.

### Against the measurements

- Heat capacity from 15 to 373 K (`results/plots/lowt.svg`, Furukawa and
  Reilly, Table 2): the file is 13.2% below the measured Cp at 20 K, 7.8%
  at 30 K, within 2.4% at 40 and 50 K, then 1.9 to 5.1% above it from 60
  to 100 K and 2.8% at 200 K. Its VDOS (both elements) is 3 to 11% below
  the Debye law of the elastic constants from 5 to 17 meV and above it
  from 20 meV on, and 35% above it at 1 meV (the first point of the Be
  curve). That of phonondb is 8 to 19% above it from 1 to 20 meV, that
  of the Materials Project 17 to 43%. The
  measured Cp gives Debye temperatures of 1229, 1245 and 1243 K at 20, 30
  and 40 K, the file 1289, 1279 and 1253 K, phonondb 1217, 1210 and 1194
  K. The measured values at 20 and 30 K have only one or two digits
  (rounding 12% and 4%) and rest on the extrapolation, so the deficit of
  the file there is less certain than the excess of phonondb (9 to 13%
  from 30 to 80 K) and of the Materials Project (12 to 18%), which have
  too soft acoustic branches.
- Heat capacity above 100 K (`results/plots/thermo.svg`, NIST-JANAF): above
  300 K the measured Cp exceeds Cv as expected. Cp - Cv at 298.15 K is at
  most 0.096 J/(K mol) (0.4%), from T V beta^2 K with the mean expansion of
  the cells of Hazen and Finger from 293 to 543 K (alpha_a 2.8e-6, alpha_c
  6.9e-6 1/K, an upper bound at 298 K) and the Reuss bulk modulus of the
  elastic constants of Bentle (249 GPa). So the Cv of the file at 298.15 K
  (+0.6% above Cp) is at least 1% too high. phonondb (-0.2%) is compatible
  there.
- Entropy: all three are 2.4 to 2.9% above S(298.15 K) = 13.77(21)
  J/(K mol) (Furukawa and Reilly, NIST-JANAF), 1.6 to 1.9 times its
  stated uncertainty.
- Displacements (`results/plots/msd.svg`): the gamma-ray refinement of
  Downs et al. (high order data, GSF-HO) gives at room temperature
  0.00437(9) (Be) and 0.00327(7) Aa^2 (O): the file is 5.3% and 4.7%
  below, phonondb 5.1% and 1.9%, the Materials Project 3.9% and 0.5%.
  Their neutron refinement of the same crystal (0.00693(33) and
  0.00740(48) Aa^2) is strongly affected by extinction (goodness of fit
  3.9). The earlier neutron values as given by them: Pryor and
  Sabine 1964 (powder) 0.00443(76) and 0.00342(63) Aa^2, within their
  uncertainties of all candidates, and Sabine and Hogg 1969 0.00342(101)
  and 0.00671(114) Aa^2. The room temperature X-ray Ueq of Hazen and
  Finger scatter from 0.00562 to 0.00777 (Be) and 0.00326 to 0.00429 Aa^2
  (O) between crystals, and all candidates are 25 to 47% (Be) and 0 to 28%
  (O) below them. From 543 to 1183 K (one crystal) the file is 3 to 15%
  below the measured Be and 5 to 14% above the measured O, and the slopes
  of straight lines through the measured values, 9.5e-6 (Be) and 7.1e-6
  Aa^2/K (O), compare with 9.0e-6 and 7.6e-6 for the file, 9.1e-6 and
  8.0e-6 for phonondb. Static offsets of the X-ray values cancel in the
  slopes, which are set by the low energy phonons.
- Phonon dispersion (`results/plots/dispersion.svg`, Ostheller et al.):
  at their first points the acoustic branches have the slopes of the
  elastic constants within 2.2% (TA along [01-10] +2.2%, LA along
  [01-10] +1.7%, TA along [0001] +0.2%), and the LA branch along [0001]
  (with the corrected |q|) 4.5% below. Mean deviations of phonondb from
  the measured branches: TA [01-10] -4.5%, LA [01-10] -4.0%, low optical
  branch [01-10] -5.2%, TA [0001] -6.3%, TO [0001] -3.3%, LA [0001] +4.0%
  (largest +9.2% at A). The Materials Project: -5.8%, -4.2%, -5.2%,
  -9.6%, -2.3% and +0.8%. The intercept of the low optical branches,
  40.9(0.75) meV, is that of the TO branch along [0001] at Gamma.
- Total cross sections (`results/plots/xs.svg`): above 30 meV the file is
  -1.4% (velocity selector, 13 points) and 0.0% (crystal spectrometer, 11
  points) from Fermi et al. In the Bragg region the measured edges are
  smoothed by the resolution (mean -9.3% over 30 points from 3 to 30 meV,
  not a test of the file). Below the Bragg cut-off (3.7 meV) the 4 points
  give 1.2 to 1.7 b/atom against 0.25 b/atom calculated, which the
  candidates cannot explain (inelastic scattering, incoherent scattering
  and absorption): probably small-angle scattering by the microcrystalline
  powder or the resolution. All candidates give the same cross sections
  within 0.1%.
- Element data: NCrystal's free cross sections of Be (6.170 b) and O
  (3.745 b) agree with Harvey et al. 1982 (sintered Be, 37 points 1 to
  9.7 eV, mean -0.3%) and Melkonian 1949 (O2 gas, 18 points above 1 eV,
  mean -0.6%).

### Choice

Keep the curves of the file. It is the closest to the heat capacity from
30 to 100 K (phonondb is closer only at 20 K, where the measured value
has one digit, and at 200 and 298 K by about 1%), its O msd rises with
temperature closest to the X-ray data, and all candidates give the same
cross sections within 0.1%. phonondb and the Materials Project have too
soft acoustic branches (2 to 10% below the neutron data, Cv 9 to 13% and
12 to 18% too high from 30 to 80 K). The file is also used widely as the ENDF/B-VIII.0
evaluation. Its known defects (heat capacity 13% low at 20 K and 5% high
at 100 K, displacements 5% below the gamma-ray values at room
temperature) are stated in the summary and on the validation page. An
empirical correction of its curves is not proposed: the deviations
change sign near 50 K, and their effect on the msd at 293 K is about 1%.

## Validation

`results/datalib/` (for ncrystal-datalib), written for the proposed file:

- total cross sections: Fermi et al. 1947 (EXFOR 11248002, 11248003).
- heat capacity and entropy: Furukawa and Reilly 1968 (Table 2, 15 to
  373.15 K) and NIST-JANAF Be-044 from 100 to 2300 K (shown as
  calculated).
- msd of Be and of O: Hazen and Finger from 543 to 1183 K and the
  gamma-ray refinement of Downs et al. at room temperature, with the room
  temperature crystals of Hazen and Finger, the neutron refinement of
  Downs et al. and the earlier neutron refinements as extra.
- phonon spectrum: no measured data (reason given).
- dispersion: branches measured by Ostheller et al. (Table I, LA along
  [0001] with the corrected |q|), zone-centre energies of Loh as quoted
  there, sound velocities of Bentle, branches of phonondb (shown) and of
  the Materials Project (extra).
- extra data files: phonondb and Materials Project curves.

## Open issues

- The proposed header (open.json).
- Papers wanted: Begum et al. 1962, Zhezherun et al. 1963, Bosak et al.
  2008 (open.json).

## References

- Brown, D. A. et al., Nucl. Data Sheets 148 (2018) 1,
  doi 10.1016/j.nds.2018.02.001
- Hawari, A. I., final report DOE/SF/22514, NCSU (2008),
  doi 10.2172/934786
- Hazen, R. M. and Finger, L. W., J. Appl. Phys. 59 (1986) 3728,
  doi 10.1063/1.336756
- Downs, J. W., Ross, F. K. and Gibbs, G. V., Acta Cryst. B 41 (1985) 425,
  doi 10.1107/S0108768185002403
- Furukawa, G. T. and Reilly, M. L., NBS Report 9905 (1968) 28,
  doi 10.6028/nbs.rpt.9905
- NIST-JANAF Thermochemical Tables, Be-044, doi 10.18434/T42S31
- Ostheller, G. L., Schmunk, R. E. and Kearney, R. J., report IN-1129
  (1968), doi 10.2172/4508063
- Bentle, G. G., J. Am. Ceram. Soc. 49 (1966) 125,
  doi 10.1111/j.1151-2916.1966.tb15389.x
- Fermi, E., Sturm, W. J. and Sachs, R. G., Phys. Rev. 71 (1947) 589,
  doi 10.1103/PhysRev.71.589
- Togo, A. and Tanaka, I., Scr. Mater. 108 (2015) 1-5,
  doi 10.1016/j.scriptamat.2015.07.021
- Togo, A., J. Phys. Soc. Jpn. 92 (2023) 012001, doi 10.7566/JPSJ.92.012001
- Jain, A. et al., APL Mater. 1 (2013) 011002, doi 10.1063/1.4812323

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
  Furukawa and Reilly (1968) within its uncertainty. The file is 12.7%
  below it at 20 K, within 2.3% at 40 and 50 K and 5.2% above it at 100 K.
  phonondb is 3.4% above it at 20 K and 9 to 13% above it from 30 to 80 K,
  the Materials Project (with its Born charges) 15.0% at 20 K and 12 to
  18% from 30 to 80 K. The branches of phonondb are 3 to 6% below
  those measured by neutron scattering (Ostheller et al. 1968) on average,
  and its transverse sound velocities 6 to 10% below those measured by
  inelastic X-ray scattering (Bosak et al. 2008), those of the Materials
  Project 12 to 15%. The VDOS of the file is 0 to 7% above the Debye law
  of the elastic constants of Bosak et al. from 5 to 15 meV, as it should
  be, those of phonondb and the Materials Project 24 to 46%.
- Measured total cross sections: Fermi, Sturm and Sachs (1947, EXFOR
  11248002 and 11248003, BeO powder at room temperature): above 30 meV the
  file is within 1.4% of them. Maxwell averages on sintered BeO at 290 to
  1500 K (Zhezherun et al. 1963): the file is -2.6 to +2.4% from them
  (stated error 1 to 2%, grain size effects 5.6% at 290 K). Cold neutrons
  at 100 to 1000 K (Begum et al. 1962): only a Debye temperature of the
  slope against T^(7/2) is given, see Dynamics. All candidates give the
  same cross sections there (within 0.005 barn per BeO, 1% above 300 K),
  so these data cannot choose between them.
- Displacements at room temperature from gamma-ray diffraction (Downs,
  Ross and Gibbs 1985): the file is 5.3% (Be) and 4.7% (O) below them.
- Upstream data problems found: the |q| column of the LA branch along
  [0001] in Table I of Ostheller et al. uses the qmax of [01-10] (see
  Sources), 6 of the 8 COD entries of Hazen and Finger with uij break
  U12 = U11/2 (see Structure), eq. (1) of Begum et al. lacks a factor 3
  zeta(7/2), and the note of Table 2 of Zhezherun et al. gives the wrong
  neutron temperature for one column (see Sources).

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
- Sound velocities and elastic constants: Bosak et al., Phys. Rev. B 77
  (2008) 224303, doi 10.1103/PhysRevB.77.224303 (not open, values
  transcribed from Tables II and III, input/bosak2008_table2.csv and
  bosak2008_table3.csv): inelastic X-ray scattering on a flux grown single
  crystal at room temperature. Measured velocities with 1% uncertainty:
  LA [110] 12.31, LA [001] 12.76, TA [100] polarised along [001] 7.19,
  TA polarised along [1-20] in the basal plane 7.85 km/s (and two quasi
  modes along [203], not used), giving C11 = 454(10), C12 = 85(16),
  C13 = 77(5), C33 = 488(10), C44 = 155(3), C66 = 185(4) GPa and B =
  208(9) GPa. Their C66 is 22% above the (C11 - C12)/2 = 151 GPa of
  Bentle, their B close to the 212(3) GPa of X-ray compressibility (their
  Table III) and below the 249 GPa of Bentle. Their measured dispersion is
  only in Figs. 4 and 5 (not digitised: the text says the INS branches of
  Ostheller et al. coincide closely with theirs at low energy, and the
  acoustic slopes are in Table II), the calculated rows of their tables
  are not used.
- Cold neutron cross sections: Begum, Madhav Rao and Umakantha, J. Phys.
  Chem. Solids 23 (1962) 1747, doi 10.1016/0022-3697(62)90213-5 (not open,
  Table 1 and text values transcribed, input/begum1962_table1.csv and
  begum1962_text.csv): total cross section of a sintered BeO brick for
  filtered neutrons of mean wavelength 5.55(15) Aa from 100 to 1000 K,
  only in their Fig. 1 (not digitised). A straight line against T^(7/2)
  has the intercept 0.221(6) barn per BeO (absorption 0.03, small angle
  scattering 0.19) and the slope of a Debye temperature of 1220(15) K by
  their eq. (1), the incoherent one phonon absorption of a Debye solid at
  low temperature, (s/m) Gamma(7/2) t^(7/2) / x. That limit is 3
  zeta(7/2) = 3.38 times larger (derived here, and the Debye model of
  NCrystal tends to it), and with eq. (1) as printed, 1220 K would give
  only a third of the rise of the cross section drawn as curve A in their
  Fig. 1. So the factor is taken as missing from the print, and the
  measured slope is 3 zeta(7/2) Gamma(7/2) (s/m) (k/E)^(1/2) / (1220 K)^3
  = 1.22(4)e-9 barn K^-3.5. Their (s/m) of BeO, 1.093 barn, is 0.9% below
  the sum s1/m1 + s2/m2 = 1.103 barn of their eq. (5) with the values of
  their Table 1 (0.3% in the Debye temperature).
- Maxwell averaged cross sections: Zhezherun, Sadikov and Chernyshov,
  Soviet Atomic Energy 13 (1963) 852, doi 10.1007/BF01488911 (translated
  from Atomnaya Energiya 13 (1962) 250, not open, Tables 1 and 2
  transcribed, input/zhezherun1963_table1.csv and zhezherun1963_table2.csv):
  total cross section of sintered BeO (density 2.80 to 2.85 g/cm3)
  measured against energy and averaged over Maxwell spectra. Table 1: means at 290,
  800, 1300 and 1500 K (neutron temperature T + 100 K) of the extruded
  sample with grains mostly 10 to 20 um, 9.56, 10.09, 10.42 and 10.32
  barn per BeO, stated error 1 to 2%. Table 2: at 290 K the mean falls
  from 9.97 to 9.44 barn as the mean grain size grows from 8 to 29 um
  (extinction). Energy dependent cross sections only in Figs. 3 to 7 (not
  digitised). Their means of 1/sigma exceed their means of sigma at 800
  K and above, so they are not inverse means with the same weights, and
  are not used. The note of Table 2 puts the means of 1/sigma at a neutron
  temperature of 390 K, but its last column is their exact inverse and
  equals the 290 K value of Table 1 (8.53 barn), so they are at 290 K. The
  text calls the extruded sample 3 and the cold pressed sample 4, the
  captions of Figs. 5 and 6 call them samples 1 and 2.
- Total cross sections: EXFOR has only Fermi, Sturm and Sachs (Phys. Rev.
  71 (1947) 589), 11248002 (velocity selector, 45 points, 2.7 to 200 meV)
  and 11248003 (crystal spectrometer, 12 points, 28 to 501 meV), BeO
  powder at room temperature. A search of the EXFOR index for BeO, Be-O
  compounds and BERYLLIUM OXIDE found nothing else at thermal energies
  (Walton et al. 1960 mention BeO but compiled other samples, 12593003 is
  one Be point from BeO). Element checks: Harvey et al. 1982 (13733002,
  sintered Be, 1 to 9.7 eV) and Melkonian 1949 (11150005, O2 gas).
- Not found: measured inelastic spectra or a phonon density of states of
  BeO. Also closed, calculations only: Al-Qasir et al. 2015, Zergoug et
  al. 2026, IRMA 2026.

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
| Cv / Cp - 1 at 20, 30, 40, 50 K | -12.7%, -7.5%, -2.3%, -0.6% | +3.4%, +9.0%, +12.6%, +11.6% | +15.0%, +17.2%, +17.9%, +14.9% |
| Cv / Cp - 1 at 60, 80, 100 K | +2.0%, +4.6%, +5.2% | +11.8%, +10.7%, +8.5% | +14.0%, +11.8%, +9.2% |
| Cv / Cp - 1 at 200, 298.15 K | +2.8%, +0.6% | +1.7%, -0.2% | +2.1%, +0.1% |
| S(298.15 K) / measured - 1 | +2.6% | +2.4% | +2.9% |
| Debye temperature from Cv at 20, 30, 40 K | 1287, 1278, 1252 K | 1216, 1210, 1194 K | 1174, 1181, 1176 K |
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

Sound velocities (wave vector 0.02 1/Aa) against those measured by
inelastic X-ray scattering (Bosak et al. 2008, Table II, 1% uncertainty)
and those of the elastic constants of Bentle with the density of the file
(3.008 g/cm3):

| wave | Bosak et al. (km/s) | Bentle | phonondb | Materials Project |
| --- | --- | --- | --- | --- |
| LA [001] (C33) | 12.76(13) | +0.4% | -1.3% | -7.1% |
| TA [001] (C44) | 7.19(7) | -0.8% | -6.4% | -14.6% |
| LA [100] (C11) | 12.31(12) | +1.5% | -1.8% | -1.6% |
| TA [100] pol. [010] (C66) | 7.85(8) | -9.7% | -9.8% | -11.8% |
| TA [100] pol. [001] (C44) | 7.19(7) | -0.8% | -6.8% | -11.9% |

The velocities of Table II and those of the constants of Table III of
Bosak et al. with the density of the file agree within 0.3%. Against
Bentle, phonondb was within 0.1% for C66 and 1.7 to 6.0% below for the
others: the measured C66 of Bosak et al. removes that agreement. The two
C44 waves of phonondb differ (6.73 and 6.70 km/s), and the second
changes from 6.0 to 6.7 km/s between 0.005 and 0.04 1/Aa (LA [100] from
12.5 to 11.9 km/s): the calculation is not reliable very close to Gamma
along a, so the branches measured by Ostheller et al. are tested as well.
The mean sound velocity of the elastic constants of Bosak et al., 8391
m/s, gives a Debye temperature of 1312 K at 0 K, those of Bentle 8059 m/s
and 1260 K. The extrapolation of Furukawa and Reilly below 15 K has
1269 K.

### Against the measurements

- Heat capacity from 15 to 373 K (`results/plots/lowt.svg`, Furukawa and
  Reilly, Table 2): the file is 12.7% below the measured Cp at 20 K, 7.5%
  at 30 K, within 2.3% at 40 and 50 K, then 2.0 to 5.2% above it from 60
  to 100 K and 2.8% at 200 K.
- Sound velocity limit: at low energy a VDOS cannot fall below the Debye
  law of the measured elastic constants. Against that of Bosak et al.
  (1312 K) the VDOS of the file (both elements) is 0 to 7% above it from
  5 to 15 meV (Debye temperature of the mean ratio there 1295 K), 13 to
  18% above it from 2 to 4 meV and 53% at 1 meV (the first point of the Be
  curve). phonondb is 24 to 28% above it from 5 to 15 meV (1215 K), the
  Materials Project 33 to 46% (1173 K): their acoustic branches are too
  soft, as their sound velocities show. Against the Debye law of Bentle
  (1260 K) the file was 3 to 11% below it from 5 to 17 meV, which is
  not possible with those constants. With the constants of Bosak et al.
  that conflict is gone.
- Debye temperatures from the heat capacity: the
  measured Cp gives 1229, 1245 and 1243 K at 20, 30
  and 40 K, the file 1287, 1278 and 1252 K, phonondb 1216, 1210 and 1194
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
- Total cross sections at 290 to 1500 K (Zhezherun et al. 1963, Table
  1): means over a Maxwell spectrum with neutron temperature T + 100 K,
  in barn per BeO, of NCrystal's total cross section of each candidate
  weighted by the flux (E exp(-E/kTn)), and in brackets by the density
  (E^(1/2) exp(-E/kTn)), since the paper does not say which:

  | T (K) | measured | file | phonondb | Materials Project |
  | --- | --- | --- | --- | --- |
  | 290 | 9.56 | 9.789 (9.476) | 9.793 | 9.791 |
  | 800 | 10.09 | 10.056 (10.085) | 10.057 | 10.057 |
  | 1300 | 10.42 | 10.153 (10.297) | 10.155 | 10.154 |
  | 1500 | 10.32 | 10.178 (10.348) | 10.179 | 10.178 |

  The file is +2.4%, -0.3%, -2.6% and -1.4% from them (density weights:
  -0.9%, -0.1%, -1.2%, +0.3%), within or near the stated 1 to 2%, and the
  candidates differ by less than 0.05%. At 290 K the mean is 89% Bragg
  scattering (8.72 of 9.79 barn), so it depends on the microstructure:
  the samples of Table 2 range from 9.44 (mean grain 29 um) to 9.97
  barn (8 um), and the extruded sample was textured (the 110 edge
  differs by 20 to 25% with the beam along or across the extrusion, p.
  857). NCrystal (random powder, no extinction) gives 9.79 barn, within
  that range. The measured rise from 290 to 800, 1300 and 1500 K
  (+0.53, +0.86, +0.76 barn) is twice that of the candidates (+0.27,
  +0.37, +0.39), mostly because the extinction that lowers the measured
  value at 290 K matters less in the harder spectra, so the absolute
  values at 800 K and above are the cleaner test. The density 2.80 to
  2.85 g/cm3 (5 to 7% porosity) can add small angle scattering, which
  their check on powder found small above the last Bragg edge.
- Cold neutrons, 100 to 1000 K (Begum et al. 1962): the same straight line
  against T^(7/2) fitted to NCrystal's total cross section at 5.55 Aa from
  150 to 330 K (per BeO, with absorption, 0.024 barn) has the slope
  8.43e-10 (file), 8.38e-10 (phonondb) and 8.43e-10 barn K^-3.5
  (Materials Project), 31% below the measured 1.22(4)e-9, so Debye
  temperatures of 1380, 1383 and 1380 K by the same formula against
  1220(15) K. Over 100 to 325 K they are 1348 to 1352 K, over 150 to 360 K
  1424 to 1428 K: the calculated cross section does not follow T^(7/2)
  (down scattering at the lower temperatures, multiphonon terms at the
  higher). The same fit to NCrystal's Debye model of 1100, 1220 and
  1300 K gives 1303, 1390 and 1449 K, so the candidates have the slope of
  a Debye model of 1206 to 1210 K, close to the heat capacity values, but
  the measured slope needs a softer solid. Without the points of their
  Fig. 1 (not digitised) the measured cross sections cannot be compared
  directly, and the small angle scattering of their brick (0.19 barn) is
  a property of the sample. The candidates give the same cross section at
  5.55 Aa within 0.005 barn per BeO from 100 to 1000 K (0.043 to 0.045 at
  100 K, 0.483 to 0.487 at 300 K, 4.55 to 4.57 at 1000 K), so this
  measurement cannot choose between them.
- Element data: NCrystal's free cross sections of Be (6.170 b) and O
  (3.745 b) agree with Harvey et al. 1982 (sintered Be, 37 points 1 to
  9.7 eV, mean -0.3%) and Melkonian 1949 (O2 gas, 18 points above 1 eV,
  mean -0.6%).

### Choice

Keep the curves of the file. It is the closest to the heat capacity from
30 to 100 K (phonondb is closer only at 20 K, where the measured value
has one digit, and at 200 and 298 K by about 1%), it is the only one
whose low energy VDOS is close to the Debye law of the sound velocities
measured by Bosak et al. (0 to 7% above it from 5 to 15 meV, phonondb 24
to 28%, the Materials Project 33 to 46%), its O msd rises with
temperature closest to the X-ray data, and all candidates give the same
cross sections within 0.1% (within 0.005 barn per BeO at 5.55 Aa from 100
to 1000 K, and
within 0.05% in the Maxwell averages of Zhezherun et al.). phonondb and
the Materials Project have too soft acoustic branches (2 to 10% below the
neutron data, transverse sound velocities 6 to 10% and 12 to 15% below
those of Bosak et al., Cv 9 to 13% and 12 to 18% too high from 30 to 80
K). The file is also used widely as the ENDF/B-VIII.0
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
  there, sound velocities of Bentle and of Bosak et al. (inelastic X-ray
  scattering), branches of phonondb (shown) and of the Materials Project
  (extra).
- the Maxwell averages of Zhezherun et al. are compared in the comment of
  the total cross section plot (energy dependent values only in figures).
- extra data files: phonondb and Materials Project curves.

## Open issues

- The proposed header and the VDOS candidates (open.json).
- The cross sections of Begum et al. at 5.55 Aa (their Fig. 1) and of
  Zhezherun et al. against energy (Figs. 3 to 7) are only in figures. The
  points could be digitised to test the absolute inelastic cross section
  and its temperature dependence, but no choice between the candidates
  depends on them (they agree within 0.005 barn per BeO at 5.55 Aa).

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
- Bosak, A., Schmalzl, K., Krisch, M., van Beek, W. and Kolobanov, V.,
  Phys. Rev. B 77 (2008) 224303, doi 10.1103/PhysRevB.77.224303
- Begum, R. J., Madhav Rao, L. and Umakantha, N., J. Phys. Chem. Solids
  23 (1962) 1747, doi 10.1016/0022-3697(62)90213-5
- Zhezherun, I. F., Sadikov, I. P. and Chernyshov, A. A., Soviet Atomic
  Energy 13 (1963) 852, doi 10.1007/BF01488911
- Fermi, E., Sturm, W. J. and Sachs, R. G., Phys. Rev. 71 (1947) 589,
  doi 10.1103/PhysRev.71.589
- Togo, A. and Tanaka, I., Scr. Mater. 108 (2015) 1-5,
  doi 10.1016/j.scriptamat.2015.07.021
- Togo, A., J. Phys. Soc. Jpn. 92 (2023) 012001, doi 10.7566/JPSJ.92.012001
- Jain, A. et al., APL Mater. 1 (2013) 011002, doi 10.1063/1.4812323

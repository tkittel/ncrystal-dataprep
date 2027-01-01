# CaH2_sg62_CalciumHydride

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, so there is no quick fix.
- **Proposed, not applied** (`output/CaH2_sg62_CalciumHydride.ncmat`): the
  same structure with the representative positions of its CIF file, the
  anisotropic displacements (uij) measured in CaD2 by neutron powder
  diffraction at 298 K (Wu et al. 2007), VDOS curves calculated with
  phonopy from the force constants of the Materials Project for mp-23713
  (pheasy, with its Born charges), and a header following
  `docs/ncmat_style.md`. Its H curve has the upper band of H vibrations
  where the neutron spectrum of CaH2 at 20 K (Colognesi et al. 2007) has
  it, and its lower band 4.5 meV too high, against 6.6 meV (file) and 7.1
  meV (phonondb). The rise of the displacement of Ca from 9 to 298 K
  measured in CaD2 (Wu et al. 2007) is reproduced within about one
  standard error (+4.6%, 1.0 standard errors), while the curves of the
  file give +11.5% (2.6 standard errors). No candidate agrees with every
  measurement: all calculated H bands start 4.5 to 7.1 meV above the
  measured edge, and the measured rise of the D displacement is 17 to 23%
  above all of them. The validation page is written for the proposed file
  as the data file, with the phonondb curves as the alternative.
- The neutron spectra of Morris et al. 2004 at 295 and 10 K put the H
  bands at room temperature where Colognesi et al. find them at 20 K (70
  to 100 and 110 to 140 meV), and differ from 295 to 10 K by sharper
  peaks only. So the calculated bands need no softening for room
  temperature beyond what the 20 K spectrum shows. The centre of the
  upper band (125 to 130 meV) agrees with every candidate (126.0 to 128.5
  meV). The strongest peak of the lower band, just below 80 meV, is at its
  bottom, while every calculated H curve has its largest value near the
  top of that band (94.5 to 97.5 meV).
- Header problems of the file, to fix with any change of it: the phase
  range "from 0 to 1200K" (CaH2 transforms at 780C, about 1050 K, Peterson
  and Fattore 1961), a dead phonondb address, a third author (Kolesnikov)
  wrongly given for the OCLIMAX paper, a line of 81 characters, the name of
  a tool which no longer exists (ncrystal_onlinedb2ncmat), no journal in
  the reference of Lang et al. 2010, and Ca written at (0.23957, 3/4,
  0.89014) instead of the representative position (0.26043, 1/4, 0.39014)
  of the CIF file (same orbit 4c).

## Review of the existing file

Structure: COD 4103660 (Lang et al., J. Am. Chem. Soc. 132 (2010) 17523,
supporting information of a paper on Ca2LiC3H) is a single crystal X-ray
refinement of CaH2 at 150(2) K (Mo radiation, 198 reflections, R 0.021):
a 5.9696(12), b 3.6022(8), c 6.8336(14) Aa, V 146.95(5) Aa^3, density
1.903 g/cm3, Ca anisotropic, both H isotropic (Uiso 0.028(5) and 0.021(5)
Aa^2). The file has its cell, sites and density (1.9027 g/cm3), with Ca
at an equivalent of the CIF position, so its Bragg cross section is that
of the CIF within 0.06%. The cell is larger than that of CaD2 measured by
neutron powder diffraction at 298 K (Wu et al. 2007: 145.362(2) Aa^3,
Verbraeken et al. 2009: 145.21 Aa^3), which an isotope effect alone does
not explain (CaD2 at 9 K: 144.011(1) Aa^3), but it is a valid
measurement, so it is kept. The neutron D positions of COD 7200685
(Verbraeken et al. 2009) and COD 1527087 (Andresen et al. 1977) agree
with the H positions of the file (Ca-H distances 2.258 to 2.647 and 2.239
to 2.631 Aa against 2.269 to 2.654 Aa, Bragg cross sections within 2.3
and 2.7%, mostly from the smaller cells). COD 4030809 (Sichla and Jacobs
1996, single crystal X-ray of CaD2) has D positions far off (Ca-D 2.168
to 2.849 Aa, D-D 2.44 to 2.50 Aa against 2.63 to 2.70 Aa), as expected
for X-ray positions of D next to Ca, and is not listed as compatible. mp-23713 (PBE, V 142.60 Aa^3, 3.0%
below the measured cell) is cited and compatible.

Phase range: the file says "from 0 to 1200K". Peterson and Fattore, J.
Phys. Chem. 65 (1961) 2062, found by thermal analysis that CaH2 transforms
at 780C (1053 K) to another phase, so the orthorhombic phase exists up to
about 1050 K.

Dynamics: the VDOS curves were calculated by K. Ramic with phonopy and
OCLIMAX from the force constants of phonondb mp-23713 (PBEsol). They agree
with the phonondb entry in the NIMS repository without its non-analytic
term (no LO-TO splitting): the same peaks, about 0.4 meV lower (half the
0.75 meV grid step), with more weight of Ca below 20 meV (37.2% against
33.2% above the start of the grid). The grid starts at 9.0 meV (Ca) and
9.75 meV (H). Mean squared displacements at 293.15 K: Ca 0.00871, H
0.02511 Aa^2. One H curve serves both H sites.

No uij: the sites are 4c (site symmetry .m.), anisotropic by every
measurement and calculation (see Structure).

## Sources

- Lang et al. 2010, COD 4103660: structure of the file (X-ray, 150 K).
- Wu, Zhou, Udovic, Rush and Yildirim, J. Alloys Compd. 436 (2007) 51
  (NIST version openly available in the UNT web archive of the NIST
  Center for Neutron Research): neutron powder diffraction of CaD2 at 9
  and 298 K (BT-1, R2F 0.032 and 0.030), cells, positions, Uiso and
  anisotropic U of all sites with esd (Tables 1 and 2), and neutron
  vibrational spectra of CaH2 and CaD2 at 8 K (filter analyser, figures
  only).
- Colognesi, Barrera, Ramirez-Cuesta and Zoppi, J. Alloys Compd. 427
  (2007) 18 (open copy in CONICET Digital): neutron spectrum of CaH2 at
  20 K (TOSCA, energy resolution 1.5 to 3%), figures only. The text gives
  the H bands as 71 to 101 and 111 to 141 meV. Fig. 3a was digitised by a
  script (`scripts/fetch.py`, not by eye) from 50 to 150 meV: the curve
  has error bars and a nearly vertical edge at 72 meV, so the generic
  tracer of `ncdataprep.digitise` was replaced by a local one that
  accepts taller dark runs and closes the gaps between the error bars.
  The trace follows the curve to about one pixel (0.3 meV), checked by an
  overlay on the figure. Below 72 meV the spectrum has features of a
  Ca(OH)2 contamination (their Fig. 4).
- Verbraeken, Suard and Irvine, J. Mater. Chem. 19 (2009) 2766, COD
  7200685: neutron powder diffraction of CaD2 at 298 K (D1A), with a CaO
  secondary phase and refined D occupancies (D2 0.926(10)), anisotropic U
  of all sites.
- Andresen, Maeland and Slotfeldt-Ellingsen, J. Solid State Chem. 20 (1977)
  93, COD 1527087: neutron powder diffraction of CaD2, positions only (the
  displacements of the paper are constrained, so not used).
- Sichla and Jacobs, Eur. J. Solid State Inorg. Chem. 33 (1996) 453, COD
  4030809: X-ray, CaD2 at 293 K.
- Morris, Ross, Ivanov, Weaver and Serot, J. Alloys Compd. 363 (2004) 85,
  doi 10.1016/S0925-8388(03)00631-5 (not open, values of the text
  transcribed, input/morris2004_text.csv): neutron spectra of CaH2 (about
  95% pure, Ca(OH)2 the main impurity, about 1.7 g) at 295 and 10 K with
  the IN1 Be filter spectrometer (ILL, 15 to 200 meV), spectra only in
  Figs. 1 to 3 (not digitised). The text gives acoustic modes at or below
  about 20 meV and one at about 25 meV, an O-H libration of Ca(OH)2 at
  about 40 meV, a first optic band at 70 to 100 meV with its strongest
  sub-peak just below 80 meV, a second at 110 to 140 meV with its centre
  at about 125 to 130 meV (each split into three peaks), and optic modes
  tailing off at about 200 meV. From 295 to 10 K the optic peaks only
  sharpen (thermal broadening). The abstract gives the temperature as 20
  C, the text as 295 K. The resolution is not stated.
- Maeland, J. Chem. Phys. 52 (1970) 3952: cold neutron spectra of CaH2,
  optical bands peaking at 690 and 1010 cm-1 (85.5 and 125.2 meV), poorly
  resolved.
- phonondb mp-23713 (PBEsol, phonopy 2.17.1, with Born charges and
  dielectric tensor, supercell 2x3x2, cell 5.7594, 3.5093, 6.6438 Aa,
  134.28 Aa^3, 8.6% below the measured cell).
- Materials Project mp-23713 force constants (VASP, fitted with pheasy,
  cell 5.8128, 3.5339, 6.6861 Aa, 137.34 Aa^3, 6.5% below the measured
  cell), with the Born charges and dielectric tensor of the same
  calculation (`input/mp-23713_born.json`, applied by
  `phonons.load_mp`). They change the curves little: msd at 293.15 K Ca
  +0.6%, H +0.1%, the edges of the H bands 0.1 (lower) and 0.3 meV
  (upper) lower.
- Heat capacity: none found. NIST-JANAF has no table of CaH2, Wagman et
  al. 1982 (NBS tables) give only S(298.15 K) = 42 J/(K mol) with an
  uncertainty of 8 to 80 J/(K mol), which decides nothing (harmonic
  entropies of the candidates 34.3 to 35.4 J/(K mol)).
- EXFOR (searched with `ncdataprep exfor`): no cross sections of CaH2 or
  CaD2 (CAH2, CA-H2, CALCIUM.?HYDRIDE, CAD2, CA-D2, CALCIUM.?DEUTERIDE in
  any process, 20-CA-CMP, whose only hit is concrete, and 1-H-CMP with
  CA).
- ENDF/B-VIII.1 (Laramee and Hawari) has thermal scattering laws of CaH2
  from an independent DFT calculation: not compared here.

## Structure

Kept: Lang et al. 2010 (COD 4103660), as in the file, with the
representative positions of the CIF file in the proposed file. The uij are those of Wu et al.
2007 at 298 K (CaD2, neutron, two temperatures with consistent results),
with H for D, transformed to the setting of the file: (1/2-x, y, 1/2-z)
takes their Ca and D1 to Ca and H2 of the file (U13 unchanged), and D2,
after the operation (x+1/2, y, 1/2-z) of the space group, to H1 (U13
changes sign). The labels of the file follow the CIF: H1 has five Ca
neighbours (D2 of Wu et al., the lower H band), H2 four (D1, the upper
band). Checks (`scripts/plots.py`): the structure factors of the file
agree with an independent sum over its sites to 2e-13 (3.5 with U13 of
the other sign), and the sites of the file taken to the setting of Wu et
al., with the uij as published (U13 of D1 with the sign of the file, see
below), give the structure factors of the file to 1e-13.

uij in the setting of the file (U11, U22, U33, U13 in Aa^2, U12 = U23 =
0), Ueq and anisotropy (largest minus smallest principal value over their
mean):

| Source | Site | U11 | U22 | U33 | U13 | Ueq | Anisotropy |
|---|---|---|---|---|---|---|---|
| Wu 2007, CaD2, 298 K | Ca | 0.00955 | 0.00816 | 0.01015 | -0.00115 | 0.00929 | 0.31 |
| Wu 2007, CaD2, 298 K | H1 (D2) | 0.02426 | 0.02400 | 0.02444 | 0.00297 | 0.02423 | 0.25 |
| Wu 2007, CaD2, 298 K | H2 (D1) | 0.01919 | 0.01948 | 0.01759 | -0.00070 | 0.01875 | 0.11 |
| Wu 2007, CaD2, 9 K | Ca | 0.00426 | 0.00268 | 0.00397 | -0.00123 | 0.00364 | 0.74 |
| Wu 2007, CaD2, 9 K | H1 (D2) | 0.01687 | 0.01763 | 0.01646 | 0.00265 | 0.01699 | 0.31 |
| Wu 2007, CaD2, 9 K | H2 (D1) | 0.01389 | 0.01215 | 0.01224 | 0.00161 | 0.01276 | 0.28 |
| Verbraeken 2009, CaD2, 298 K | Ca | 0.0058 | 0.0089 | 0.0065 | -0.0013 | 0.00707 | 0.58 |
| Verbraeken 2009, CaD2, 298 K | H1 (D2) | 0.0136 | 0.0226 | 0.0142 | 0.0023 | 0.01680 | 0.66 |
| Verbraeken 2009, CaD2, 298 K | H2 (D1) | 0.0189 | 0.0136 | 0.0116 | 0.0013 | 0.01470 | 0.53 |
| Lang 2010, CaH2, 150 K | Ca | 0.0053 | 0.0058 | 0.0063 | -0.00025 | 0.00580 | 0.19 |
| Materials Project, D masses, 298 K | Ca | 0.00823 | 0.00785 | 0.00840 | -0.00041 | 0.00816 | 0.11 |
| Materials Project, D masses, 298 K | H1 | 0.02148 | 0.02359 | 0.02348 | 0.00133 | 0.02285 | 0.15 |
| Materials Project, D masses, 298 K | H2 | 0.01976 | 0.01691 | 0.01601 | 0.00070 | 0.01756 | 0.23 |
| phonondb, D masses, 298 K | Ca | 0.00783 | 0.00743 | 0.00803 | -0.00035 | 0.00776 | 0.11 |
| phonondb, D masses, 298 K | H1 | 0.02037 | 0.02210 | 0.02255 | 0.00099 | 0.02167 | 0.14 |
| phonondb, D masses, 298 K | H2 | 0.01927 | 0.01638 | 0.01548 | 0.00069 | 0.01704 | 0.24 |

The esd of Wu et al. are 0.0004 to 0.0006 Aa^2 (Uii) and 0.0003 to
0.0004 Aa^2 (U13), so their anisotropies are significant (U13 of D2 at
298 K is 7 esd). U13 of D1 is printed +0.161(30) at 9 K but -0.070(38) at
298 K (1.8 esd from zero). Verbraeken et al. at 298 K (+0.0013(6) in the
setting of the file) and both calculations give it positive, as at 9 K,
so the proposed file takes the value at 298 K with the positive sign
(0.0007 Aa^2 for H2). The table above gives it as printed. The printed
Uiso differ from the mean of their Uii by up to 0.00043 Aa^2 (D2 at 9 K,
about 2 esd). Only the values at 298 K are used for the uij, and the
Uiso for the msd. The two neutron refinements at 298 K disagree beyond
their esd: Verbraeken et al. give much more anisotropic sites (with U22
largest for Ca and H1, where Wu et al. have it smallest or equal), and a
Ueq of Ca 22% below that of Wu et al. Their refinement has a CaO
secondary phase and refined occupancies, so the values of Wu et al. are
used. The calculations agree with Wu et al. on the signs of U13 of Ca and
H1 and on U22 being the smallest of Ca, and at 9 K on the shape of H2
(U11 largest), but give H1 a smaller U11 and H2 a smaller U22 at 298 K.
At 9 K the measured Ca has 0.0011 Aa^2 more than the calculations, mostly
in U11 and U33: a static or systematic part. The uij change the coherent
elastic cross section of the proposed file by only 0.08% rms (0.27% at
most) at 293.15 K and 0.06% rms at 20 K, against the same file without
uij (the anisotropies are moderate, and H scatters mostly incoherently).

![Structures](results/plots/structures.svg)

## Dynamics

Candidates (all from phonopy on a mesh, output of `scripts/phonons.py`):
the curves of the file (phonondb 2018 without the non-analytic term,
through OCLIMAX), phonondb mp-23713 with its Born charges (and without,
which agrees with the file), and the force constants of the Materials
Project for mp-23713 (proposed). Each was also run with the mass of D for
H for the comparison with the measurements of CaD2 (VDOS curves in
`output/vdos_*_D.txt`). Per-axis VDOS curves of the principal axes of the
uij of each site of phonopy are in `output/vdos_*.txt`.

![VDOS curves](results/plots/vdos.svg)

| | Ca msd 293.15 K | H msd 293.15 K | Ca mean energy | H mean energy |
|---|---|---|---|---|
| file (NCrystal 4.4.6) | 0.00871 | 0.02511 | 23.57 meV | 109.18 meV |
| Materials Project, with LO-TO (proposed) | 0.00830 | 0.02512 | 23.67 meV | 106.73 meV |
| phonondb, with LO-TO | 0.00790 | 0.02421 | 24.36 meV | 109.76 meV |

### Neutron spectrum of H

The H curves broadened by 2% of the energy (the resolution of TOSCA),
plus a fitted linear background, against the spectrum of Colognesi et al.
2007 from 62 to 146 meV (at the low momentum transfer of TOSCA the
one-phonon spectrum of H follows its VDOS, Ca adds less than 0.1%):

![Neutron spectrum](results/plots/spectrum.svg)

| | rise of the lower band (half height) | fall of the upper band | best energy scale | rms deviation (scale 1) |
|---|---|---|---|---|
| measured (Colognesi 2007) | 72.14 meV | 138.66 meV | | |
| file (NCrystal 4.4.6) | 78.78 (+6.64) | 140.73 (+2.07) | 0.978 | 0.380 |
| Materials Project, with LO-TO (proposed) | 76.60 (+4.46) | 137.43 (-1.23) | 0.998 | 0.318 |
| phonondb, with LO-TO | 79.24 (+7.10) | 140.08 (+1.42) | 0.974 | 0.398 |

The upper band (H2, four Ca neighbours) of the Materials Project curves
has the measured edge and peaks (116, 129 and 135 meV against about 117,
129.5 and 136 meV measured), while phonondb and the file put its edge 1.4
and 2.1 meV higher. The lower band (H1, five Ca neighbours) starts too high in every
calculation, by 4.5 to 7.1 meV, and the strong measured peak at 74.6 meV
at its bottom is not reproduced. Wu et al. 2007 found their own PBE
calculation (lowest H modes at Gamma at 71.5 meV, made at its relaxed
cell) to reproduce their spectrum of CaH2, and Colognesi et al. shifted
their ABINIT (GGA) energies by 3.5 meV to match theirs. The calculations
of phonondb (134.3 Aa^3) and of the Materials Project (137.3 Aa^3) are
made at cells 8.6 and 6.5% below the measured one, which raises the H
energies, phonondb more.

Against the band energies given in the text of Morris et al. 2004 (295
K), from the H curves without broadening (half-height edges of each band,
energy of its largest value, centroid of the upper band from 105 to 155
meV):

| | lower band (meV) | largest | upper band (meV) | centroid |
|---|---|---|---|---|
| measured (Morris 2004, 295 K) | 70 to 100 | just below 80 | 110 to 140 | 125 to 130 |
| file (NCrystal 4.4.6) | 80.2 to 98.2 | 96.7 | 116.2 to 139.5 | 128.5 |
| Materials Project, with LO-TO (proposed) | 77.5 to 95.5 | 94.5 | 115.0 to 136.0 | 126.0 |
| phonondb, with LO-TO | 80.5 to 98.0 | 97.5 | 117.5 to 139.0 | 128.5 |

The text gives ranges, not edges at a defined height, so only offsets of
several meV are meaningful: the lower band starts 7.5 to 10.5 meV above
70 meV in every curve, as against the 20 K spectrum, and the upper band
agrees. The strongest measured peak of the lower band lies at its bottom
(just below 80 meV at 295 K, 74.6 meV at 20 K), while every calculated H
curve has its largest value near the top of the band (94.5 to 97.5 meV),
so the calculations put too few H modes at the bottom of the lower band.
Morris et al. see the same band ranges at 295 K as Colognesi et al. at 20
K (71 to 101 and 111 to 141 meV in their text), and no shift from 295 to
10 K, only sharper peaks. So the lower band edge is low at all
temperatures and does not call for a softening of the curves for room
temperature. The acoustic features at or below about 20 and at about 25
meV match the Ca peaks of all curves (16.0 to 19.0 and 22.0 to 24.5
meV).

### Displacements

![msd](results/plots/msd.svg)

Wu et al. 2007 (CaD2, Uiso): Ca 0.00344(15) at 9 K and 0.00904(20) Aa^2 at
298 K, D1 0.01293(18) and 0.01871(23), D2 0.01656(19) and 0.02400(24)
Aa^2. At 9 K the motion is mostly zero-point motion, and the measured Ca
is 0.0009 Aa^2 above every calculation: a static or systematic part,
which the rise from 9 to 298 K is free of. The mass of D for H changes
the msd of Ca by less than 0.5% (phonopy).

| Rise from 9 to 298 K (CaD2) | Ca | D (mean of D1, D2) |
|---|---|---|
| measured (Wu 2007) | 0.00560(25) | 0.00661(21) |
| Materials Project, with LO-TO (proposed) | 0.00586 (+4.6%) | 0.00547 (-17.2%) |
| phonondb, with LO-TO | 0.00552 (-1.4%) | 0.00507 (-23.4%) |
| file (Ca by the ratio CaD2/CaH2 of phonondb) | 0.00624 (+11.5%) | |

The rise of Ca favours phonondb and the Materials Project over the curves
of the file (2.6 esd too large: too much Ca weight at low energy). The
rise of D is larger than any harmonic calculation gives, which points to
anharmonic softening of the H vibrations (and thermal expansion: the
measured cell grows by 0.9% from 9 to 298 K), as the low lower H band
edge does at 20 K. Morris et al. 2004 see no shift of the H bands from 10
to 295 K, only broader peaks, so any such softening is not a shift of the
bands by more than the few meV their text resolves. At 9 K the calculated D msd, 0.01498 (Materials
Project) and 0.01454 Aa^2 (phonondb), bracket the measured mean, 0.01474
Aa^2 (per site the Materials Project is +0.8% and +2.2%, phonondb -1.5%
and -1.4%, esd 1.4 and 1.1%).

CaH2 at 150 K (Lang et al., X-ray): Ueq of Ca 0.0058(2) Aa^2, against
0.00471 (Materials Project), 0.00450 (phonondb) and 0.00492 Aa^2 (file),
and mean Uiso of H 0.0245 Aa^2 (X-ray, 0.005 esd per site), against
0.02230, 0.02160 and 0.02211 Aa^2. Uncorrected static parts raise
measured values, so these do not decide.

Both H sites share one VDOS, while their displacements differ: Uiso of
D2 (H1) is 28% above that of D1 (H2) at 298 K (Wu et al.), and phonopy
gives Ueq of 0.02786 and 0.02187 Aa^2 at 293 K for H1 and H2 of CaH2
(Materials Project). NCrystal scales both uij shapes to the one msd of H.

Heat capacity: no measurement found (see Sources). The harmonic Cv of the
candidates can not be checked.

## Validation

No measured total cross sections (see Sources). The proposed file against
the file of NCrystal 4.4.6: total cross section -0.15% on average (-1.7%
to +1.0%) at 293.15 K and -0.32% (-1.9% to +1.1%) at 20 K, from 0.3 to 8
Aa, Bragg edges unchanged:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file as the data file: the phonon
spectra with the neutron spectrum of H of Colognesi et al. 2007, the msd
of Ca (Wu et al. 2007 at 9 and 298 K, Verbraeken et al. 2009, Lang et al.
2010) and of H (Lang et al. 2010, with the comparison with D in the
comment, as data of D can not be shown against curves of H), the uij of
Ca (Wu et al. 2007, Lang et al. 2010, Verbraeken et al. 2009 on request),
the summary of `results/summary.md`, and the alternative with the
phonondb curves (`CaH2_sg62_CalciumHydride_phonondb.ncmat`, on request).
The uij of H are not plotted: the only measured ones are of D. The file of
NCrystal 4.4.6 is not shipped.

## Open issues

- The VDOS: keep the curves of the file, or take those from the force
  constants of the Materials Project (proposed), with the uij of Wu et al.
  2007 and the header fixed. No candidate agrees with every measurement:
  the lower H band starts 4.5 meV too high, and the rise of the D
  displacement is 17% too small (anharmonic softening). A calculation at
  the measured cell would be the next candidate (no DFT was run here).
- The spectra of Morris et al. 2004 are only in figures. Their text gives
  no shift of the H bands from 10 to 295 K, so no softening for room
  temperature is proposed. Digitising their Fig. 2 would not change the
  choice.
- The header problems listed in the Summary, if the VDOS is kept.

## References

- D. A. Lang, J. V. Zaikina, D. D. Lovingood, T. E. Gedris and S. E.
  Latturner, J. Am. Chem. Soc. 132 (2010) 17523,
  https://doi.org/10.1021/ja107436n, COD 4103660.
- H. Wu, W. Zhou, T. J. Udovic, J. J. Rush and T. Yildirim, J. Alloys
  Compd. 436 (2007) 51, https://doi.org/10.1016/j.jallcom.2006.07.042
- D. Colognesi, G. Barrera, A. J. Ramirez-Cuesta and M. Zoppi, J. Alloys
  Compd. 427 (2007) 18, https://doi.org/10.1016/j.jallcom.2006.03.031
- M. C. Verbraeken, E. Suard and J. T. S. Irvine, J. Mater. Chem. 19
  (2009) 2766, https://doi.org/10.1039/b820173k, COD 7200685.
- A. F. Andresen, A. J. Maeland and D. Slotfeldt-Ellingsen, J. Solid State
  Chem. 20 (1977) 93, https://doi.org/10.1016/0022-4596(77)90055-X, COD
  1527087.
- C. Sichla and H. Jacobs, Eur. J. Solid State Inorg. Chem. 33 (1996) 453,
  COD 4030809.
- D. T. Peterson and V. G. Fattore, J. Phys. Chem. 65 (1961) 2062,
  https://doi.org/10.1021/j100828a034
- A. J. Maeland, J. Chem. Phys. 52 (1970) 3952,
  https://doi.org/10.1063/1.1673594
- D. D. Wagman et al., J. Phys. Chem. Ref. Data 11 (1982) suppl. 2.
- P. Morris, D. K. Ross, S. Ivanov, D. R. Weaver and O. Serot, J. Alloys
  Compd. 363 (2004) 85, https://doi.org/10.1016/S0925-8388(03)00631-5
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonopy, phonondb).
- phonondb mp-23713:
  https://mdr.nims.go.jp/datasets/90dc38af-e65c-4bf1-8988-9376513af1a6
- Materials Project mp-23713:
  https://www.materialsproject.org/materials/mp-23713

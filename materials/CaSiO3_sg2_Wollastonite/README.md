# CaSiO3_sg2_Wollastonite

## Summary

- **Dynamics proposed** (`output/CaSiO3_sg2_Wollastonite.ncmat`): VDOS
  curves of Ca, Si and O from the force constants of the Materials Project
  (mp-4429, wollastonite-1A, VASP and pheasy) with its Born effective
  charges, instead of one Debye model of 539K for all elements. The Debye
  model of NCrystal 4.4.6 gives an entropy 25% above the measured one at
  room temperature, a heat capacity 24% too high, and a msd of Ca 44%
  below the one measured in wollastonite-2M. The mp-4429 curves reproduce
  the measured entropy (Krupka et al. 1985, Robie and Hemingway 1995) to
  within 5.0% in phonon energy from 50 to 1300K, and Cv is within 1% of Cp
  from 250 to 380K. Their msd at 293K are 7 to 16% below the mean Ueq of
  wollastonite-1A from Willsboro (Ohashi 1984), 1 to 4% below and 20 to
  23% below the isotropic B of two other crystals of wollastonite-1A
  (Ohashi and Finger 1978), and 1 to 11% below the mean Ueq of
  wollastonite-2M (Hesse 1984).
- **No candidate passes the heat capacity check.** The mp-4429 curves are
  too soft at low energies: their Cv is above the measured Cp from 5 to
  about 250K (+1.5% at 200K, +4.4% at 100K, +8.2% at 50K, +28% on average
  from 15 to 30K, against uncertainties of 0.15% above 25K and 1% at
  15K), which a harmonic Cv can not be. The Debye model fails by more
  (+34% at 200K, +25% at 100K, -21% at 50K). The mp-4429 curves are
  proposed as the best candidate held: a decision for the maintainer.
- **uij added** for all 15 sites (anisotropy 0.14 to 1.31), shapes at
  293K from the same calculation (proposed file only).
- **Structure**: Ohashi 1984 (COD 9005777: cell and positions to 4-5
  decimals) instead of Ito et al. 1969 (COD 9012890, 3 decimals), in the
  same setting. Density from 2.9092 to 2.9155 g/cm3 (+0.2%), Bragg cross
  sections 1.3% different on average.
- `results/CaSiO3_sg2_Wollastonite.ncmat` holds this structure with the
  Debye model of NCrystal 4.4.6 (539K for all elements, isotropic, as
  there) until the maintainer decides on the VDOS curves.
- Header rewritten: phase name (wollastonite-1A) and range (0 to 1398K),
  structure source, sources of the dynamics with their checks and limits.

## Review of the existing file

The file had the structure of Ito, Sadanaga and Takeuchi 1969 (COD
9012890, Proc. Japan Acad. 45, 913), with the axes a and c swapped (a=7.07,
b=7.32, c=7.94 Aa, alpha=103.43, beta=95.37, gamma=90.03), and a single
Debye temperature of 539K for Ca, Si and O. The dynamics are clearly
wrong:

| | NCrystal 4.4.6 | proposed file | measured |
| --- | --- | --- | --- |
| entropy at 298.15K [J/(K mol CaSiO3)] | 102.1 | 84.1 | 81.69 (Krupka et al. 1985) |
| Cv / Cp at 298.15K | 1.24 | 1.00 | |
| msd at 293.15K, Ca / Si / O [Aa^2] | 0.0040 / 0.0057 / 0.0100 | 0.0071 / 0.0052 / 0.0093 | 0.0072 / 0.0058 / 0.0095 (Ueq, wollastonite-2M, Hesse 1984) |

The Debye temperature is from R. A. Robie, "Debye temperatures of
selected silicate minerals", U.S. Geological Survey Open-File Report
88-663 (1988), https://doi.org/10.3133/ofr88663 (the header of NCrystal
4.4.6 gives no number). There, 539K is fitted to the Cp of Krupka et al. 1985 below about
15K (T < theta_D/35, caption of Figure 1, p. 12, but Table 1 lists 528K): it describes only the
lowest acoustic modes. A Debye model of 539K ends at 46 meV, while the
phonons of wollastonite reach 135 meV (Si-O stretching), and it gives the
heavy Ca the smallest msd. It matches the entropy only near 100K.

## Sources

- COD 9005777: Y. Ohashi, "Polysynthetically-twinned structures of
  enstatite and wollastonite", Phys. Chem. Minerals 10 (1984) 217,
  https://doi.org/10.1007/BF00309314 (sample WO1T, no displacements in
  the entry). Used. Its Table 6 (p. 221), Beq and the three principal rms
  displacements of every site of WO1T (Willsboro, New York, the locality
  of the sample of Krupka et al. 1985) and of wollastonite-2M (Esashi
  mine), X-ray, room temperature, no orientations of the ellipsoids, is
  in `input/` (`scripts/fetch.py`, two independent transcriptions checked
  against the page). Used as a check of the uij. The printed Beq of OA3
  (0.59 Aa^2) and OB3 (0.70) of WO1T are swapped: their rms displacements
  give 0.70 and 0.59, all other sites agree within 0.02 Aa^2. That the
  Beq and not the rms are swapped follows from Ohashi and Finger 1978
  (OA3 0.68, OB3 0.56 Aa^2 in Mn-WO) and from the phonopy Ueq (OA3 above
  OB3). Kept as printed in `input/`, the Ueq here come from the rms.
- COD 9012890 (Ito et al. 1969, NCrystal 4.4.6), mp-4429 CIF: compared.
- Materials Project force constants of mp-4429 (VASP, pheasy, CC BY 4.0),
  at its relaxed cell (396.8 Aa^3, Ohashi 397.0 Aa^3), retrieved on
  2026-12-30, with the Born effective charges and the electronic
  dielectric tensor of the same phonon document (`mp-4429_born.json`,
  applied by `phonons.load_mp`). Mesh 11x11x11 (DOS on 25x25x23), no
  imaginary modes. The element curves use fewer q-points than the default
  of `phonons.analyse` (`dos_qmax=4e5`), which needs too much memory for
  30 atoms in P-1. The Materials Project recalculated the phonons: the
  force constants retrieved on 2026-12-13 (used without Born charges) had
  12 slightly imaginary modes (lowest -0.42 THz). See Dynamics for what
  each change does.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb has no entry for wollastonite-1A. Its entry mp-5733
  (wollastonite-2M, P2_1/c, PBEsol,
  https://mdr.nims.go.jp/datasets/11475495-e836-4aea-b16a-8d5295d27347)
  is compared: its curves are close to those of mp-4429, but it has many
  imaginary modes (840 on an 11x11x5 mesh, lowest -2.47 THz), which make
  its msd unreliable (O 0.0144 Aa^2).
- K. M. Krupka, R. A. Robie, B. S. Hemingway, D. M. Kerrick and J. Ito,
  "Low-temperature heat capacities and derived thermodynamic properties
  of anthophyllite, diopside, enstatite, bronzite, and wollastonite",
  Am. Mineral. 70 (1985) 249 (free at
  http://www.minsocam.org/ammin/AM70/AM70_249.pdf): Table 13 (p. 258),
  smoothed Cp and S of wollastonite (Willsboro, New York) from 5 to 380K
  (used from 20K), and Table 7 (p. 254), the 94 measured specific heats in
  J/(g K) from 6.3 to 386.2K (series 3 to 12, times 116.164 g/mol, not
  corrected for the impurities, which the smoothed values are by up to
  0.25%), both in `input/`. Cp of Table 13 at 110K is printed 37.60
  J/(K mol), while its neighbours, the entropy and the point of Table 7 at
  110.49K (36.85) imply about 36.7: a misprint (the row is not used). The
  point of Table 7 at 271.47K (0.7105 J/(g K)) is about 0.9% above the
  trend of its neighbours (as printed). The entropy of the measured points
  at 298.15K is 81.67 J/(K mol), against 81.69(12) stated.
- Y. Ohashi and L. W. Finger, "The role of octahedral cations in
  pyroxenoid crystal chemistry. I. Bustamite, wollastonite, and the
  pectolite-schizolite-serandite series", Am. Mineral. 63 (1978) 274 (free
  at http://www.minsocam.org/ammin/AM63/AM63_274.pdf): Table 5 (pp.
  278-279), positions and isotropic B of two natural crystals of
  wollastonite-1A by X-ray diffraction (Mo Ka, temperature not stated):
  Mn-WO (Broken Hill, octahedral Ca0.961Mn0.034Fe0.005) and Fe-WO (Scawt
  Hill, Ca0.949Mn0.005Fe0.036Mg0.010), in `input/`. The errors of B are
  printed once for all samples (0.01 to 0.03 Aa^2 for Ca, 0.04 to 0.07 for
  O). Used as a check of the msd.
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
  (1995), https://doi.org/10.3133/b2131, p. 342: Cp and S of wollastonite
  from 298.15 to 1400K (pseudowollastonite above 1398K), typed into
  `scripts/produce.py` (400 to 1400K). NIST-JANAF has no table of CaSiO3.
- COD 9011452: K.-F. Hesse, "Refinement of the crystal structure of
  wollastonite-2M (parawollastonite)", Z. Kristallogr. 168 (1984) 93:
  anisotropic displacements, typed into `scripts/plots.py`. The 2M and 1A
  polytypes have the same layers, stacked differently, so their
  displacements are comparable.
- EXFOR: searched for CaSiO3, wollastonite, calcium silicate, CaSi, and
  `20-CA-CMP`, `14-SI-CMP` targets and SILICATE: only concrete and SiC.
  No data.

## Structure

Ohashi 1984 with a and c swapped (a=7.0653, b=7.3202, c=7.9258 Aa,
alpha=103.426, beta=95.217, gamma=90.055), as Ito et al. in the file of
NCrystal 4.4.6 and as mp-4429. The relaxed positions of mp-4429 are within 0.06 Aa of
those of Ohashi (same origin). The positions of Ito et al. have a wider
spread of Si-O distances (1.583-1.692 Aa, Ohashi 1.578-1.664):

![Structures compared](results/plots/structures.svg)

| Structure | V [Aa^3] | density [g/cm3] | Bragg, mean diff. to proposed file |
| --- | --- | --- | --- |
| proposed file (Ohashi 1984, uij of mp-4429) | 396.96 | 2.9155 | |
| proposed file without uij | 396.96 | 2.9155 | 0.58% |
| structure of NCrystal 4.4.6 (Ito et al. 1969) | 397.82 | 2.9092 | 1.33% |
| mp-4429 (CIF of 2026-12-13) | 398.68 | 2.9029 | 0.74% |

**uij** from phonopy at 293K at the sites of Ohashi (labels of COD
9005777), msd per principal axis:

| Site | msd per axis [Aa^2] | Anisotropy |
| --- | --- | --- |
| CaM1 | 0.00540 0.00679 0.00874 | 0.48 |
| CaM2 | 0.00575 0.00704 0.00915 | 0.46 |
| CaM3 | 0.00567 0.00639 0.00655 | 0.14 |
| Si1 | 0.00422 0.00498 0.00578 | 0.31 |
| Si2 | 0.00405 0.00495 0.00610 | 0.41 |
| Si3 | 0.00415 0.00492 0.00565 | 0.31 |
| OA1 | 0.00534 0.00816 0.00980 | 0.58 |
| OA2 | 0.00559 0.00859 0.01040 | 0.59 |
| OA3 | 0.00528 0.00902 0.01041 | 0.62 |
| OB1 | 0.00548 0.00981 0.01663 | 1.05 |
| OB2 | 0.00526 0.00842 0.01991 | 1.31 |
| OB3 | 0.00458 0.00796 0.00858 | 0.57 |
| OC1 | 0.00405 0.01120 0.01591 | 1.14 |
| OC2 | 0.00459 0.00797 0.01494 | 1.13 |
| OC3 | 0.00459 0.00783 0.01474 | 1.12 |

`compare.check_uij` (structure factors against a sum over the 30 atoms,
spglib hall number 2, d>0.8 Aa, 1485 hkl) agrees to 2e-13. Negating the
off-diagonal uij of O gives deviations of 4.1.

## Dynamics

VDOS curves of mp-4429 (proposed file) and of phonondb for
wollastonite-2M, and the Debye model of NCrystal 4.4.6:

![VDOS](results/plots/vdos.svg)

Cv against the measured Cp, and the change of the phonon energies implied
by the measured entropy at each temperature (the factor by which all
phonon energies must be scaled for the harmonic entropy to match):

![Heat capacity and entropy](results/plots/thermo.svg)

| | 50K | 100K | 200K | 298.15K | 500K | 1000K | 1400K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| proposed file, Cv/Cp-1 | +0.082 | +0.044 | +0.015 | -0.002 | -0.018 | -0.044 | -0.066 |
| proposed file, energies from entropy | +5.0% | +3.8% | +3.4% | +2.8% | +1.7% | -0.5% | -2.4% |
| NCrystal 4.4.6, Cv/Cp-1 | -0.213 | +0.249 | +0.343 | +0.236 | +0.096 | -0.012 | -0.049 |
| NCrystal 4.4.6, energies from entropy | -10.5% | -0.3% | +14.5% | +21.9% | +27.7% | +29.0% | +27.4% |

The curves are about 3% too soft near room temperature (as usual for
these calculations), and Cv falls below Cp at high temperatures (Cp-Cv
and anharmonicity, no thermal expansion and bulk modulus were sourced to
separate them).

Against the 94 measured points of Krupka et al. 1985 (Table 7), mean
Cv/Cp-1 in each range (lowest to highest, number of points):

| K | proposed file | NCrystal 4.4.6 (Debye 539K) |
| --- | --- | --- |
| 5-15 | +39.2% (+1.2 to +133.7%, 10) | +5.3% (-22.3 to +78.0%, 10) |
| 15-30 | +28.1% (+18.0 to +38.3%, 8) | -20.2% (-32.9 to -3.9%, 8) |
| 30-60 | +9.8% (+6.9 to +15.4%, 9) | -23.8% (-33.7 to -12.8%, 9) |
| 60-100 | +5.5% (+4.6 to +6.7%, 8) | +8.5% (-8.2 to +22.5%, 8) |
| 100-200 | +2.9% (+1.6 to +4.4%, 20) | +34.2% (+25.2 to +36.8%, 20) |
| 200-300 | +0.5% (-0.9 to +1.5%, 21) | +28.6% (+23.6 to +34.3%, 21) |
| 300-390 | -0.6% (-1.0 to -0.2%, 18) | +19.8% (+16.0 to +23.1%, 18) |

The points below 9.5K scatter by up to 55% about the smoothed values (5%
uncertainty at 5K as stated). Cp/T^3 of the points from 9.6 to 15.1K
gives Debye temperatures of 508 to 548K (Robie 1988: 539K), the curves of
the proposed file have 486K at 0K (4 to 11% lower).

So the mp-4429 curves fail the rule that a harmonic Cv can not exceed the
measured Cp, from 5 to about 250K: by 1.5% at 200K, 4.4% at 100K and 8.2%
at 50K (smoothed values, uncertainty 0.15%), and by 28% on average from
15 to 30K (uncertainty about 1%). Cp-Cv can not explain an excess, so each
is a lower bound of the error. The softness is not limited to the
acoustic branches: Cv at 100K comes mostly from modes below about 35 meV
(4 kT), and the entropy implies phonon energies 3.4 to 5.0% higher from
50 to 200K. The Debye model of NCrystal 4.4.6 fails by more (Cv +25% at
100K, +34% at 200K). No other candidate is held: phonondb has no entry for
wollastonite-1A, and its entry for wollastonite-2M is unstable. The
mp-4429 curves are proposed as the best candidate, not as one that agrees
with the measurements (question in `open.json`).

Displacements of wollastonite-1A itself are measured on three crystals.
Ohashi 1984 (Table 6) refined anisotropic displacements of a crystal from
Willsboro, the locality of the calorimetry sample: mean Ueq of the sites
Ca 0.00783, Si 0.00623, O 0.01007 Aa^2, the proposed file 9.4%, 16.0% and
7.2% below, the file of NCrystal 4.4.6 49%, 9% and 0.5% below. Ohashi and
Finger 1978 (Table 5) refined isotropic B of two others, mean U =
B/(8 pi^2) of the sites (Aa^2):

| | Ca | Si | O |
| --- | --- | --- | --- |
| Mn-WO (Broken Hill) | 0.00718 | 0.00540 | 0.00971 |
| Fe-WO (Scawt Hill) | 0.00891 | 0.00671 | 0.01213 |
| proposed file at 293K | 0.0071 (-1.2%, -20.4%) | 0.0052 (-3.2%, -22.0%) | 0.0093 (-3.8%, -23.0%) |
| NCrystal 4.4.6 at 293K | 0.0040 (-44.3%, -55.1%) | 0.0057 (+5.6%, -15.0%) | 0.0100 (+3.1%, -17.5%) |

The two crystals differ by 24 to 25% for all elements, more than their
few % of Mn or Fe explain, so the spread is a measure of the accuracy of
such B. The proposed file agrees with Mn-WO within 4% and is 20 to 23%
below Fe-WO. Against the displacements measured by Hesse 1984 in
wollastonite-2M (mean Ueq of the sites) it is 1.4% below for Ca, 1.6% for
O and 10.5% for Si (the three Si sites of Hesse spread only from 0.0057
to 0.0060 Aa^2). So the proposed msd are at or below all X-ray values, by
up to 16% (Si against Ohashi 1984). A VDOS stiff enough to meet Cv <= Cp
would lower them further. The X-ray values scatter by up to 25% between
crystals, so this decides nothing:

![msd](results/plots/msd.svg)

Shapes. Principal msd (Aa^2) of the sites of WO1T of Ohashi 1984
(rms^2) against those of the proposed file at 293.15K (the phonopy uij scaled
to the msd of the element, as NCrystal does), anisotropy (largest less
smallest over mean):

| Site | Ohashi 1984 | anisotropy | proposed file | anisotropy | file/measured |
| --- | --- | --- | --- | --- | --- |
| CaM1 | 0.00449 0.00884 0.01061 | 0.77 | 0.00549 0.00688 0.00890 | 0.48 | 1.22 0.78 0.84 |
| CaM2 | 0.00423 0.00884 0.01166 | 0.90 | 0.00558 0.00681 0.00889 | 0.47 | 1.32 0.77 0.76 |
| CaM3 | 0.00410 0.00828 0.00941 | 0.73 | 0.00648 0.00730 0.00749 | 0.14 | 1.58 0.88 0.80 |
| Si1 | 0.00325 0.00757 0.00792 | 0.75 | 0.00442 0.00523 0.00604 | 0.31 | 1.36 0.69 0.76 |
| Si2 | 0.00302 0.00774 0.00792 | 0.79 | 0.00421 0.00516 0.00633 | 0.41 | 1.39 0.67 0.80 |
| Si3 | 0.00348 0.00672 0.00846 | 0.80 | 0.00443 0.00525 0.00602 | 0.30 | 1.27 0.78 0.71 |
| OA1 | 0.00723 0.01000 0.01124 | 0.42 | 0.00644 0.00980 0.01179 | 0.57 | 0.89 0.98 1.05 |
| OA2 | 0.00828 0.00980 0.01102 | 0.28 | 0.00638 0.00977 0.01187 | 0.59 | 0.77 1.00 1.08 |
| OA3 | 0.00689 0.00884 0.01082 | 0.44 | 0.00601 0.01020 0.01180 | 0.62 | 0.87 1.15 1.09 |
| OB1 | 0.00672 0.00980 0.01823 | 0.99 | 0.00481 0.00861 0.01459 | 1.05 | 0.72 0.88 0.80 |
| OB2 | 0.00723 0.00941 0.01960 | 1.02 | 0.00439 0.00702 0.01661 | 1.31 | 0.61 0.75 0.85 |
| OB3 | 0.00578 0.00757 0.00903 | 0.44 | 0.00606 0.01057 0.01138 | 0.57 | 1.05 1.40 1.26 |
| OC1 | 0.00410 0.01369 0.01932 | 1.23 | 0.00364 0.01004 0.01433 | 1.14 | 0.89 0.73 0.74 |
| OC2 | 0.00360 0.00865 0.01664 | 1.35 | 0.00467 0.00814 0.01521 | 1.13 | 1.30 0.94 0.91 |
| OC3 | 0.00410 0.00960 0.01464 | 1.12 | 0.00473 0.00810 0.01519 | 1.12 | 1.16 0.84 1.04 |

Per axis the file is within 28.5% (rms) of Ohashi for Ca, 29.7% for Si
and 19.5% for O. The oxygens agree in shape (OC most anisotropic, OB1 and
OB2 next, OA least), but Ohashi has Ca and Si twice as anisotropic
(0.73 to 0.90, file 0.14 to 0.48). This is not borne out by Hesse 1984
for wollastonite-2M (Ca 0.13 to 0.56, Si 0.25 to 0.38 from the uij of the
CIF), while the 2M crystal of Ohashi 1984 (same Table 6) has Ca 1.03 to
1.33 and Si 0.64 to 0.95, and non-positive definite ellipsoids for three
oxygens. So the large cation anisotropy is that of the refinements of
Ohashi (crystals with polysynthetic twinning), not of wollastonite. The
mean Ueq of his 2M crystal are 3.9% (Ca), 8.3% (Si) and 0.1% (O) above
those of Hesse. Without the orientations the measured shapes can not be
put in the file. Kept: the phonopy uij (question in `open.json`).

The force constants retrieved on 2026-12-30 and the Born charges both
stiffen the acoustic branches near Gamma, and leave the rest of the
spectrum unchanged. phonopy msd at 293K on 11x11x11 (Ca / Si / O, Aa^2):

| Force constants | Born charges | imaginary modes | msd |
| --- | --- | --- | --- |
| 2026-12-13 | no | 12 (to -0.42 THz) | 0.00761 / 0.00577 / 0.00993 |
| 2026-12-30 | no | 2 (to -0.14 THz) | 0.00721 / 0.00537 / 0.00948 |
| 2026-12-30 | yes (file) | 0 | 0.00683 / 0.00498 / 0.00908 |

Below 5 meV the VDOS holds 25 to 35% less weight than with the force
constants of 2026-12-13, which lowers the mean 1/E^2 by 11 to 18%. The
mean energies change by less than 0.2%, the entropy at 298.15K by less
than 0.1%. The LO-TO splitting raises the highest mode at Gamma from
131.2 meV to 137.0 meV (LO along c), the highest mode of the mesh from
136.4 to 137.0 meV.

## Validation

No measured cross sections exist in EXFOR. The file of NCrystal 4.4.6
and the proposed file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py` for the proposed file): plots of the heat capacity against Krupka et al. 1985
(to 400K, the measurements end at 380K), of the entropy against Krupka et
al. 1985 and Robie and Hemingway 1995 (to 1300K, below the transition to
pseudowollastonite), of the msd of each element against the mean Ueq of
wollastonite-2M of Hesse 1984 (room temperature), and of the phonon
spectra, and the summary of `results/summary.md`. The heat capacity plot
also has the measured points of Table 7 (extra), the msd plots the mean U
of the two wollastonite-1A crystals of Ohashi and Finger 1978 (Fe-WO
extra) and the mean Ueq of Ohashi 1984. The phonondb curves of
wollastonite-2M are not delivered (another polytype, many imaginary
modes).

## Open issues

- The mp-4429 curves (`output/`) or the Debye model of NCrystal 4.4.6
  (`results/`, with the structure of Ohashi 1984): for the maintainer.
  Neither meets Cv <= Cp (see Dynamics).
- Displacements of wollastonite-1A itself: isotropic X-ray B of two
  natural crystals (Ohashi and Finger 1978), which differ by 24 to 25%,
  and principal rms displacements of a third (Ohashi 1984, Table 6). The
  msd of the proposed file are 7 to 16% below those of Ohashi 1984 (Si
  most), and its Ca and Si are about half as anisotropic, which the 2M
  refinements of Hesse 1984 do not support (see Dynamics). Keep the
  phonopy shapes: question in `open.json`.
- The curves are too soft at low energies (Cv above Cp from 5 to about
  250K, Debye temperature 486K at 0K against 508 to 548K of Cp/T^3).
  Elastic constants or an inelastic spectrum of wollastonite would test
  this (no measured phonon spectrum was found).

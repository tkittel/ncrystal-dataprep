# Cu2O_sg224_Cuprite

## Summary

- **Files**: `results/Cu2O_sg224_Cuprite.ncmat` keeps the VDOS curves of
  NCrystal 4.4.6, with the uij of Cu added and a header that states their
  faults. The proposed file is `output/Cu2O_sg224_Cuprite.ncmat` (the
  validation page is written for it).
- **No candidate agrees with all measurements** (docs/process.md, step 5).
  The proposed curves are the best of those tried, not a match within the
  uncertainties: their harmonic Cv is above the measured Cp by up to 5.3%
  from 19 to 43K (where Cp - Cv is below 0.1%), and their msd are 28% (Cu)
  and 25% (O) above the measured ones at 295K and 16% and 11% at 100K.
- **Proposed dynamics**: VDOS curves from the force constants of the
  Materials Project (mp-361, VASP and pheasy, with the Born charges and
  dielectric tensor of the same calculation) with the phonon energies
  below 20 meV scaled up by 15.5% (tapering to no change at 40 meV),
  fitted to the entropy at 298.15K of NIST-JANAF Cu-019, an evaluation.
  Fitted to the entropy measured by Hu and Johnston 1951 instead (1.6%
  higher), the factor is 1.119, and the msd rise to +36% and +32%. The
  curves of NCrystal 4.4.6 (phonondb of 2018 with OCLIMAX) give msd 1.76
  (Cu) and 1.89 (O) times the displacements measured by Kirfel and
  Eichhorn 1990 at 295K, and an entropy 7% too high at room temperature.
  The scaling is an empirical correction of the calculation: a decision
  for the maintainer. The unscaled curves are kept in
  `output/Cu2O_sg224_Cuprite_unscaled.ncmat` for comparison.
- **Heat capacity measured from 15 to 300K** (Hu and Johnston 1951, 59
  points, not used in the fit): Cv of the proposed curves is -2.7%,
  +4.5%, +2.1% and -0.7% from Cp on average from 14 to 20, 20 to 30, 30
  to 50 and 50 to 100K, those of NCrystal 4.4.6 and the unscaled curves
  30 to 42% above Cp from 15 to 30K.
- **Measured elastic constants** (Hallberg and Hanson 1970): C44 is 12.1
  GPa at 20C (10.9 GPa at 4K) against 2.7 GPa of the Materials Project
  (2.4 GPa phonondb), so its transverse acoustic modes are too soft, and
  the scaling leaves the slope of these branches near Gamma about half of
  the measured one. The measured INS densities of states are only figures
  and were not digitised (see Sources).
- **Phonon dispersion measured at room temperature** (Beg and Shapiro
  1976, 131 energies used): the acoustic branches are 1.5% low on average
  with the scaling (rms 0.73 meV), 14.7% low without it (1.36 meV), the
  optic branches from 10 to 16 meV 5.5% and 17.5% low (1.14 and 2.40 meV).
  But the scaling lifts the optic branches rising from Gamma15 at 18 meV
  by 2 meV, to 1.1 meV above the measured ones on average (unscaled 1.0
  meV below, rms 3.2 and 3.0 meV).
- **uij added** for Cu (U12=U13=U23<0: smaller displacements along the
  O-Cu-O axis [111]), shape from the same calculation, which agrees with
  the measured shape (anisotropy 0.13 in both). O is isotropic.
- Structure unchanged (Kirfel and Eichhorn 1990, a=4.2685 Aa).
- `results/` against NCrystal 4.4.6: uij of Cu added, header rewritten
  (with the faults of the VDOS curves), phase range 0 to 1517K, data lines
  of the curves rewritten by NCMATComposer (same values).
- Header of the proposed file: C44 measured at 20C (Hallberg and Hanson
  1970, [5], not the 4K value quoted by Gupta et al. 2014), the room
  temperature dispersion (Beg and Shapiro 1976, [7]), phase range 0 to
  1517K (melting point in NIST-JANAF, NCrystal 4.4.6 has 1500K), COD
  9005769 added to the compatible structures, dynamics sources and
  checks, references (the dead phonondb address and the OCLIMAX citation,
  with a wrong author list, belong to the curves of NCrystal 4.4.6).

## Review of the existing file

The VDOS curves came from phonondb (2018 version, mp-361) through
OCLIMAX (K. Ramic). Their dynamics are clearly wrong:

| | NCrystal 4.4.6 | MP, unscaled | proposed | measured or evaluated |
| --- | --- | --- | --- | --- |
| msd at 295K, Cu [Aa^2] | 0.0335 | 0.0324 | 0.0244 | 0.0190 (Ueq, Kirfel and Eichhorn 1990, JOIN) |
| msd at 295K, O [Aa^2] | 0.0356 | 0.0306 | 0.0235 | 0.0188 |
| msd at 100K, Cu [Aa^2] | 0.01187 | 0.01149 | 0.00877 | 0.00757 (Kirfel and Eichhorn 1990, RSH) |
| msd at 100K, O [Aa^2] | 0.01330 | 0.01162 | 0.00919 | 0.00827 |
| S(100K) - S(JANAF) [J/(K mol)] | +6.77 | +6.46 | +0.86 | (37.09, NIST-JANAF) |
| S(298.15K) - S(JANAF) [J/(K mol)] | +6.54 | +6.50 | -0.00 | (92.36) |
| S(500K) - S(JANAF) [J/(K mol)] | +5.63 | +5.73 | -0.88 | (127.00) |

All calculations (NCrystal 4.4.6, phonondb at NIMS, Materials Project)
have nearly the same entropy, 9 to 20% too low phonon energies from 100
to 500K, and msd far above the measured ones. Their high energy (O) modes
agree with each other.

Phase range: NIST-JANAF has the melting point of Cu2O at 1516.7K, the
file of NCrystal 4.4.6 has 1500K.

Compatible structures: COD 9005769 (Hafner and Nagel 1983, a=4.2696 Aa)
agrees within 0.30% in Bragg cross section (added). The other listed
entries are kept: COD 1000063 (Neuburger 1930, a=4.252, 1.9%), COD 1010941
(a=4.26) and 1010963 (a=4.258) (cells from the COD search, not fetched),
and mp-361 (relaxed CIF, a=4.2467, 2.3%).

## Sources

- COD 9007497: A. Kirfel and K. Eichhorn, Acta Cryst. A46 (1990) 271,
  https://doi.org/10.1107/S0108767389012596: structure and anisotropic
  displacements. COD holds their refinement JOIN (synchrotron and Mo tube
  data on one crystal at 295K, Table 2) of Table 4 (p. 278): U11=0.01900(4)
  and U12=-0.00084(1) for Cu, Uiso=0.01880(7) Aa^2 for O (synchrotron data
  alone, CULH: 0.01917, -0.00083, 0.01879). Table 4 also has their
  refinement RSH of the Mo tube data of Restori and Schwarzenbach at 100K:
  U11=0.00757(1), U12=-0.00031(2) for Cu, Uiso=0.00827(8) Aa^2 for O, used
  as a second temperature. The publication uses origin choice 2 of Pn-3m
  (Cu at 0,0,0, Table 1), COD and the data file choice 1 (the uij are the
  same).
- W. Schafer and A. Kirfel, Appl. Phys. A 74 (2002) S1010,
  https://doi.org/10.1007/s003390201601: neutron powder diffraction from
  15 to 537K. The volume expansion is negative below 225K, down to -8e-6
  per K near 100K (p. S1011, printed "-8 x 10^6"), so Cp - Cv = T V
  beta^2 K_T is below 0.1% of Cp up to 100K (K_T = 106 GPa from Hallberg
  and Hanson). Their isotropic displacements from 15 to 530K are only in
  a figure (Fig. 4), and not used.
- COD 9005769 (Hafner and Nagel 1983), 1000063 (Neuburger 1930), mp-361:
  compared.
- Materials Project force constants of mp-361 (VASP, pheasy, CC BY 4.0),
  at its relaxed cell a=4.231 Aa, with the Born charges and dielectric
  tensor of the same calculation (`input/mp-361_born.json`): VDOS and uij
  used.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb mp-361 (A. Togo, PBEsol, CC BY 4.0, a=4.213 Aa):
  https://mdr.nims.go.jp/datasets/68971256-6919-4e62-96cd-8c806ce3f528,
  compared. Its uij are nearly isotropic (U12=+0.0002, anisotropy 0.016).
- NIST-JANAF table Cu-019 (Cu2O, crystal): entropy and Cp.
- J.-H. Hu and H. L. Johnston, J. Am. Chem. Soc. 73 (1951) 4550: Table I
  (59 measured points from 14.72 to 299.64K, Cp in cal/(K mol Cu2O)) and
  Table II (smoothed Cp, S, H and F, S(298.16K) = 22.44(7) cal/(K mol), of
  which 0.41 extrapolated below 16K), p. 4551, in `input/hu1951_table*.csv`,
  written by `scripts/fetch.py`. Sample: 112.282 g of precipitated powder,
  99.80% Cu2O. The paper states no calorie: the defined calorie of 4.1840 J
  is used (4.1833 international J would change the values by 0.02%). No
  uncertainty of Cp is printed. They found no transition from 14 to 303K.
- M. M. Beg and S. M. Shapiro, Phys. Rev. B 13 (1976) 1728,
  https://doi.org/10.1103/PhysRevB.13.1728: phonon energies by inelastic
  neutron scattering on a single crystal at 20C along [00z], [zz0] and
  [zzz] (Table I, pp. 1730-1731, 135 rows with errors, in
  `input/beg1976_tableI.csv`), and elastic constants at 20C from their
  acoustic slopes (Table III, p. 1733, C11 126.1(1.2), C12 108.6(11.4),
  C44 13.6(4) GPa, in `input/beg1976_tableIII.csv`), both written by
  `scripts/fetch.py`. Misprint in Table I: the rows of [00z]TA at zeta
  0.20, 0.340, 0.475 and 0.50 repeat those of [00z]LA (8.5 to 13.3 meV),
  while their C44 gives 2.9 meV at zeta 0.20. Only the first TA row (zeta
  0.136, 2.0 meV) is used. [zzz]TA is labelled "from Gamma25", but the
  acoustic modes come from Gamma15 (label only). [zzz]LA at zeta 0.235
  and 0.274 has the same values and errors as the optic branch from
  Gamma25 there (both kept, possibly one scan at a crossing). They find
  the energies above about 25 meV near the zone boundaries uncertain
  (higher order contamination, p. 1731).
- J. Hallberg and R. C. Hanson, phys. stat. sol. 42 (1970) 305,
  https://doi.org/10.1002/pssb.19700420131: elastic constants by
  ultrasonic pulse echo from 20C down to 4K (Table 1, p. 308): C11, C12,
  C44 of 116.5, 100.3, 12.14 GPa at 20C and 121.1, 105.4, 10.93 GPa at
  -269C, Debye temperature of the low temperature constants 181K (p.
  308). Error about 4% in C11 and C12 and 2% in C44. The values quoted
  by Gupta et al. 2014 (121, 105, 10.9 GPa) are the low temperature ones,
  those quoted by Beg and Shapiro (116.5, 100, 12.1 GPa) the 20C ones.
  Both shear constants rise with temperature.
- M. K. Gupta et al., J. Appl. Phys. 115 (2014) 093507,
  https://doi.org/10.1063/1.4867437 (arXiv:1311.4701),
  and C. N. Saunders et al., Phys. Rev. B 105 (2022) 174308 (accepted
  manuscript at OSTI 1873803): measured and calculated phonons of Cu2O.
  The lowest modes soften under pressure (negative Grueneisen parameters
  below 6.5 meV, and down to -4 at X), and are strongly anharmonic: the
  whole lowest TA branch shifts up in energy from 10 to 300K (Saunders
  et al.). Gupta et al. quote the low temperature elastic constants of
  Hallberg and Hanson in their Table I, with their own PBE values at
  a=4.31 Aa (127.2, 105.4, 6.3 GPa). The measured
  densities of states are only given as figures (Gupta Fig. 2, Saunders
  Fig. 3a). They were not digitised: `fetch.digitised` follows black
  curves in JPEG images, while the curves of Saunders et al. are coloured
  in other images, and those of Gupta et al. overlap at low resolution.
- EXFOR: searched for Cu2O, cuprite, cuprous oxide, copper oxide, CuO,
  and `29-CU-CMP` (only YBCO) and `8-O-CMP` targets with Cu. No thermal
  data.

## Structure

Unchanged: Pn-3m (origin choice 1), O at (0,0,0), Cu at (1/4,1/4,1/4),
a=4.2685 Aa. Bragg cross sections at 293.15K of the structures compared
(the file of NCrystal 4.4.6 differs only by its dynamics: its larger msd
lowers the Bragg peaks at short wavelengths, by 11% on average):

![Structures compared](results/plots/structures.svg)

**uij of Cu** (site 4b, -3m): U11=U22=U33=0.03216, U12=U13=U23=-0.001411
Aa^2 (Materials Project, 293K): msd 0.0293 along [111] and 0.0336
perpendicular (anisotropy 0.13). Kirfel and Eichhorn: 0.0173 and 0.0198
(0.13). phonondb has nearly isotropic Cu (anisotropy 0.016, opposite
sign), so it is not used. The uij change the Bragg cross section by 0.24%
on average. With those of Kirfel and Eichhorn instead it differs by less
than 0.01%.
`compare.check_uij` (spglib hall number 521, d>0.5 Aa, 808 hkl) agrees to
1e-14, negating the off-diagonal uij gives deviations of 0.7.

## Dynamics

The calculations are at cells 0.9% (Materials Project) and 1.3%
(phonondb, PBEsol) smaller than the measured one. The modes of Cu2O below
6.5 meV soften under pressure (see Sources), so the low energy phonons of
the calculations are probably too soft: the smaller the cell, the larger
the msd (Phonopy at 293K: phonondb 0.0378, MP 0.0322, measured 0.019
Aa^2 for Cu). The high energy modes (O, 65 to 85 meV) are much less
affected.

**Grid start.** The curves of the Materials Project start at 1 meV
(`curves` in `scripts/produce.py`), with E^2 below as NCrystal extends
them. Modes below 2 meV carry about a third of the msd at 293K (33% for
Cu and 37% for O in the curves of `output/vdos_mp.txt`), and lie above
the E^2 law (the transverse acoustic velocity rises away from Gamma):
starting at 2 meV, the unscaled file had msd 0.0298 (Cu) and
0.0284 (O) at 293K, 7% and 6% below the 0.0322 and 0.0302 Aa^2 Phonopy
gives for the same force constants. Starting at 1 meV they are 0.0322
and 0.0304, within 1%. At 0.5 meV the smearing of the curves (0.25 meV)
adds 5 to 6%. The smearing and the 2 meV default start of
`phonons.ncmat_vdos` are shared code, and other materials with soft
acoustic modes may lose msd the same way.

**Born charges** (`fetch.mp_born`, applied by `phonons.load_mp`) raise the
msd of Phonopy (29^3 mesh, 293K) by 8% (Cu) and 9% (O), mostly through a
softer transverse acoustic branch off the symmetry lines. Whether the
dipole sum of Phonopy suits the force constants of pheasy (full or short
range) is not settled.

The measured elastic constants show the soft modes. From the acoustic
slopes near Gamma (`elastic_check` in `scripts/plots.py`):

| GPa | C11 | C12 | C44 | C'=(C11-C12)/2 |
| --- | --- | --- | --- | --- |
| measured (Hallberg and Hanson 1970, pulse echo, 20C) | 116.5 | 100.3 | 12.1 | 8.1 |
| measured (Hallberg and Hanson 1970, pulse echo, 4K) | 121.1 | 105.4 | 10.9 | 7.9 |
| measured (Beg and Shapiro 1976, neutron, 20C) | 126.1 | 108.6 | 13.6 | 8.8 |
| Materials Project (a=4.231 Aa) | 140.9 | 127.2 | 2.7 | 6.9 |
| phonondb (a=4.213 Aa) | 150.5 | 142.2 | 2.4 | 4.1 |
| Gupta et al. 2014, PBE (a=4.31 Aa) | 127.2 | 105.4 | 6.3 | 10.9 |

C44 sets the slope of the transverse acoustic branches along [100]. It is
4 to 6 times too small in both calculations, whichever measurement, which
puts too many modes at low energy. The calculation of Gupta et al. at a
larger cell is closer, as expected from the negative Grueneisen
parameters.

A uniform scaling of all energies cannot fix both: fitted to the entropy
of NIST-JANAF at 298.15K (factor 1.114), it still leaves msd 1.37 (Cu)
and 1.32 (O) times the measured ones at 295K, moves the O modes 11% up,
and makes Cv 5.2% too low at room temperature. Scaling only the energies
below 20 meV (factor 1.155, tapering linearly to 1 at 40 meV, in the
sparsely populated region between the Cu and O bands) fits that entropy
at 298.15K, and then also matches the entropy at 100 and 500K (within
2.2% in phonon energy). The result hardly depends on the taper: 15 to 30
meV and 25 to 50 meV give the same msd within 2% (`taper_check` in
`scripts/plots.py`).

**Fit target.** NIST-JANAF is an evaluation, a guide but no replacement
for the measurements (docs/process.md). The factor fitted to other
targets (`target_check` in `scripts/plots.py`, msd against Kirfel and
Eichhorn 1990, Cv/Cp - 1 at the 59 points of Hu and Johnston 1951, S
against theirs at 298.16K):

| target | factor | msd 295K Cu, O | msd 100K Cu, O | Cv/Cp - 1 | S(298.15K) |
| --- | --- | --- | --- | --- | --- |
| NIST-JANAF S(298.15K) (proposed) | 1.155 | +28%, +25% | +16%, +11% | -6.9% (14.7K) to +5.3% (28.8K) | -1.6% |
| Hu and Johnston S(298.16K) | 1.119 | +36%, +32% | +23%, +17% | -3.8% (300K) to +11.9% (26K) | 0.0% |
| Hu and Johnston Cp, 20 to 100K, least squares | 1.175 | +24%, +21% | +12%, +8% | -10.5% (14.7K) to +2.4% (28.8K) | -2.3% |
| smallest factor with Cv not above Cp | 1.190 | +21%, +18% | +10%, +6% | -13.2% (14.7K) to -0.1% (28.8K) | -2.9% |

No factor brings the msd within 18% of the measured ones at 295K: the
msd are set mostly by the modes below a few meV, where C44 is wrong and
which the map of energies barely changes. The measured entropy and the
measured heat capacity pull the factor in opposite directions (1.119
against 1.175 to 1.190). The proposed factor lies between them.

![VDOS](results/plots/vdos.svg)

![Entropy](results/plots/entropy.svg)

Heat capacity (Cv/Cp(JANAF)-1 at 100, 200, 298.15 and 500K: NCrystal
4.4.6 +0.036, -0.013, -0.024, -0.031 and proposed -0.005, -0.018,
-0.024, -0.030):

![Heat capacity](results/plots/heatcapacity.svg)

### Heat capacity from 15 to 300K

Hu and Johnston 1951 measured Cp of Cu2O by adiabatic calorimetry (59
points, Table I, per mol of Cu2O divided by 3). Mean Cv/Cp - 1 over the
points in each range (lo <= T < hi), Debye temperature at 0K of the curves
as NCrystal extends them (E^2 below their first point, from Cv/T^3 at 1K)
and harmonic entropy at 298.15K against that of Hu and Johnston (31.29
J/(K mol atoms), 93.87 per mol of Cu2O):

| VDOS | theta0 | 14-20K | 20-30K | 30-50K | 50-100K | 100-200K | 200-300K | S(298.15K) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 (`results/`) | 126K | +38.3% | +38.5% | +22.8% | +8.6% | +0.1% | -3.2% | +5.4% |
| proposed, scaled (`output/`) | 144K | -2.7% | +4.5% | +2.1% | -0.7% | -1.7% | -3.3% | -1.6% |
| unscaled | 125K | +35.3% | +37.3% | +22.2% | +8.4% | +0.5% | -2.6% | +5.3% |

![Hu and Johnston 1951](results/plots/hu.svg)

Cp - Cv goes as the square of the volume expansion coefficient, so it is
positive whatever its sign. With the expansion of Schafer and Kirfel 2002
(down to -8e-6 per K near 100K) it is below 0.1% of Cp up to 100K, so
no correction is applied there, and a harmonic Cv above the measured Cp
below 100K is an error. A Cv 30 to 42% above Cp from 15 to 30K (NCrystal
4.4.6 and the unscaled curves) means far too many low energy modes. The
Debye temperature of the measured points rises steeply, from 185K at
14.7K to 242K at 38.9K: Cp/T^3 is large at 15 to 30K, from the low lying
modes, but much smaller than the calculations give. The proposed curves
are 6.9% below Cp at 14.7K, and above it by more than 1% from 19 to 43K,
by up to 5.3% (at 28.8K), well beyond the accuracy of such calorimetry
(no uncertainty is printed). They were fitted to the entropy of
NIST-JANAF at 298.15K only. From 100K Cv falls below Cp as expected. The
entropy of Hu and Johnston at 298.16K, 22.44(7) cal/(K mol), is 1.6%
above NIST-JANAF (Cp of NIST-JANAF is 0.5%, 0.8% and 1.7% below theirs at
100, 200 and 298.15K): the proposed curves are 1.6% below it, the others
5% above.

### Phonon dispersion and sound velocities at room temperature

Beg and Shapiro 1976 measured the phonon energies at 20C (Table I, 131
energies used: the 135 rows less the 4 misprinted ones of [00z]TA). Each
measured branch is compared with the calculated branch nearest in rms
among those of the same group of modes at Gamma (acoustic, Gamma25,
Gamma12' and the lower Gamma15, in this order in all three calculations),
followed through crossings by eigenvector overlap (`dispersion_numbers`
in `scripts/plots.py`). The scaled branches are those of the Materials
Project with the map of energies of the proposed curves. Mean of
calculated minus measured energy, relative, and rms in meV:

| branches | points | phonondb | MP, unscaled | MP, scaled (proposed) |
| --- | --- | --- | --- | --- |
| acoustic | 42 | -16.5% (1.31) | -14.7% (1.36) | -1.5% (0.73) |
| optic from Gamma25 and Gamma12' (10 to 16 meV) | 45 | -17.8% (2.47) | -17.5% (2.40) | -5.5% (1.14) |
| optic from the lower Gamma15 (16 to 28 meV) | 44 | -5.5% (3.20) | -5.1% (3.04) | +5.5% (3.20) |
| all | 131 | -13.2% (2.47) | -12.4% (2.39) | -0.5% (2.01) |

Per measured branch (label as printed), mean and rms of calculated minus
measured energy in meV:

| branch | points | phonondb | MP, unscaled | MP, scaled (proposed) |
| --- | --- | --- | --- | --- |
| [00z] TA Delta5 from Gamma15 | 1 | -1.15 (1.15) | -1.08 (1.08) | -0.93 (0.93) |
| [00z] LA Delta1 from Gamma15 | 5 | -0.52 (0.78) | -0.69 (0.88) | +0.84 (0.91) |
| [00z] O Delta5 from Gamma25 | 7 | -2.07 (2.14) | -2.00 (2.05) | -0.63 (0.83) |
| [00z] O Delta2' from Gamma12' | 6 | -1.78 (1.88) | -1.97 (2.08) | -0.27 (0.82) |
| [00z] O Delta5 from Gamma15 | 7 | -2.45 (3.23) | -2.07 (2.89) | +0.36 (2.36) |
| [00z] O Delta1 from Gamma15 | 4 | +0.87 (1.60) | +0.74 (1.32) | +3.57 (3.67) |
| [zz0] TA Sigma4 from Gamma15 | 3 | -0.72 (0.74) | -0.24 (0.24) | +0.17 (0.20) |
| [zz0] TA Sigma3 from Gamma15 | 9 | -1.31 (1.40) | -0.91 (0.99) | -0.26 (0.55) |
| [zz0] LA Sigma1 from Gamma15 | 7 | -1.80 (2.06) | -1.99 (2.24) | -0.69 (1.11) |
| [zz0] O Sigma1, Sigma4 from Gamma25 | 6 | -1.94 (2.20) | -1.97 (2.18) | -1.13 (1.17) |
| [zz0] O Sigma3 from Gamma12' | 6 | -1.83 (2.05) | -1.96 (2.22) | -0.25 (1.18) |
| [zz0] O Sigma3 from Gamma15 (first block) | 8 | -2.75 (4.17) | -2.56 (4.12) | -0.11 (3.55) |
| [zz0] O Sigma3 from Gamma15 (second block) | 7 | +0.74 (1.33) | +0.61 (1.09) | +3.40 (3.47) |
| [zzz] TA Lambda3 (printed from Gamma25) | 9 | -0.62 (0.71) | -0.88 (0.99) | +0.13 (0.36) |
| [zzz] LA Lambda1 from Gamma15 | 8 | -1.03 (1.32) | -1.34 (1.58) | +0.02 (0.77) |
| [zzz] O Lambda1, Lambda3 from Gamma25 | 10 | -1.93 (2.09) | -1.81 (1.97) | -0.37 (0.92) |
| [zzz] O Lambda3 from Gamma12' | 10 | -3.44 (3.52) | -3.21 (3.28) | -1.35 (1.58) |
| [zzz] O Lambda3 from Gamma15 | 10 | +0.42 (1.56) | +0.42 (1.37) | +0.57 (1.66) |
| [zzz] O Lambda1 from Gamma15 | 8 | -2.58 (4.88) | -2.61 (4.73) | +0.19 (4.24) |

At Gamma the modes Gamma25, Gamma12' and Gamma15 are measured at 10.8,
13.0 and 18.0 meV, 7.97, 10.41 and 17.77 meV in phonondb, 8.14, 10.14 and
18.02 meV in the Materials Project and 9.40, 11.71 and 20.81 meV scaled.
The scaling brings the acoustic and lowest optic branches close to the
measured ones (the unscaled calculation is 15 to 18% too low, as the
entropy implied), but it lifts the optic branches from Gamma15 at 18 meV
by 2 to 3 meV, too much: unscaled they fit better (Delta1 along [00z] and
the second Sigma3 block along [zz0], up to 26.6 and 28 meV near the zone
boundary: +0.7 and +0.6 meV unscaled, +3.6 and +3.4 meV scaled). The
largest misfits of all calculations are the branches measured above
about 20 meV near the zone boundary (Lambda1 along [zzz] to 25 meV at R,
where no calculated branch lies between 14 and 45 meV), which the
publication finds uncertain. The scaled curves fit the acoustic and
lowest optic branches, which set the msd and the heat capacity below
100K, better, the unscaled ones the branches from Gamma15.

Sound velocities from the elastic constants (ratio to those of Hallberg
and Hanson at 20C, with their density of 6.07 g/cm3) and Debye
temperatures of the elastic constants (`sound_numbers`):

| | [100] L | [100] T | [110] L | [110] T [001] | [110] T [1-10] | [111] L | [111] T | Debye temperature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hallberg and Hanson 1970, 20C | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 188K |
| Hallberg and Hanson 1970, 4K | 1.02 | 0.95 | 1.01 | 0.95 | 0.98 | 1.01 | 0.97 | 181K |
| Beg and Shapiro 1976, 20C | 1.04 | 1.06 | 1.04 | 1.06 | 1.04 | 1.04 | 1.05 | 198K |
| phonondb | 1.11 | 0.43 | 1.09 | 0.43 | 0.70 | 1.08 | 0.60 | 99K |
| MP, unscaled | 1.08 | 0.46 | 1.05 | 0.46 | 0.91 | 1.04 | 0.75 | 113K |
| MP, scaled (proposed) | 1.25 | 0.53 | 1.21 | 0.53 | 1.05 | 1.20 | 0.86 | 131K |

The Debye temperature of the low temperature constants, 181K, is the one
Hallberg and Hanson give (p. 308), a check of the calculation. The
transverse waves of C44 stay about half as fast as measured in all
curves, and the longitudinal ones become 19 to 25% too fast with the
scaling. So the scaling fixes the TA branches away from Gamma (rms 0.2 to
0.6 meV along [zz0] and [zzz]) but not their slope at Gamma. The Debye
temperatures at 0K of the curves as NCrystal extends them (144K scaled,
125K unscaled, 126K NCrystal 4.4.6) stay below the 181K of the elastic
constants at 4K and the 185K of the measured Cp at 14.7K. Those of the
curves follow those of their elastic constants (131K and 113K), as the
curves start at 1 meV. This matters for the heat capacity below about
15K (no measurements held) and lowers Cv at 14.7K.

![Dispersion](results/plots/dispersion.svg)

![msd](results/plots/msd.svg)

The msd of Kirfel and Eichhorn 1990 at 100 and 295K (black points)
show that all curves are too soft at low energy even after the scaling:
the rise from 100 to 295K, set by the lowest phonon energies, is 0.0114
(Cu) and 0.0105 Aa^2 (O) measured, 36% more in the proposed curves, 83%
and 80% more unscaled, 89% and 112% more in NCrystal 4.4.6. X-ray values
can be lowered by uncorrected extinction and thermal diffuse scattering
(Kirfel and Eichhorn note the TDS of Cu2O, Debye temperature 184K, p.
272), which would shrink the gap somewhat, but not close 25 to 28%.

Choice for the maintainer (no candidate passes the checks of
docs/process.md, step 5): the proposed curves
(`output/Cu2O_sg224_Cuprite.ncmat`, an empirical correction of a DFT
calculation, with the fit target a choice as well, see Fit target), the
unscaled Materials Project curves
(`output/Cu2O_sg224_Cuprite_unscaled.ncmat`), or those of NCrystal 4.4.6
(`results/`). A phonon calculation at the measured cell (not done)
might make the correction unnecessary.

## Validation

No measured thermal cross sections exist in EXFOR. The file of NCrystal
4.4.6 and the proposed file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`, for the proposed file as final): plots of the heat
capacity (10 to 298.15K, where Cp - Cv exceeds the difference between the
scaled and unscaled curves) against NIST-JANAF Cu-019 and Hu and Johnston
1951, and of the entropy (to 1500K) against NIST-JANAF, of the msd of Cu and O and
the uij of Cu against Kirfel and Eichhorn 1990 (295 and 100K), of the
phonon spectra (no measured data in numbers, the elastic
constants in the comment), and of the phonon dispersion (Beg and Shapiro
1976 and the sound velocities of Hallberg and Hanson 1970 at 20C, against
the branches of the Materials Project with and without the map of
energies), with the unscaled Materials Project curves as an extra data
file, and the summary of `results/summary.md`.

## Open issues

- Empirically corrected curves (and their fit target), unscaled curves
  or those of NCrystal 4.4.6: for the maintainer. None agrees with the
  measured Cp below 50K and the measured msd together.
- The scaling lifts the optic branches from Gamma15 (18 to 30 meV) about
  2 meV above the measured ones, and leaves the transverse waves of C44
  about half as fast as measured (Beg and Shapiro 1976, Hallberg and
  Hanson 1970). A map of energies ending lower, or a calculation at the
  measured cell, could fit both: not tried. The modes below a few meV,
  which set most of the msd, stay too soft in all curves.
- A phonon calculation at the measured cell (a=4.2685 Aa), or a measured
  VDOS in numbers (Saunders et al. 2022, Gupta et al. 2014,
  not asked for), to replace the correction. Digitising their figures
  would need `fetch.digitised` to read coloured curves and non-JPEG
  images.
- The anharmonicity of the low energy modes is not modelled.

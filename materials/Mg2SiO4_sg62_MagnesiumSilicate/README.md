# Mg2SiO4_sg62_MagnesiumSilicate

## Summary

- **Structure replaced**: the file of NCrystal 4.4.6 has a Rietveld
  refinement of Yamazaki and Toraya 1999 (COD 9015658), from a study of
  site occupancies in (Mg,Mn)2SiO4, with Si-O distances of 1.601-1.628
  Aa (mean 1.614). It is their "e = 1" refinement. Their other one ("e =
  eo", COD 9014297) has Si-O 1.612-1.657 Aa (mean 1.635) and Uiso
  0.006-0.008 Aa^2. Mg2SiO4_sg62_MagnesiumSilicate.ncmat has the
  single-crystal X-ray refinement of Fujino et al. 1981 (COD 9016385),
  converted from Pbnm to Pnma (62:abc): a=10.1902, b=5.9783, c=4.7534
  Aa, Si-O 1.614-1.655 Aa (mean 1.636). Density from 3.2195 to 3.2271
  g/cm3. Bragg cross sections change by 1.4% on average. The first edge,
  (200), moves from 10.201 to 10.190 Aa.
- **uij added** for all 6 sites (anisotropy 0.20 to 0.67), shapes at 293K
  from the PBEsol calculation of phonondb (mp-2895).
- **Header**: mineral name, compatible entries (Takeuchi 1984 added),
  dead phonondb address, tool name and OCLIMAX authors fixed. The typo
  "orthorombic" reported in review is already fixed in the NCrystal
  sources used as input here.
- VDOS curves unchanged in `results/`. **Proposed, not applied**
  (`output/Mg2SiO4_sg62_MagnesiumSilicate.ncmat`): the same file with the
  curves of the phonondb entry on NIMS MDR (mp-2895, PBEsol). Against the
  measured heat capacity of Robie et al. 1982 the curves of the file are
  +34.7%, +23.7% and +14.3% above Cp from 15 to 30, 30 to 60 and 60 to
  100K, the phonondb curves +12.0%, +11.3% and +7.6%. Their Debye
  temperature at 0K is 745K (file 679K, measured 768(15) K), and the
  measured entropy implies phonon energies 2.5% above them at 298.15K
  (file 4.9%). The validation page is written for the proposed file.

## Review of the existing file

| Source | a, b, c (Pnma) [Aa] | V [Aa^3] | Density | Si-O [Aa] | Mg-O [Aa] | Bragg, mean diff. to COD 9016385 |
| --- | --- | --- | --- | --- | --- | --- |
| COD 9016385 (Fujino et al. 1981, single crystal) | 10.1902 5.9783 4.7534 | 289.58 | 3.227 | 1.614-1.655 | 2.045-2.210 | |
| COD 9015658 (Yamazaki and Toraya 1999), NCrystal 4.4.6 | 10.2014 5.9835 4.7553 | 290.27 | 3.220 | 1.601-1.628 | 2.067-2.210 | 1.39% |
| COD 9013093 (Takeuchi 1984, 298K, single crystal) | 10.187 5.9771 4.7503 | 289.24 | 3.231 | 1.614-1.654 | 2.045-2.210 | 0.21% |
| mp-2895 (relaxed) | 10.183 5.9699 4.7509 | 288.81 | 3.236 | 1.617-1.658 | 2.041-2.207 | 0.45% |
| phonondb mp-2895 (PBEsol) | 10.2083 5.9901 4.7680 | 291.55 | | | | |
| Mg2SiO4_sg62_MagnesiumSilicate.ncmat | 10.1902 5.9783 4.7534 | 289.58 | 3.227 | 1.614-1.655 | 2.045-2.210 | 0.18% (0.00% without uij) |

The Si-O distances of NCrystal 4.4.6 are about 0.02
Aa short compared with every single-crystal refinement and with DFT. This
holds only for the "e = 1" refinement of Yamazaki and Toraya. Their "e =
eo" refinement (COD 9014297) has a mean of 1.635 Aa.
Other room temperature cells agree with Fujino's within 0.3% in volume:
Smyth and Hazen 1973 (COD 9000319) 290.3, Hazen 1976 (COD 9000535) 289.5
Aa^3, and the molar volume of Robie and Hemingway 1995 (43.65 cm3)
289.9 Aa^3. Fujino's refinement is used (it gives Ueq per site, and Takeuchi
1984 gives nearly the same structure, with anisotropic displacements).

The phase range (0 to the melting point at 2163K, i.e. 1890C) is kept.
NIST-JANAF has 2171K.

## Sources

- COD 9016385: K. Fujino, S. Sasaki, Y. Takeuchi, R. Sadanaga, Acta
  Cryst. B 37, 513 (1981). Synthetic forsterite, single crystal, X-rays.
  Cell and positions used, converted from Pbnm: (x,y,z) of Pnma are
  (y,z,x) of Pbnm.
- COD 9015658: S. Yamazaki, H. Toraya, J. Appl. Cryst. 32, 51 (1999).
  File of NCrystal 4.4.6, compared.
- COD 9013093: Y. Takeuchi, T. Yamanaka, N. Haga, M. Hirano, in
  "Materials Science of the Earth's Interior", ed. I. Sunagawa (1984), pp.
  191-231, 298K. Compared.
- COD 9007377: A. Kirfel et al., Phys. Chem. Miner. 32, 301 (2005),
  synchrotron single crystal (100.6 keV, room temperature, no correction
  for thermal diffuse scattering). Not usable as a CIF: U23 of O3 is
  -0.01044 Aa^2 with U22=0.00599 and U33=0.00468, which is not positive
  definite, so NCrystal refuses it (listed in UPSTREAM_ERRORS.md). The
  misprint is in the publication itself: Table 2 (p. 304) prints
  -0.01044(2) in the high order refinement (HO, 0.7) and -0.000146(2) in
  MOD1, while all other Uij of the two columns agree within a few per
  cent. The first row of O2 there is labelled u12 but is U11. The
  diagonal Uij of the high order refinement are in
  `input/kirfel2005_table2.csv` (two readings of the page): Ueq averaged
  by multiplicity Mg 0.00489, Si 0.00325, O 0.00492 Aa^2. Its cell (289.5 Aa^3) agrees.
- mp-2895 (CC BY 4.0): CIF and phonon DOS.
- phonondb mp-2895 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/0995462c-07bb-441d-8ce3-833074139ad0.
  Mesh 9x13x17, no imaginary modes. Its setting differs from ours by z ->
  -z (with a shift), found by `phonons.match_setting`.
- NIST-JANAF table Mg-028: Cp and S.
- R. A. Robie, B. S. Hemingway, H. Takei, Am. Mineral. 67, 470 (1982), no
  DOI (free at http://www.minsocam.org/ammin/AM67/AM67_470.pdf): Cp of
  synthetic single crystals of forsterite by adiabatic calorimetry, 5 to
  380K. Abstract (p. 470): S(298.15K) = 94.11(10) J/(K mol), Debye
  temperature at 0K 768(15) K from the Cp from 6.3 to 13.8K (758K from
  the elastic constants). The 87 measured points of Table 2 (p. 472, in
  J/(g K) as in the column heads, while the caption says molar, times
  140.694 g/mol) and the smoothed values of Table 5 (p. 475) are in
  `input/`. The calorimeter is 88% of the measured heat capacity at 10K,
  and the lowest points scatter as printed: 7.66K (0.000018 J/(g K)) is
  below 6.23K (0.000037), and 17.22K (0.001004) about 15% below the trend
  of its neighbours. The entropy of the measured points at 298.15K is
  94.10 J/(K mol). Robie and Hemingway 1995 list the same entropy, while
  NIST-JANAF has 95.14 J/(K mol).
- M. Akaogi et al., Phys. Chem. Miner. 34, 169 (2007): no measurement of
  forsterite. Their S298 of forsterite (Table 6) is that of Robie et al.
  1982 and their Cp above 298K (Table 7) is taken from Jacobs and Oonk
  2001. Their Table 7 (p. 178) also compiles the volume expansion of
  Suzuki 1975 (alpha_T = 3.060e-5 + 7.960e-9 T - 0.5782/T^2 1/K) and the
  isothermal bulk modulus of Meng et al. 1993 (K_0T = 128.0 GPa, dK_T/dT =
  -0.0206 GPa/K), used here for Cp - Cv.
- EXFOR: no data. Searched (all processes, all energies) for
  `MG2SIO4|MG2-SI-O4|FORSTERITE|OLIVINE|MAGNESIUM.?SILICATE` (none), and
  for Mg and Si compound targets (`12-MG-CMP`, `14-SI-CMP`: only MgO-type
  and SiC data).

## Structure

Fujino's cell and representative positions, in Pnma:

| Site | x y z |
| --- | --- |
| Mg1 | 0 0 0 |
| Mg2 | 0.27739 1/4 0.99169 |
| Si | 0.09403 1/4 0.42645 |
| O1 | 0.09156 1/4 0.76594 |
| O2 | 0.44705 1/4 0.22164 |
| O3 | 0.16310 0.03304 0.27751 |

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Mg1 | 0.00372 0.00492 0.00727 | 0.67 |
| Mg2 | 0.00455 0.00546 0.00558 | 0.20 |
| Si | 0.00277 0.00392 0.00398 | 0.34 |
| O1 | 0.00324 0.00546 0.00630 | 0.61 |
| O2 | 0.00399 0.00492 0.00595 | 0.40 |
| O3 | 0.00402 0.00507 0.00712 | 0.57 |

They change the Bragg cross section by 0.18% on average.
`compare.check_uij` (d>0.8 Aa, 985 hkl) agrees to 1e-13. Negating the
off-diagonal uij of O gives deviations of up to 0.62.

## Dynamics

| | NCrystal 4.4.6 | phonondb curve | phonopy | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd Mg at 293K [Aa^2] | 0.00574 | 0.00536 | 0.00525 | | 0.00563 (Fujino), 0.00677 (Takeuchi) |
| msd Si at 293K [Aa^2] | 0.00398 | 0.00367 | 0.00356 | | 0.00385, 0.00472 |
| msd O at 293K [Aa^2] | 0.00563 | 0.00530 | 0.00519 | | 0.00530, 0.00659 |
| Kirfel et al. 2005, Mg, Si, O [Aa^2] | | | | | 0.00489, 0.00325, 0.00492 |
| mean energy Mg, Si, O [meV] | 38.8, 70.4, 60.1 | 39.6, 71.7, 61.0 | | | |
| S at 298.15K [J/(K mol atoms)] | 14.26 | 13.86 | | 13.75 | 13.59 (JANAF), 13.44 (Robie 1982, R&H) |
| Debye temperature at 0K [K] | 679 | 745 | | | 768(15) (Robie 1982, Cp 6.3-13.8K) |

The measured values are the means of Ueq over all atoms of an element
(Takeuchi: from the anisotropic displacements).
The phonopy column uses the 9x13x17 mesh and is about 1.7% low: converged
values (meshes 8x13x17 and 10x17x21 agree) are 0.00534, 0.00365 and
0.00528 Aa^2.
Kirfel et al. 2005 (synchrotron, no correction for thermal diffuse
scattering, which lowers refined displacements) give values which the
phonondb curves exceed by 8 to 13% and those of the file by 14 to 22%. The three
refinements spread by up to 45% (Si), so the msd do not decide between
the curves.

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The curves of the file (phonondb of 2018 with OCLIMAX, by K. Ramic) start
at 15 meV and are extrapolated as E^2 below. Against NIST-JANAF, the
entropy implies phonon energies 4.3, 4.0, 3.5 and 2.8% above them at 200,
298.15, 500 and 800K, and they give 11% too much heat capacity at 100K.
The phonondb curves on NIMS MDR are closer (1.7, 1.6, 1.3 and 0.7%, and
6%).

Against the 87 measured points of Robie et al. 1982 (Table 2), mean
Cv/Cp-1 in each range (lowest to highest, number of points):

| K | curves of the file | phonondb (proposed) |
| --- | --- | --- |
| 5-15 | +124.5% (+38.6 to +672.1%, 9) | +72.1% (+7.0 to +489.2%, 9) |
| 15-30 | +34.7% (+29.3 to +58.9%, 8) | +12.0% (+7.3 to +27.9%, 8) |
| 30-60 | +23.7% (+18.9 to +28.4%, 8) | +11.3% (+9.2 to +12.5%, 8) |
| 60-100 | +14.3% (+11.2 to +18.0%, 7) | +7.6% (+6.0 to +9.4%, 7) |
| 100-200 | +6.6% (+4.0 to +10.5%, 20) | +3.6% (+2.1 to +5.7%, 20) |
| 200-300 | +2.4% (+1.2 to +3.8%, 20) | +1.0% (+0.2 to +2.0%, 20) |
| 300-385 | +0.4% (-0.2 to +1.0%, 15) | -0.4% (-0.9 to 0.0%, 15) |

The points below 15K scatter (calorimeter 88% of the total at 10K).
Cp/T^3 of the points from 8.4 to 13.8K gives Debye temperatures of 757 to
792K (768(15) K stated), the phonondb curves have 745K at 0K, the curves
of the file 679K. With Table 5 the entropy implies phonon energies +6.5%,
+5.5%, +4.9% above those of the file at 100, 200 and 298.15K, and +3.3%,
+2.9%, +2.5% above those of phonondb. Cp - Cv = T V beta^2 K_T, with
the volume expansion (alpha_T = a0 + a1 T + a2/T^2 of Suzuki 1975) and the
isothermal bulk modulus (128.0 GPa, -0.0206 GPa/K, Meng et al. 1993)
as compiled by Akaogi et al. 2007 (Table 7, p. 178), is 1.17 J/(K mol) at
298.15K, 0.98% of Cp, as large as the difference of Cv between the two
sets of curves there (0.98%). With it subtracted from the measured
points from 300 to 385K, the Cv of the phonondb curves is +0.8% (+0.5 to
+1.1%) from it, that of the curves of the file +1.6% (+1.1 to +2.0%).

Both sets of curves are too soft (Cv above Cp below 300K), the phonondb
curves by about half as much in every range, also from 300 to 385K once
Cp - Cv is subtracted. They are therefore proposed, in
`output/Mg2SiO4_sg62_MagnesiumSilicate.ncmat` (the same structure and
uij). Their msd are 5% below (Mg, Si) and equal to (O)
those of Fujino et al., 20 to 22% below Takeuchi et al. and 8 to 13%
above Kirfel et al.: within the spread of the refinements. Neither
candidate agrees with the heat capacity within its uncertainty (0.2%
above 30K), so the proposal is the better of two, not a match.

## Validation

No measured cross sections (EXFOR). The files of NCrystal 4.4.6 and
`results/` at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file as the data file: plots of the
heat capacity (to 300K, where Cp - Cv reaches the difference between the
two sets of curves) against Robie et al. 1982
(smoothed, with the measured points as extra data) and NIST-JANAF, of
the entropy (to 2100K) against both, of the msd of each element (Ueq
averaged over its sites by multiplicity) against Fujino et al. 1981,
Takeuchi et al. 1984 and Kirfel et al. 2005 (single crystals, X-rays,
room temperature), and of the phonon spectra, with the curves of the
file (`output/Mg2SiO4_sg62_MagnesiumSilicate_oclimax.ncmat`, a copy of
`results/`) as an extra data file, and the summary of
`results/summary.md`. The publication of
Takeuchi et al. is on crystallography at high temperatures, but only its
COD entry at 298K is in `input/`.

## Open issues

- Proposed VDOS curves of phonondb (`output/`) or the curves of the
  file: `open.json`. Both are too soft against Robie et al. 1982, the
  phonondb curves half as much.
- Kirfel et al. 2005 (UPSTREAM_ERRORS.md): the U23 of O3 is misprinted in
  the publication itself (Table 2), the entry there should say so.
- Melting point: 2163K (header) against 2171K (NIST-JANAF).

## References

- K. Fujino, S. Sasaki, Y. Takeuchi, R. Sadanaga, Acta Cryst. B 37, 513
  (1981), https://doi.org/10.1107/S0567740881003506, COD 9016385.
- S. Yamazaki, H. Toraya, J. Appl. Cryst. 32, 51 (1999),
  https://doi.org/10.1107/S0021889898010206, COD 9015658.
- Y. Takeuchi, T. Yamanaka, N. Haga, M. Hirano, in Materials Science of
  the Earth's Interior, ed. I. Sunagawa (1984), pp. 191-231, COD 9013093.
- A. Kirfel, T. Lippmann, P. Blaha, K. Schwarz, D. F. Cox, K. M. Rosso
  and G. V. Gibbs, Phys. Chem. Miner. 32, 301 (2005),
  https://doi.org/10.1007/s00269-005-0468-5, COD 9007377, Table 2.
- R. A. Robie, B. S. Hemingway, H. Takei, Heat capacities and entropies
  of Mg2SiO4, Mn2SiO4, and Co2SiO4 between 5 and 380 K, Am. Mineral. 67,
  470 (1982), Tables 2 and 5.
- M. Akaogi, H. Takayama, H. Kojitani, H. Kawaji, T. Atake, Phys. Chem.
  Miner. 34, 169 (2007), https://doi.org/10.1007/s00269-006-0137-3
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995),
  https://doi.org/10.3133/b2131.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  Mg-028.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-2895,
  https://mdr.nims.go.jp/datasets/0995462c-07bb-441d-8ce3-833074139ad0
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569

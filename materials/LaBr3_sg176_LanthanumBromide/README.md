# LaBr3_sg176_LanthanumBromide

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, and nothing needs a quick
  fix.
- **Proposed, not applied** (`output/LaBr3_sg176_LanthanumBromide.ncmat`,
  questions in `open.json`):
  - the VDOS curves of the phonondb calculation of mp-23263 (PBEsol, with
    Born charges) as calculated with phonopy, instead of the curves made
    with OCLIMAX from the files of 2018-04-17 of the same entry (identical
    force constants) without Born charges and shifted down by 0.1 meV
    (half their grid step). The six Raman active modes of Asawa 1968 are
    7.0% (phonondb) and 7.7% (NCrystal 4.4.6) too low on average. The msd
    at 293 K go down by 2.3% (La) and 1.9% (Br), the harmonic Cv at 20 K by
    2.9%, at 298.15 K by 0.04%. No measurement tells the curves apart
    more sharply (no heat capacity below 298 K, no phonon spectrum, no
    dispersion of LaBr3 was found).
  - uij of La and Br with the shapes of phonondb at 293 K (anisotropy
    0.278 and 0.276). They change Bragg cross sections by 0.18% on average
    (0.6% at most).
  - Br at the position of the CIF (0.38506, 0.29878, 1/4) instead of
    the equivalent (0.08628, 0.38506, 3/4) of the same orbit.
  - a header following `docs/ncmat_style.md`: melting point 1060 K
    (Konings and Kovacs 2003) instead of 1056 K, the structure reference
    with its title, journal and DOI, the authors in the order of the
    publication, the phonondb entry at NIMS (the Kyoto address does not
    connect), the OCLIMAX reference no longer needed.
- An alternative with the force constants and Born charges of the
  Materials Project (`output/LaBr3_sg176_LanthanumBromide_mp.ncmat`,
  pheasy) is shown as an extra data file: same Raman agreement on average
  (-6.9%), Cv within 0.05% above 250 K, msd within 0.6% of phonondb.
- The heat capacity measured by DSC (Rycerz et al. 2004) is 5.2% above the
  harmonic Cv at 298.15 K (Cv 4.9% below Cp), and 3.0% above Cv plus the
  quasi-harmonic Cp - Cv of 2.04 J/(K mol) from the measured thermal
  expansion: anharmonicity beyond that term or an error of the
  calorimetry, which the data do not tell apart. It can not tell the
  candidates apart (they differ by less than 0.1% above 250 K).
- The NCrystal element data of La give a total cross section about 10%
  below the measured ones of La metal (Endo et al. 2023, Shwe et al. 1967)
  from 0.03 to 3 eV (question in `open.json`).
- The displacements refined by Krämer et al. 1989 from two crystals
  (temperature not stated) differ by a factor of 2.7 (Br) to 3.4 (La):
  Ueq of crystal 1 (the structure of the file) La 0.00690(8), Br
  0.00980(15) Aa^2, crystal 2 0.0236(3) and 0.0268(6). The proposed file
  (0.01090 and 0.01356 at 293 K) lies between them (+58% and +38% from
  crystal 1). Both crystals have U33 > U11 for La (U33/U11 1.29 and 1.06)
  and the largest displacement of Br along c, both calculations the
  opposite (La 0.75). The calculated shapes are proposed (question in
  `open.json`).

## Review of the existing file

Structure: COD 1540318 (Krämer, Schleid, Schulze, Urland and Meyer, Z.
Anorg. Allg. Chem. 575 (1989) 61, https://doi.org/10.1002/zaac.19895750109),
P6_3/m, a = 7.9648, c = 4.5119 Aa, La on 2c (1/3,2/3,1/4), Br on 6h,
density 5.0727 g/cm3. The data file matches the entry: its Br position
(0.08628, 0.38506, 3/4) is that of the CIF (0.38506, 0.29878, 1/4) moved by
(x-y, x, z+1/2). The publication refined two crystals (its Table 1):
crystal 1, from vapour transport with Al2Br6, a = 796.48(5), c = 451.19(5)
pm, Vm = 74.64(1) cm3/mol, numerical absorption correction (transmission
0.036 to 0.095, mu = 317.6/cm), R = 0.036, and crystal 2, a = 797.13(4),
c = 452.16(4) pm (abstract, the molar volume 74.92(1) cm3/mol confirms
452.16), psi-scan absorption correction, R = 0.040. COD has crystal 1, the
abstract crystal 2: so the cell of the file is right, and the difference
of 0.08% (a) and 0.21% (c) noted in the triage is between the two
crystals. COD lists the authors as Kraemer, Schleid, Meyer, Urland,
Schulze, against Krämer, Schleid, Schulze, Urland, Meyer in the
publication and Crossref. mp-23263 (DFT, PBE, a = 8.0540, c = 4.5103 Aa)
is cited.

Header, against `docs/ncmat_style.md`:

- "Structure converted with ncrystal_onlinedb2ncmat from:" names a tool
  which no longer exists. The reference has no title, journal or DOI and
  lists the authors in the order of COD.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp/ph20180417/...) no
  longer answers. The entry is in the NIMS Materials Data Repository
  (https://mdr.nims.go.jp/datasets/76336d03-aa15-453a-b76f-7baa0e0fb6f8),
  and the files of 2018-04-17 are archived at github.com/WMD-group/phonondb
  (`input/phonondb_2018_materials-id-23263-labr3-p6-3-m-176.tar.lzma`):
  same PBEsol settings, same cell (241.51 Aa^3) and the same msd and Cv
  as the NIMS entry to all printed digits.
- The OCLIMAX reference has a third author (Kolesnikov): Crossref (doi
  10.1021/acs.jctc.0c00569) has only Y. Q. Cheng and A. J.
  Ramirez-Cuesta. No DOI.
- Phase range 0 to 1056 K: the melting point selected by Konings and
  Kovacs 2003 (their Table A.3) is 1060(3) K, from 1056 to 1062 K measured
  in four studies, 1058 K by Rycerz et al. 2004.
- The VDOS is not described beyond its tools: it has no LO-TO splitting
  and starts at 2.6 meV.

The VDOS curves of the file are those of phonopy on the same force
constants without Born charges, shifted down by 0.1 meV, half of their grid
step (`triage.json`, `oclimax`): best fit above the grid start with a
constant shift of 0.106 meV (La) and 0.102 meV (Br), rms 1.4% and 1.6%,
against 7.3% and 6.9% unshifted. The shift lowers the six Raman modes by
0.81 cm-1 each.

None of these is an error of the data. The proposed file fixes all of
them.

## Sources

- COD 1540318 (CC0), mp-23263 (CC BY 4.0).
- K. Krämer, T. Schleid, M. Schulze, W. Urland and G. Meyer 1989
  (doi 10.1002/zaac.19895750109, not open access): single crystal X-ray
  refinements of LaBr3, Table 1 (two crystals, cells, positions and
  anisotropic displacements, temperature not stated). Transcribed from
  the page images, with the site constraints, the molar volumes and the
  La-Br distances of their Table 4 checked. In
  `input/kraemer1989_table1.csv`. Crystal 1: numerical absorption
  correction from the crystal faces (transmission 0.036 to 0.095), 543
  independent reflections, R = 0.036. Crystal 2: psi-scan correction
  (0.117 to 0.142), 239 reflections, R = 0.040. The authors call the two
  refinements essentially identical and give no cause for the factor of
  2.5 to 4.6 between their U.
- L. Rycerz, E. Ingier-Stocka, B. Ziolek, S. Gadzuric and M.
  Gaune-Escard 2004 (Z. Naturforsch. A 59, 825, doi
  10.1515/zna-2004-1117, open access): heat capacity of solid LaBr3 by DSC
  (Setaram DSC 121, step method, sealed quartz cells, 300 to 1100 K),
  given as the fit Cp = 96.66 + 19.94e-3 T - 0.180e5/T^2 J/(K mol) from
  298.15 to 1058 K (points only in a figure), melting at 1058 K. Their
  S(298.15 K) = 188.28 J/(K mol) is taken from an estimate of Wick and
  Block 1963. In `input/rycerz2004_text.csv`.
- R. J. M. Konings and A. Kovacs 2003 (Handbook on the Physics and
  Chemistry of Rare Earths 33, 147, doi 10.1016/S0168-1273(02)33003-4):
  selected melting point 1060(3) K (Table A.3) and S(298.15 K) = 177.1
  J/(K mol), an estimate from EuBr3 and trends along the series, as no
  low temperature calorimetry of LaBr3 exists (Table 6). In
  `input/konings2003_text.csv`.
- C. K. Asawa 1968 (Phys. Rev. 173, 869, doi 10.1103/PhysRev.173.869,
  read): Raman spectra of multiply twinned crystals from 15 to 180 K,
  Table I transcribed (`input/asawa1968_table1.csv`): the six Raman active
  modes at 77 K, 83 (E2g), 116 (Ag), 122 (E1g), 137.6 (Ag), 139.2 (E2g)
  and 146 cm-1 (E2g), the values of the abstract. The lines at 137.6 and
  139.2 cm-1 are accurate to about 0.5 cm-1 (p. 870) and not resolved
  above 180 K. No uncertainty is given for the other lines, and no
  temperature dependence is tabulated (spectra at 45 and 180 K in a
  figure only).
- F. P. Doty et al. 2007 (Sandia report SAND2007-5388C, OSTI 1147280,
  slides): measured linear thermal expansion of LaBr3 single crystals,
  28.1(1)e-6/K along a and 7.5(6)e-6/K along c. In
  `input/doty2007_text.csv`.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb mp-23263 (A. Togo, PBEsol, with Born charges, CC BY 4.0), and
  its files of 2018-04-17 from github.com/WMD-group/phonondb.
- Materials Project phonons of mp-23263 (pheasy), force
  constants fetched with `fetch.mp_force_constants`, Born charges and
  dielectric tensor with `fetch.mp_born` (applied by `phonons.load_mp`),
  and the elastic
  tensor of mp-23263 (PBE, Reuss bulk modulus 22.65 GPa) for Cp - Cv.
- EXFOR search (`ncdataprep exfor`, any process and energy):
  `'LABR|LA-BR|LA BR'`, `'57-LA-CMP'`, `'35-BR-CMP'`: no hits.
  `'BROMID|LANTHAN'`: only La isotope and resonance data and NaBr, KBr and
  TlBr samples. No cross sections of LaBr3. Total cross sections of the
  elements for the element check: La 23613003 (Endo et al. 2023, La
  metal), 12065004 (Shwe et al. 1967), 11361008 (Havens and Rainwater
  1952), 21922008 (Knopf and Waschkowski 1982, La-139), Br 21376002
  (Egelstaff and Taylor 1950, liquid bromine), 21842019 (Koester et al.
  1981).
- I. Richman, R. A. Satten and E. Y. Wong, "Lattice vibrations of LaCl3
  and LaBr3 from vibronic spectra", J. Chem. Phys. 39 (1963) 1833,
  https://doi.org/10.1063/1.1734539, erratum J. Chem. Phys. 40 (1964)
  1451, https://doi.org/10.1063/1.1725336: vibrational levels of LaBr3
  from the vibronic spectra of Pr3+ (10%) in LaBr3 at 4.2 K (Table VI, the
  levels of five electronic states, which agree within a few cm-1) and
  their tentative assignments to zone centre modes (Table VIII), both in
  `input/` (`scripts/fetch.py`, two independent transcriptions). Used as a
  check of the zone centre modes. In Table VIII the ratio of row 1 is
  printed 1.21, while 49.6/39.0 = 1.27. The text gives the assignments of
  nu5alpha and nu6alpha reversed, which the erratum corrects (the table is
  right). The second representation of nu9alpha (LaCl3 only) is hard to
  read.
- Read and not used: Khodyuk et al. 2013 (scintillation).
- Not found: heat capacity of LaBr3 below 298 K, inelastic neutron or
  X-ray spectra, elastic constants or sound velocities measured on
  LaBr3, neutron diffraction of LaBr3.

## Structure

P6_3/m, La on 2c (1/3,2/3,1/4), Br on 6h (x,y,1/4). Bragg cross sections of
the structures, with the dynamics of the proposed file (and of NCrystal
4.4.6 for its own curve):

![Structures compared](results/plots/structures.svg)

| | a [Aa] | c [Aa] | Br x, y | density [g/cm3] | Bragg vs proposed (mean, max) |
| --- | --- | --- | --- | --- | --- |
| COD 1540318 (data file, proposed) | 7.9648 | 4.5119 | 0.38506, 0.29878 | 5.0727 | |
| proposed without uij | | | | | 0.18%, 0.6% |
| NCrystal 4.4.6 (own dynamics) | | | | | 0.45%, 2.7% |
| Krämer et al. crystal 2 | 7.9713 | 4.5216 | 0.3849, 0.2988 | 5.054 | |
| mp-23263 (DFT, PBE) | 8.0540 | 4.5103 | | 4.9627 | 4.1%, 330% |
| phonondb mp-23263 (PBEsol) | 7.9164 | 4.4499 | 0.38551, 0.29976 | | |
| Materials Project phonons (pheasy) | 7.9257 | 4.4510 | 0.38581, 0.29995 | | |

La-Br distances 3.0949 (6x) and 3.1564 Aa (3x). The positions of the
calculations agree with the measured ones within 0.0012 in x and y.

**uij** (Aa^2, before NCrystal scales them to the msd of the VDOS), from
phonopy at 293 K (`scripts/phonons.py`), at the sites of the CIF. La: site
symmetry -6 (U22 = U11, U12 = U11/2, U13 = U23 = 0), Br: m (U13 = U23 =
0):

| | La U11, U33 | U33/Ueq | anisotropy | Br U11, U22, U33, U12 | U33/Ueq | anisotropy |
| --- | --- | --- | --- | --- | --- | --- |
| phonondb | 0.01126, 0.00840 | 0.81 | 0.278 | 0.01417, 0.01401, 0.01261, 0.00839 | 0.97 | 0.276 |
| Materials Project | 0.01134, 0.00837 | 0.81 | 0.287 | 0.01421, 0.01405, 0.01272, 0.00839 | 0.97 | 0.271 |
| Krämer crystal 1 | 0.0063(1), 0.0081(2) | 1.17 | 0.261 | 0.0094(2), 0.0068(2), 0.0122(2), 0.0033(1) | 1.24 | 0.551 |
| Krämer crystal 2 | 0.0231(5), 0.0246(8) | 1.04 | 0.064 | 0.0268(7), 0.0263(7), 0.0300(9), 0.0152(6) | 1.12 | 0.273 |

The calculations put the smallest displacement of La along c and that of
Br in the basal plane, with c below the mean for both, consistent with
the measured thermal expansion (3.7 times larger along a than along c)
and the stiffer longitudinal sound along c. Both refinements have the
displacement along c above the mean for both sites, crystal 1 strongly so.
Both crystals absorb X-rays strongly (mu = 317.6/cm, transmission down to
0.036 for crystal 1), and absorption errors are correlated with the
refined displacements, so the calculated shapes are kept. With the shapes
of crystal 1 (crystal 2) on both sites, the Bragg cross sections of the
proposed file change by 0.37% (0.11%) on average, 1.1% (0.3%) at most. As
NCrystal scales them, the uij of the proposed file at 293 K are La
0.01191, 0.00889 and Br 0.01478, 0.01461, 0.01315, 0.00875 Aa^2. The
orientation
in the proposed file was checked with an independent sum of the structure
factors over the sites (largest deviation of F^2 2e-13, 2265
reflections). Against no uij, the Bragg cross sections change by 0.18% on
average (0.6% at most), the coherent elastic cross section at 293 K by
+1.6% at 1 Aa and +0.6% at 2 Aa (with the dynamics change).

## Dynamics

Candidates (`scripts/phonons.py`, phonopy, no imaginary modes in any):

| | msd La, Br at 293 K [Aa^2] | mean energy La, Br [meV] | Cv at 10, 20, 100, 298.15 K [J/(K mol LaBr3)] | S at 298.15 K |
| --- | --- | --- | --- | --- |
| data file (NCrystal 4.4.6) | 0.01116, 0.01382 | 12.85, 13.27 | 1.335, 9.170, 81.48, 97.40 | 174.54 |
| phonondb, with Born charges (proposed) | 0.01090, 0.01356 | 12.99, 13.38 | 1.294, 8.906, 81.21, 97.36 | 173.62 |
| phonondb without Born charges | 0.01057, 0.01325 | 12.95, 13.37 | 1.240, 8.882, 81.25, 97.37 | 173.63 |
| Materials Project (pheasy, with Born charges) | 0.01094, 0.01363 | 12.95, 13.33 | 1.302, 9.024, 81.32, 97.38 | 174.00 |

The msd and Cv are those of the data files through NCrystal. phonopy msd
on meshes of 13x13x23, 19x19x35 and 25x25x45 extrapolated in 1/mesh:
phonondb La 0.01074, Br 0.01343, without Born charges 0.01042 and 0.01313,
Materials Project 0.01078 and 0.01350 Aa^2. Mode sums of Cv agree with
the curves within 1.4% (10 K: 1.276 phonondb). The LO modes of phonondb
reach 187 cm-1 along c and 178 cm-1 along a (23.2 and 22.1 meV), those
of the Materials Project 186 and 178 cm-1. Sound
velocities (km/s): phonondb along a 1.64, 2.14, 3.03, along c 2.20, 2.20,
3.83, Debye mean 2.05 (limiting Debye temperature 196 K), Materials
Project along a 1.69, 2.21, 3.07, along c 2.21, 2.21, 3.37, Debye mean
2.06 (197 K). The longitudinal velocity along c differs by 12% between the
two, and no measurement decides.

![VDOS](results/plots/vdos.svg)

msd of the candidates with the Ueq of Krämer et al. 1989 (crystal 1
filled, crystal 2 open, 293 K assumed):

![msd](results/plots/msd.svg)

The Ueq of crystal 1 are 37% (La) and 28% (Br) below the proposed msd.
A harmonic msd that low would need phonon energies 26% (La) and 18% (Br)
higher, while the Raman frequencies are only 7.5% above those of
phonondb. Those of crystal 2 are about twice the proposed msd.

### Raman frequencies

Zone centre modes (cm-1) against Asawa 1968, paired in order within each
representation (phonopy's labels):

| Mode | Asawa 1968 | phonondb | NCrystal 4.4.6 | Materials Project |
| --- | --- | --- | --- | --- |
| E2g | 83 | 74.1 (-10.8%) | 73.2 (-11.8%) | 72.3 (-12.9%) |
| Ag | 116 | 107.5 (-7.3%) | 106.7 (-8.0%) | 107.5 (-7.3%) |
| E1g | 122 | 115.5 (-5.4%) | 114.7 (-6.0%) | 115.6 (-5.3%) |
| Ag | 137.6 | 128.8 (-6.4%) | 128.0 (-7.0%) | 133.5 (-3.0%) |
| E2g | 139.2 | 129.2 (-7.1%) | 128.4 (-7.7%) | 128.3 (-7.8%) |
| E2g | 146 | 138.8 (-5.0%) | 138.0 (-5.5%) | 138.3 (-5.3%) |
| mean | | -7.0% | -7.7% | -6.9% |

The NCrystal 4.4.6 column is phonondb lowered by the 0.81 cm-1 of its
shift. All calculations are about 7% soft at the zone centre against the
frequencies measured at 77 K (Table I of Asawa 1968), far more than the
0.5 cm-1 (0.4%) accuracy stated for the closest pair. PBEsol puts the cell
volume 2.6% below the measured one. The Born charges do not change the g
modes.

Richman et al. 1963 (Table VIII) assign 11 of the levels of LaBr3 they
found at 4.2 K to zone centre modes, tentatively (the others are an
overtone, a combination and one level without assignment). Against the
nearest mode of the assigned representation (cm-1):

| Level | Richman 1963 | Assignment | phonondb | Materials Project |
| --- | --- | --- | --- | --- |
| nu1 | 39.0 | Bg | 67.3 (-42.1%) | 73.2 (-46.7%) |
| nu2 | 68.2 | E2g | 74.1 (-7.9%) | 72.3 (-5.7%) |
| nu3alpha | 92.1 | E2g | 74.1 (+24.4%) | 72.3 (+27.3%) |
| nu4 | 97.1 | Bg | 124.6 (-22.1%) | 73.2 (+32.7%) |
| nu5 | 115.1 | E1u | 113.8 (+1.1%) | 112.9 (+1.9%) |
| nu5alpha | 110.5 | E2u | 103.6 (+6.6%) | 102.0 (+8.3%) |
| nu6 | 126.1 | E1u | 133.3 (-5.4%) | 132.2 (-4.6%) |
| nu6alpha | 126.9 | E1g | 115.5 (+9.9%) | 115.6 (+9.8%) |
| nu7 | 131.1 | Ag or E2g | 129.2 E2g (+1.4%) | 133.5 Ag (-1.8%) |
| nu8 | 139.5 | Bu | 156.5 (-10.8%) | 155.4 (-10.2%) |
| nu11 | 166.9 | Bu | 156.5 (+6.7%) | 155.4 (+7.4%) |

(percentages measured/calculated - 1, E1u against the transverse modes,
NCrystal 4.4.6 is the phonondb column lowered by 0.81 cm-1). The u levels,
E1g and nu7 are within 11%, in both directions, but the Bg level nu1
lies 42% (phonondb) and 47% (Materials Project) below the lowest Bg mode,
nu4 lies between the two Bg modes of each calculation (22% below the
upper one of phonondb, 33% above the lower one of the Materials Project),
and the E2g level at
68.2 cm-1 is 18% below the E2g line at 83 cm-1 that Asawa measured
directly by Raman scattering (at 77 K, where the modes are softer, not
harder, than at 4.2 K). Vibronic sidebands also weigh the whole Brillouin
zone, not only its centre. So the assignments do not test the curves, and
the Raman lines remain the test. Neither calculation is favoured: both
miss the same levels.

![Dispersion](results/plots/dispersion.svg)

### Heat capacity

Cv per mol LaBr3 of the candidates against the Cp of Rycerz et al. 2004,
and the ratio of the candidates to the proposed curves:

![Heat capacity](results/plots/heatcapacity.svg)

At 298.15 K the measured Cp is 102.40 J/(K mol), above the classical limit
3NR = 99.77, while the candidates give 97.36 to 97.40 (-4.9%). Cp - Cv = T
V beta^2 K with the measured expansion (beta = 2 x 28.1e-6 + 7.5e-6 =
63.7e-6/K), Vm = 74.64 cm3/mol and the Reuss bulk modulus of mp-23263
(22.65 GPa) is 2.04 J/(K mol). The measured Cp exceeds Cv plus that term
by 3.0 J/(K mol) (2.9% of Cp): the quasi-harmonic term leaves out
intrinsic anharmonicity (T/theta about 1.5 at 298 K, with the limiting
Debye temperature of 196 K of phonondb), the PBE bulk modulus may be low
(PBE puts the cell volume 2.2% above the measured one), and the
calorimetry may be high. The data do not tell these apart. Cp -
Cv exceeds the differences between the candidates at every measured
temperature, and the heat capacity plot of the validation page reaches
1050 K only to show the measurement. At 1000 K, Cv/Cp - 1 = -14.6% (Cp 116.6 J/(K
mol), near melting). The candidates differ by up to 8% at 10 K, 3% at 20 K, 1%
at 50 K and by less than 0.1% above 250 K: without calorimetry below room
temperature the heat capacity can not choose. The harmonic entropy at
298.15 K (173.6 to 174.5 J/(K mol)) is below the estimate of Konings and
Kovacs (177.1), which is not a measurement.

### Total cross sections

Data file and proposed file at 293.15 and 20 K, and the ratio of the parts
other than Bragg diffraction:

![Cross sections](results/plots/xs.svg)

The cross section without Bragg diffraction changes by at most 0.6% (at
1 Aa, 293.15 K), the coherent elastic cross section at 293.15 K by +1.6%
at 1 Aa and +0.2% at 4 Aa. Absorption (29.7 barn per LaBr3 at 25.3 meV)
exceeds scattering (27.4 barn bound).

### Element data

NCrystal element data of La and Br (free atoms at 293 K) against measured
total cross sections:

![Elements](results/plots/elements.svg)

NCrystal/measured from 0.03 to 0.3 eV and 0.3 to 3 eV: La metal of Endo et
al. 2023 0.895 and 0.915, Shwe et al. 1967 0.905 and 0.870, Havens and
Rainwater 1952 0.864 and 0.964. At 0.1 eV both modern sets give 15.6 to
15.8 barn, NCrystal 14.05 barn (coherent length 8.24 fm, incoherent 1.13
barn, absorption 8.97 barn). Above 3 eV the measured cross section has the
La-138 resonance at 3 eV and falls to 7.4 to 7.9 barn at 20 eV (below the
La-139 resonance at 72 eV), while the free atom is 9.8 barn. Br: liquid
bromine (Egelstaff and Taylor 1950) 1.011 and 0.997, Koester et al. 1981
0.973 at 1.26 eV. The La data of NCrystal are about 10% low against two
independent measurements, which would make the total cross section of
LaBr3 about 3% low at thermal energies. This is a matter of the element
data, not of this file (`open.json`).

## Validation

The validation page (`results/datalib/`) is written for the proposed file,
with the Materials Project curves as an extra data file:

- heat capacity: Rycerz et al. 2004 (DSC, 298 to 1058 K, their fit every
  25 K). No measurement below room temperature exists, so the plot can
  not separate the candidates, which the comment says, with the Cp - Cv
  estimate.
- phonon spectra: no measurement (`no_data_reason`).
- phonon dispersion: the six Raman modes of Asawa 1968 at Gamma, with the
  branches of phonondb (tied to the data file) and of the Materials
  Project (tied to the extra data file), and the vibronic levels with
  assignments of Richman et al. 1963 (on request).
- displacements of La and of Br (msd): Ueq of Krämer et al. 1989,
  crystal 1 shown, crystal 2 on request, 293 K assumed.
- anisotropic displacements of La and of Br (uij): the components of
  both crystals (crystal 2 on request), the Br plot with `max_shown` 8
  (four curves and four measured components).
- Not shown: entropy (only estimates exist), total cross sections (no
  LaBr3 data in EXFOR).

## Open issues

- Measured displacements: the two X-ray refinements of Krämer et al.
  1989 differ by a factor of about 3 and disagree with the calculations
  in the shape (c above the mean). A neutron refinement, with little
  absorption, would settle both. None was found.
- Heat capacity below room temperature, a phonon spectrum or elastic
  constants of LaBr3 would test the low-energy part of the curves, where
  the candidates differ by up to 8% at 10 K. None was found. The
  vibronic levels of Richman et al. 1963 do not (tentative assignments,
  the lowest Bg 42 to 47% below both calculations).
- Element data of La (about 10% low at thermal energies, see above).

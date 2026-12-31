# Be3N2_sg206_BerylliumNitride

Full review (see `docs/process.md`) of Be3N2_sg206_BerylliumNitride.ncmat,
alpha-Be3N2 in the cubic anti-bixbyite structure (Ia-3, 80 atoms per cell).
`results/Be3N2_sg206_BerylliumNitride.ncmat` is the file of NCrystal 4.4.6,
unchanged. A candidate with the same structure and VDOS curves, the uij of
phonondb and a corrected header is in
`output/Be3N2_sg206_BerylliumNitride.ncmat`, proposed in `open.json`. The
validation page (`results/datalib/`) is written for that candidate.

## Summary

- **Structure**: correct. Cell (8.14518 Aa), positions and density (2.7066
  g/cm3) are those of the X-ray powder refinement of Reckeweg et al. 2003 at
  293 K (COD 7222775), at equivalent representative positions for Be and N1.
  The candidate lists the positions of the CIF file.
- **Phase range wrong**: the header says 0 to 2470 K (the melting point of
  NIST-JANAF). Alpha-Be3N2 transforms into hexagonal beta-Be3N2 at 1450(50) C,
  about 1720 K (Wriedt and Okamoto 1987, Table 3, assessing Eckerlin and
  Rabenau 1960, who give 1400 C). Not a quick fix (no error of cell, density
  or positions), so corrected only in the candidate.
- **uij**: none in the file. None have been measured. phonondb mp-18337 (the
  force constants behind the VDOS curves) gives anisotropies of 0.20 (Be),
  0.19 (N1) and 0.31 (N2) at 293 K, the Materials Project mp-18337 the same
  within 0.004. The candidate adds the phonondb shapes. Effect: Bragg cross
  sections 0.09% rms (at most 0.26% of the mean), total cross section at most
  0.08%, at 293.15 K.
- **VDOS**: phonondb of 2018 through OCLIMAX (K. Ramic), grid from 31.5 to 134
  meV, E^2 below. Kept: against the calorimetry of Furukawa and Reilly 1970 it
  is the closest candidate from 150 to 315 K and in the entropy at 298.15 K
  (Cv/Cp-1 -3.1%, -2.0%, -2.2% at 150, 200, 298.15 K, S -3.2%), ahead of
  phonondb mp-18337 itself (-5.1%, -3.2%, -2.8%, S -4.8%) and of the force
  constants of the Materials Project mp-18337 (pheasy, with Born charges:
  -3.8%, -2.6%, -2.6%, S -3.6%). The calorimetry of Justice 1969 on another
  sample gives the same order. Less an estimate of Cp - Cv (0.9% of Cp at
  298.15 K, from NIST-JANAF at 1000 K), the file is within Justice's 1% from
  250 to 310 K (-0.6% at 298.15 K). Below 100 K all candidates are far below
  the measured Cp (20 K: file -37%, phonondb -55%, Materials Project -34%),
  the Materials Project being closest there. Justice confirms this from 40 to
  100 K (1 to 5% below Furukawa and Reilly), so it is not a fault of one
  sample: the calculations are too stiff at low energy (Debye temperature of
  the measured heat capacity 1200 to 1230 K from 20 to 70 K, of the curves
  1380 to 1560 K at 25 K). No candidate agrees with the measurements within their
  uncertainty (0.5 to 1%). The total cross sections of the three differ by
  at most 0.3% at 293.15 K.
- **Header** (candidate only): title as agreed in `docs/titles.md`, phase
  range, full structure reference with journal and DOI (the title copied from
  COD has its spacing, 'Mg3 N2', 'Ca  Mg2 N2'), no tool name
  (ncrystal_onlinedb2ncmat), dead phonondb address replaced by the NIMS entry,
  OCLIMAX with its two authors (Kolesnikov is not one) and no line over 80
  characters, the upper end of the VDOS grid rounded from 17 to 6 digits (a
  change of 3e-7 of the grid step), the heat capacity and entropy of the
  curves against the calorimetry.
- **Element data**: NCrystal's free N and Be agree with EXFOR from 0.5 to 10
  eV: N2 gas +0.2% (Melkonian, 11150004, 7 points) and -0.9% (Harvey,
  13728002, 62 points), Be metal -0.3% (Harvey, 13733002, 58 points). The
  capture cross section of Be in NCrystal (7.6 mb) is probably about 9% low
  (8.3 mb), which does not matter here (absorption of N: 1.9 b).

## Review of the existing file

Structure: COD 7222775 (Reckeweg, Lind, Simon and DiSalvo 2003, Z. Naturforsch.
B 58, 159, X-ray powder Rietveld refinement, Cu K-alpha1, 293(2) K, 5.9(7) wt%
BeO in the sample, Rp 6.00%, Rwp 7.54%, R(F^2) 10.11%) has a=8.14518 Aa, Be
(48e) at (.3865, .1465, .3758), N1 (24d) at (.9785, 0, 1/4), N2 (8b) at (1/4,
1/4, 1/4). The file has Be at (.1135, .1465, .6242) and N1 at (0, 1/4, .4785),
positions of the same orbits: its Bragg cross sections are those of the CIF file
loaded with the same dynamics (mean difference 0.05%, from the uij of the
candidate only). Table 2 of the paper prints x(N1) = 0.9784(4), COD 0.9785: a
difference of a quarter of the uncertainty, of no consequence, kept as in the
file. The density, 2.7066 g/cm3, follows from the cell (paper: 2.707). The COD
entry gives Uiso 0 for all sites (in UPSTREAM_ERRORS.md): the paper has Be
0.0156(10) Aa^2 and N1 = N2 constrained to 0.0114(11) Aa^2 (see Dynamics).

mp-18337 is cited as compatible and is: its relaxed CIF (a=8.1275 Aa, 0.2%
smaller) gives Bragg cross sections 1.2% (mean absolute) from those of the file.
The phonondb entry is at a=8.1183 Aa (PBEsol, 0.3% smaller than measured), the
pheasy calculation of the Materials Project at a=8.1161 Aa.

Phase range: 2470 K is the melting point of NIST-JANAF Be-061 (2473 K, a table
of the alpha phase only, while Wriedt and Okamoto give congruent melting at 2200
C). Eckerlin and Rabenau 1960 found that alpha-Be3N2 transforms slowly into
hexagonal beta-Be3N2 above 1400 C, and did not see the reverse transformation.
Wriedt and Okamoto 1987 assess the polymorphic transformation at 1450(50) C
(their Table 3). Furukawa and Reilly 1970 quote 1400 C. The AFLOW prototype page
of beta-Be3N2 gives 1270 C, citing Wriedt and Okamoto: that is the allotropic
transformation of Be metal in the same table (1270(6) C), a misreading. The
candidate says "from 0 to about 1720K".

Header, against `docs/ncmat_style.md`: see the Summary. None of these is an
error of the data apart from the phase range, so the file stays as it is until
the maintainer decides (`open.json`).

## Sources

- COD 7222775 (CC0), Materials Project mp-18337 (CC BY 4.0): CIF, the force
  constants of its pheasy phonon calculation (primitive cell of 40 atoms,
  2x2x2 supercell of 320 atoms) and its Born charges and dielectric tensor
  (`input/mp-18337_born.json`, written by `scripts/fetch.py` from the phonon
  document: epsilon 4.62, given as epsilon_static but used as the electronic
  one, as its value shows).
- phonondb mp-18337 (A. Togo, PBEsol, CC BY 4.0, force constants of the
  conventional cell of 80 atoms, no Born charges, no imaginary modes):
  https://mdr.nims.go.jp/datasets/0d487846-2d76-4a7e-8dfa-a44dac59b913
- G. T. Furukawa and M. L. Reilly 1970: heat capacity of alpha-Be3N2 by
  adiabatic calorimetry from 20 to 315 K, on a powder of 96.23 wt% Be3N2, 3.73
  wt% BeO and 0.04 wt% Be (corrected for the BeO and Be). The chemical
  analysis also found water, which would mean 2.72 wt% Be(OH)2: the authors
  set it aside as inconsistent with the other analyses, and did not correct
  for it. Smoothed Cp, S, H and G from 0 to 315 K in Table 4 (below 20 K
  extrapolated as a Debye function with theta 705 K, for 1 mol of Be3N2 as one
  oscillator unit), S(298.15 K) = 34.42(30) J/(K mol). Estimated uncertainty
  (50% odds) 1% below 100 K, 0.5% above. Table 4 from an independent
  transcription in `input/furukawa1970_table4.csv` (all 66 rows, checked for
  consistency of H, S and G with the integrals of Cp). The paper gives no
  table of the measured points, only deviation plots. All comparisons start at
  20 K, the lowest measured temperature.
- B. H. Justice 1969: heat capacity of alpha-Be3N2 by adiabatic calorimetry
  from 25 to 310 K, on a sample of 96.7% Be3N2, 2.7% BeO, 0.2% Be, 0.1% C and
  0.3% Fe (Brush Beryllium Co., cubic by X-ray powder pattern, p. 384),
  corrected for these impurities (3.5(5)% of the heat capacity, p. 385). 91
  measured points (Table I, three series) and smoothed Cp, S, H and G from 25
  to 310 K (Table II, 25 K extrapolated with a Debye T^3 law, no coefficient
  given), per mol of Be3N2 in cal (1 cal = 4.1840 J). Scatter within 0.5% of
  the smooth curve above 100 K, rising to 20% at 25 K, functions not better
  than 1%, S(298.15 K) = 8.17(10) cal/(K mol) = 34.18(42) J/(K mol) (p.
  386). Both tables from two independent transcriptions
  (`input/justice1969_table1.csv`, `input/justice1969_table2.csv`, written by
  `scripts/fetch.py`), rows checked on the page. Table II passes the
  consistency checks (S - (H-H0)/T = -(G-H0)/T within 0.001 cal/(K mol), Cp
  integrated against H and S within 0.05% from 100 K up).
- NIST-JANAF Be-061: Cp and S at 100 to 300 K from the calorimetry of
  Justice (a Dow Chemical report of 1967), as the JANAF text says, within
  0.2% of Justice 1969 Table II. Above 300 K used only for the estimate of
  Cp - Cv (see Dynamics).
- O. Reckeweg et al. 2003, Table 2: Uiso of Be 0.0156(10) Aa^2, of N1 and N2
  constrained to one value, 0.0114(11) Aa^2 (from an independent transcription
  in `input/reckeweg2003_table2.csv`), 3.6 (Be) and 3.8 (N) times the msd of
  the file at 293 K, 3.6 and 3.8 times those of the Materials Project, 3.7 and
  4.0 times those of phonondb.
- H. A. Wriedt and H. Okamoto 1987 (phase diagram assessment) and P. Eckerlin
  and A. Rabenau 1960 (Z. Anorg. Allg. Chem. 304): phase range.
- EXFOR (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''`, any energy):
  `'\bBE3N2\b'` and `'BE.{0,3}3.{0,3}N.{0,3}2'` find only MeV data (Morgan
  1964 and Tucker 1969, 14.8 MeV inelastic, Templon 1985, 11 to 17 MeV
  elastic), `'BERYLLIUM NITRIDE'` and `'BE.?NITRIDE'` nothing. The triage also
  searched `'BE3-N2'`, `'NITRIDE'`, `'4-BE-CMP'` and `'7-N-CMP'` (only Bilpuch
  1961, N total from a Be3N2 sample at 0.1 to 0.85 MeV). So no cross section
  plot on the validation page. Element data checked with 11150004, 13728002
  (N2 gas) and 13733002 (Be metal).
- Searched (OpenAlex, Crossref) without finding any measurement: inelastic
  neutron spectra, phonon dispersion, Raman or infrared spectra, elastic
  constants, thermal expansion or temperature-dependent diffraction of
  alpha-Be3N2. Only DFT studies exist (Be3X2 elastic constants, monolayers).
  Douglas and Payne 1969 (J. Res. NBS 73A, 471,
  https://doi.org/10.6028/jres.073A.036, enthalpy from 273 to 1200 K, open
  access) is not used: far above where harmonic Cv and Cp can be compared.

## Structure

Ia-3, Be on 48e (site symmetry 1), N1 on 24d (.2.), N2 on 8b (.-3.). The
candidate keeps the cell and the positions of COD 7222775, as listed in the CIF
file. Bragg cross sections of the candidate, the file of NCrystal, the COD CIF
file and the relaxed mp-18337 (all with the dynamics of the candidate):

![Structures compared](results/plots/structures.svg)

**uij** (none measured: the refinement behind the file gives only Uiso, and no
other refinement was found). From phonopy at 293 K, principal values (Aa^2) and
anisotropy (max-min)/Ueq:

| | Be | N1 | N2 |
| --- | --- | --- | --- |
| phonondb mp-18337 | 0.00362 0.00440 0.00444, 0.198 | 0.00255 0.00276 0.00308, 0.188 | 0.00259 0.00259 0.00347, 0.306 |
| Materials Project mp-18337 | 0.00374 0.00452 0.00458, 0.195 | 0.00264 0.00285 0.00320, 0.192 | 0.00270 0.00270 0.00362, 0.308 |
| phonondb at 20 K, anisotropy | 0.170 | 0.158 | 0.249 |

N2 is elongated along the 3-fold axis [111], N1 most along [001] (normal to its
2-fold axis [100], with U23 negative), Be along two nearly equal axes. The two
calculations agree in shape and signs. The uij obey the site symmetry (N1: U12 =
U13 = 0, N2: U11 = U22 = U33 and U12 = U13 = U23), written with
`review.symmetrised_uij`. The structure factor check (`compare.check_uij`) gives
9e-14 for the uij as listed, 0.53 with the off-diagonal components negated. All
sites are above the threshold `matutils.ANISO_THRESHOLD` (0.05), so the
candidate has uij for all. Their effect is small: Bragg cross sections change by
0.09% rms (largest 0.26% of the mean) at 293.15 K and 0.07% rms at 20 K, the
total cross section by at most 0.08%.

`scripts/phonons.py` matches the settings of phonopy (other origin and hand) to
the CIF positions (largest deviation 0.07 Aa, from the relaxed positions), for
the bcc primitive cell of the Materials Project with its own matching function
(it passes the conventional cell to `phonons.analyse`). Rerun after the fix of
`phonons.analyse` for rotated settings (December 2026): uij, principal values
and axes unchanged for both calculations.

## Dynamics

### Candidates

- **File** (NCrystal 4.4.6, kept in the candidate): phonondb mp-18337 of 2018
  through OCLIMAX (K. Ramic), grid 31.5 to 134 meV (0.75 meV steps), E^2
  below. msd at 293.15 K Be 0.00435, N 0.00297 Aa^2, mean energies Be 77.85, N
  76.34 meV. Its peaks are those of the phonondb entry of today (see the VDOS
  plot), more broadened.
- **phonondb mp-18337**, analysed with phonopy (`scripts/phonons.py`): partial
  and per-axis VDOS (Gaussian smearing, element curves on a symmetry-reduced
  25x25x25 mesh of the primitive cell), uij at 293 and 20 K (9x9x9 mesh, kept
  small for memory). msd of its curves at 293.15 K Be 0.00420, N 0.00286 Aa^2
  (phonopy on the 9x9x9 mesh 0.00416, 0.00282), mean energies 78.30 and 76.76
  meV.
- **Materials Project mp-18337** (pheasy force constants, supercell of 320
  atoms, with its Born charges), analysed in the same way. No imaginary modes.
  msd of its curves at 293.15 K Be 0.00437, N 0.00302 Aa^2, mean energies
  78.10 and 76.72 meV.

![VDOS](results/plots/vdos.svg)

Below 31.5 meV (where the file has only its E^2 extension) the curves hold Be
1.52% and N 2.12% of the modes (file), 1.30% and 1.91% (phonondb), 1.64% and
2.44% (Materials Project), and 12.8% and 16.8% of the msd at 293 K (file), 10.1%
and 14.2%, 13.8% and 19.4%. So the E^2 extension of the file is close to the
calculated spectrum of the larger Materials Project supercell, while phonondb
(force constants from a single 80-atom cell) has fewer low energy modes.

### Against the measurements

Harmonic Cv/Cp-1 and S/S_meas-1 against Table 4 of Furukawa and Reilly 1970
(uncertainty 1% below 100 K, 0.5% above, 0.9% for S(298.15 K)) and against
Table II of Justice 1969 (another sample, functions within 1%, S(298.15 K)
within 1.2%):

| | file | phonondb | Materials Project |
| --- | --- | --- | --- |
| 20 K | -36.9% | -54.7% | -33.6% |
| 30 K | -35.5% | -51.4% | -31.6% |
| 50 K | -26.8% | -37.5% | -21.0% |
| 70 K | -16.6% | -23.2% | -13.0% |
| 100 K | -8.1% | -11.8% | -7.6% |
| 150 K | -3.1% | -5.1% | -3.8% |
| 200 K | -2.0% | -3.2% | -2.6% |
| 298.15 K | -2.2% | -2.8% | -2.6% |
| 298.15 K, Cp less Cp - Cv (0.94%) | -1.3% | -1.9% | -1.7% |
| S(298.15 K) | -3.2% | -4.8% | -3.6% |
| Justice, 40, 50, 70, 100 K | -29, -25, -13, -6.6% | -43, -36, -20, -10.4% | -24, -19, -8.9, -6.1% |
| Justice, 150, 200, 250, 298.15 K | -2.8, -1.6, -1.5, -1.5% | -4.8, -2.9, -2.3, -2.2% | -3.6, -2.3, -2.0, -2.0% |
| Justice less Cp - Cv, 200, 250, 298.15 K | -1.3, -0.8, -0.6% | -2.6, -1.7, -1.3% | -2.0, -1.4, -1.0% |
| Justice, S(298.15 K) | -2.5% | -4.1% | -2.9% |
| Debye temperature at 0 K | 1721 K | 2173 K | 1218 K |
| Debye temperature of Cv at 25, 50, 100 K | 1405, 1360, 1191 K | 1558, 1434, 1207 K | 1381, 1326, 1189 K |
| msd 293.15 K, Be / N (Aa^2) | 0.00435 / 0.00297 | 0.00420 / 0.00286 | 0.00437 / 0.00302 |
| msd 20 K, Be / N (Aa^2) | 0.00336 / 0.00221 | 0.00332 / 0.00219 | 0.00336 / 0.00221 |

Measured Debye temperatures (per atom, of Cp, Cp - Cv being negligible
there): Furukawa and Reilly 1205, 1213, 1226 and 1157 K at 20, 30, 50 and 100
K, the points of Justice 1230 K on average from 40 to 70 K (1179 to 1356 K).

![Heat capacity](results/plots/heatcapacity.svg)

![Debye temperatures at low temperatures](results/plots/debye.svg)

![Heat capacity and phonon energies from the entropy](results/plots/thermo.svg)

**The two calorimetries.** The points of Justice (Table I) are 0.7% below
Furukawa and Reilly on average from 100 to 310 K (standard deviation 0.6% and
0.3% in the ranges 100 to 200 K and 200 to 310 K), 3.2% below from 50 to 100 K
(2.3%) and 1.2% below from 40 to 50 K (13.8%). That is within the uncertainty
of Justice (1%) above 100 K and a little beyond it below. Below 40 K his ten
points are 36% below on average, with a standard deviation of 23% (25.29 K:
0.0251 against 0.0898 J/(K mol)), more than the 20% scatter he states at 25 K,
and their Debye temperatures (1213 to 1843 K) rise as T falls, which a heat
capacity of a solid does not do in this range. At 25 K the sample gave 1% of
the heat capacity of the calorimeter (p. 385). Furukawa and Reilly state 1%
there. So below 40 K Justice decides nothing, from 40 K up he confirms
Furukawa and Reilly on another sample, of another composition (2.7% BeO
against 3.7% BeO and a possible 2.7% Be(OH)2).

**Cp - Cv.** No thermal expansion or bulk modulus of Be3N2 has been measured.
It is estimated as A T Cp^2 (the Grueneisen relation with a constant
Grueneisen parameter and bulk modulus), with A from the Cp of NIST-JANAF Be-061
at 1000 K (123.61 J/(K mol), 6.5% above the harmonic Cv of the file there):
0.94% of Cp at 298.15 K (0.82% or 1.03% with A from 1200 or 800 K), 0.35% at
200 K, 0.03% at 100 K. This counts all anharmonicity at 1000 K as Cp - Cv, so
it is an upper estimate if the intrinsic anharmonicity raises Cp. It adds
0.15 J/(K mol) (0.44%) to the entropy at 298.15 K.

**Near room temperature.** All candidates are stiffer than both calorimetries
say. At 298.15 K the entropy of Furukawa and Reilly means phonon energies on
average 0.9% (file), 1.3% (phonondb) and 1.0% (Materials Project) too high.
From 150 K up the file is closest, by 0.4 to 0.8 points in Cv and 0.4 points
in S, against both. Less the estimate of Cp - Cv, the file is within the
uncertainty of Justice from 250 to 310 K (-0.6% at 298.15 K) and 0.8 points
outside that of Furukawa and Reilly (-1.3%), the Materials Project -1.0% and
-1.7%, phonondb -1.3% and -1.9%. The entropy at 298.15 K of all three is
beyond the uncertainty of both (file -2.5% and -3.2%, less 0.44% from Cp -
Cv), from the deficit at low temperature.

**Below 100 K** the deficit grows to 34 to 55% at 20 K against Furukawa and
Reilly, far beyond the uncertainty, and Justice confirms it from 40 to 100 K
(file -25% at 50 K). The measured Debye temperature stays near 1200 to 1230 K
from 20 to 70 K, while that of the curves is 1381 (Materials Project) to 1558
K (phonondb) at 25 K: the calculations have too few modes at low energy. The
Materials Project force constants come closest from 20 to 100 K (the largest
supercell, and a Debye temperature at 0 K of 1218 K, from its acoustic
branches near Gamma), the file's E^2 extension next (1721 K at 0 K), phonondb
(an 80-atom supercell, poor acoustic branches, 2173 K) is far off. With two
samples of different impurities agreeing, the deficit is a property of
Be3N2, not of the impurities of one sample.

The displacements measured by Reckeweg et al. (X-ray powder, 293 K) are 3.6
times (Be, 0.0156(10) Aa^2) the msd of the file, the N value is constrained (N1
= N2), so neither is used (`docs/process.md`: no constrained values, and Uiso of
light atoms from X-ray powder data next to a 5.9 wt% BeO side phase, with no
absorption correction stated, are not a measurement of the thermal motion). An
msd of 0.0156 Aa^2 for Be at 293 K would need phonon energies about half those
which reproduce the measured entropy. No other displacements, spectra or
dispersion were found.

![msd](results/plots/msd.svg)

### Choice

The VDOS curves of the file are kept (`docs/process.md`: keep unless shown wrong
or clearly worse). No candidate agrees with the calorimetry within its
uncertainty at all temperatures. The file is closest where the material is used
(150 to 315 K and the entropy at 298.15 K, against both calorimetries, and
within that of Justice from 250 K up after Cp - Cv), the Materials Project force
constants below 100 K, and phonondb is worst everywhere. For what matters in simulations, the three are
equivalent: msd at 293 K within 3.5% (file and Materials Project within 0.4%
(Be) and 1.7% (N)), total cross sections at 293.15 K within 0.32% (phonondb) and
0.08% (Materials Project) of the file from 0.5 to 12 Aa, 0.09% at 20 K, msd at
20 K within 1.2% (zero-point motion). The low temperature deficit, confirmed by
Justice 1969, matters for the heat capacity below 100 K more than for neutron
scattering: the Materials Project curves, 6 points closer at 50 K, change the
total cross section at 20 K by at most 0.08%. An adjusted (softened) curve is
not proposed (`docs/process.md`: a last resort).

Total cross sections of the file of NCrystal 4.4.6 and of the candidate (same
curves, uij added):

![Total cross sections](results/plots/xs.svg)

## Validation

The validation page is written for the candidate
(`output/Be3N2_sg206_BerylliumNitride.ncmat`) as the data file of the material,
as it would be published. The alternatives are extra data files with the same
structure, uij and header: phonondb
(`Be3N2_sg206_BerylliumNitride_phonondb.ncmat`) and the Materials Project
(`Be3N2_sg206_BerylliumNitride_mp.ncmat`).

- Heat capacity: Furukawa and Reilly, Table 4, 20 to 315 K, and the 91 points
  of Justice 1969 (Table I, 25 to 310 K, extra). `xmax` 315 K, the end of the
  measurements: Cp - Cv is only estimated (0.9% at 298.15 K, lowering all
  curves alike), which the comment says. The Debye temperatures (README plot)
  have no plot kind on the website: the comment gives their numbers.
- Entropy: Furukawa and Reilly, Table 4, and Justice, Table II (30 to 310 K,
  extra).
- Phonon spectra: no measurement (`no_data_reason`).
- No msd or uij plot: the only measured displacements (Reckeweg et al.) are
  not usable (see Dynamics). No cross section plot: no Be3N2 data in EXFOR
  below 0.1 MeV.

Missing: any neutron measurement of Be3N2 (cross sections, spectra),
displacements, elastic constants, thermal expansion, a heat capacity below 20 K.

## Upstream errors

For UPSTREAM_ERRORS.md (by the manager):

- COD 7222775: x of N1 0.9785, Table 2 of the paper 0.9784(4) (a quarter of
  the uncertainty). Uiso 0 already listed.
- AFLOW prototype encyclopedia, beta-Be3N2: transformation of alpha to beta at
  1270 C citing Wriedt and Okamoto 1987, whose Table 3 has 1450(50) C for it
  (1270 C is the alpha to beta transformation of Be metal).
- Justice 1969, reference (2): "Echerlin, P., Rabinan, A." for P. Eckerlin and
  A. Rabenau (Crossref, https://doi.org/10.1002/zaac.19603040313).

## Open issues

- The candidate (header, phase range, uij, positions as in the CIF file): for
  the maintainer (`open.json`). Its changelog is in `material.toml`, it needs a
  patchid.
- All candidates are too stiff below 100 K (heat capacity 20 to 55% low at 20
  to 50 K, confirmed by two samples). A calculation with better converged
  acoustic branches would be the remedy, not practical here (see Own
  calculation).

## Own calculation

None: the cell of 80 atoms (40 in the primitive cell) needs supercells of 320
atoms for converged acoustic branches, beyond what is practical here.

## References

- O. Reckeweg, C. Lind, A. Simon and F. J. DiSalvo, Z. Naturforsch. B 58
  (2003) 159, https://doi.org/10.1515/znb-2003-0124, COD 7222775.
- G. T. Furukawa and M. L. Reilly, J. Res. Natl. Bur. Stand. A 74 (1970) 617,
  https://doi.org/10.6028/jres.074A.049
- B. H. Justice, J. Chem. Eng. Data 14 (1969) 384,
  https://doi.org/10.1021/je60042a033
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem. Ref.
  Data Monograph 9 (1998), table Be-061, https://doi.org/10.18434/T42S31
- H. A. Wriedt and H. Okamoto, Bull. Alloy Phase Diagrams 8 (1987) 136,
  https://doi.org/10.1007/BF02873199
- P. Eckerlin and A. Rabenau, Z. Anorg. Allg. Chem. 304 (1960) 218,
  https://doi.org/10.1002/zaac.19603040313
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-18337,
  https://mdr.nims.go.jp/datasets/0d487846-2d76-4a7e-8dfa-a44dac59b913
- A. Jain et al., APL Materials 1 (2013) 011002,
  https://doi.org/10.1063/1.4812323 (Materials Project), mp-18337,
  https://www.materialsproject.org/materials/mp-18337
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569

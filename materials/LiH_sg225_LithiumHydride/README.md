# LiH_sg225_LithiumHydride

## Summary

- **Lattice parameter of LiH**: a=4.0834 Aa at room temperature (NASA TM
  X-483, Smith and Miser 1963) instead of 4.0735 Aa, the cell of LiD from
  the cited COD 2102764 (Wu et al. 2007). Density from 0.7811 to 0.7754
  g/cm3, Bragg edges 0.24% longer in wavelength (first edge (111) from
  4.704 to 4.715 Aa).
- Header: cell source (with the agreeing X-ray value of Anderson et al.
  1970), the wrongly worded note on the H/D swap replaced
  (LiD entry listed as compatible `[with D->H]`), melting point 962K
  (NIST-JANAF 961.8K, was 960K), dead phonondb address replaced, OCLIMAX
  authors corrected, tool name dropped, note that both sites are cubic.
- VDOS curves unchanged. At 20K they reproduce the measured H dynamics
  (INS) very well (moments within 1%, both optical peaks of the digitised
  spectrum within 0.8 meV), but their msd of H and Li from 93 to 293K are 12-21%
  above the neutron diffraction values of Vidal and Vidal-Valat 1986
  (whose H value at 93K is itself 9% below the INS value at 20K). The
  phonondb curves are within 8% of those (Li at 293K -12%), but fit the
  heat capacity and entropy worse, and the rise of the Li msd with
  temperature worse. A third candidate, the shell model IV of Verble 1967
  fitted to the measured phonons of 7LiD at 300K, gives LiH Cv within
  1.3% and S within 1% of NIST-JANAF and Li msd within 7%, but its H band
  is 3 to 4% below the INS at 20K (upper peak 10.8 meV low). With 7Li and D masses, phonondb is 4.3% above the
  measured 7LiD branches on average (acoustic +5.3%, C11 +37%). **Decision
  for the maintainer**: keep the curves, or use those of phonondb
  (`output/LiH_sg225_LithiumHydride_phonondb.ncmat`) or of the shell model
  (`output/LiH_sg225_LithiumHydride_shellmodel.ncmat`).
- No measured total cross sections of LiH were found in EXFOR.

## Review of the existing file

The old file cites COD 2102764 (Wu et al., Acta Cryst. B 63 (2007) 63),
a refinement of LiD, a minor phase in a multiphase sample of Li4Tt2D
(D Uiso 0.28, temperature not stated), with a=4.0735 Aa. It says
"followed by swapping natural hydrogen for deuterium", the reverse of what
was done (D replaced by H). LiH has a slightly larger cell than LiD
(isotope effect, about 0.01 Aa):

| Source | a [Aa] |
| --- | --- |
| COD 2102764 (Wu et al. 2007, LiD, old file) | 4.0735(10) |
| COD 1010895 (Zintl and Harder 1935, LiH) | 4.085(1) |
| COD 9008668 (Wyckoff 1963, LiH) | 4.0271 |
| NASA TM X-483 (Smith and Miser 1963), from Messer 1960, who cites Staritzky and Walker 1956 | 4.0834(5) |
| NASA TM X-483, Table II-IV, 25C (density 0.775 g/cm3) | 4.083 |
| Anderson et al. 1970, Table 1, 7LiH at 25C (X-ray powder) | 4.0829 |
| same, natural Li by their a0 = A mu^-1/2 + B (A=0.0523 Aa, Table 2) | 4.0830 |
| same, 7LiH at -190C (83K) | 4.0657 |
| Vidal and Vidal-Valat 1986, Table 1, 7LiH single crystal, 293K | 4.0752(11) |
| mp-23703 (Materials Project) | 4.0172 |
| phonondb mp-23703 (PBEsol) | 3.9762 |

The NASA compilation (read in the original, OCR of the scan: the
"4.0834+-0.0005" is garbled there but its table gives 4.083 at 25C) is
used. It agrees with the 4.085(1) of COD 1010895 read as Aa, but
Staritzky and Walker 1956 (Anal. Chem. 28, 1055) quote Zintl and Harder
as 4.093 Aa, so the COD value is probably in kX units (listed in
UPSTREAM_ERRORS.md, the 1935 paper not checked). The value of COD
9008668 is 1.4% below all measurements of LiH and even below LiD (listed
in UPSTREAM_ERRORS.md, book not checked).

Anderson et al. 1970 (J. Phys. Chem. Solids 31, 613) measured natural LiH
and LiD by X-ray powder diffraction (Cr Ka, back reflections) at -190 and
25C, converted the cells to 7LiH and 7LiD with a0 = A mu^-1/2 + B (mu the
reduced mass), and measured 6LiH, 6LiD and 7LiD up to 240C by flotation
densities. Their 7LiH cell at 25C, 4.0829 Aa (4.0830 Aa for natural Li),
is 0.01% below that of the file. With their mean expansion of 7LiH from
-190 to 25C, 19.8(4)e-6/K, and from 25 to 140C, 37.4(4)e-6/K (Table 3),
it is 4.0821 to 4.0825 Aa at 293K, 0.02 to 0.03% below the file. No
uncertainties of the cells are given. The isotope effect is small at room
temperature: 6LiH is 0.05% larger than 7LiH, 7LiD 0.33% smaller.

Vidal and Vidal-Valat 1986 (Table 1, single crystals on a neutron
diffractometer, from the 2theta of selected reflections, agreeing with
their X-ray study) give smaller cells: 7LiH 4.0752(11) Aa "at 300K" (the
measurements are at 293K), 4.0647(12) at 160K and 4.0609(11) at 93K,
7LiD 4.0615(10), 4.0515(11) and 4.0447(12) Aa. Their 7LiH value is 0.20%
below that of the file, about 7 of their standard deviations. They note
that their cells are smaller than those of Smith and Leider 1968, whose
crystals had an excess of Li, which enlarges the cell. The isotope effect
of 7Li against natural Li is much smaller (Anderson et al.: 6LiH and 7LiH
differ by 0.05% at 25C). The file keeps 4.0834 Aa (Bragg edges 0.2%
longer than with 4.0752 Aa): a powder value which agrees with Zintl and
Harder and with the X-ray powder value of Anderson et al. within 0.03%,
while a single crystal setting has a larger uncertainty in the absolute
cell. Vidal and Vidal-Valat are also 0.17% below Anderson et al. at 293K
(interpolated), and 0.12% below them at 83 to 93K (7LiH, 4.0609(11) Aa at
93K against 4.0657 Aa at 83K).

Melting point: 961.8K in NIST-JANAF (table H-014), the file said 960K.

## Sources

- COD 2102764, 1010895, 9008668 (CC0), mp-23703 (CC BY 4.0).
- R. L. Smith and J. W. Miser, Compilation of the properties of lithium
  hydride, NASA TM X-483 (1963), https://ntrs.nasa.gov/citations/19720066808
  (public domain): lattice constant and density (read in the original).
- phonondb mp-23703 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/adb9283f-09c8-4d2a-b40c-1a0a5b5229f1
- Materials Project phonon DOS of mp-23703.
- NIST-JANAF table H-014 (LiH, crystal), Cp and S per mol of LiH.
- J. Boronat, C. Cazorla, D. Colognesi and M. Zoppi, Phys. Rev. B 69
  (2004) 174302, arXiv:cond-mat/0403322 (read in the arXiv version): their
  INS of LiH at 20K (msd, mean kinetic energy and Einstein energy of H),
  their extrapolation to 20K of the H msd of Vidal and Vidal-Valat, and
  the H-projected DOS Z_H of Fig. 2 (p. 22, 60 to 156 meV, natural Li,
  TOSCA-II), digitised by a script from the vector drawing (two
  independent readings within 0.001 meV and 0.003% of the peak), in
  `input/boronat2004_fig2.csv`.
- J. P. Vidal and G. Vidal-Valat, Acta Cryst. B 42 (1986) 131: cells
  (Table 1), U (Table 2) and B (Table 4, LINEX and iterative Fourier) of
  Li and H in 7LiH at 93, 160 and 293K and of Li and D in 7LiD at 83, 160
  and 293K, by neutron diffraction on single crystals, in
  `input/vidal1986_tables1-2-4.csv` (with the B of Calder et al. as they
  quote them, the same as in the original).
- R. S. Calder, W. Cochran, D. Griffiths and R. D. Lowde, "An X-ray and
  neutron diffraction analysis of lithium hydride", J. Phys. Chem. Solids
  23 (1962) 621, https://doi.org/10.1016/0022-3697(62)90522-X: B of Li and
  H in natural LiH at room temperature (no value stated, taken as 293K),
  Table 1 (p. 623, in `input/`): neutron Bragg intensities of a single
  crystal (15 reflections, extinction corrected, Li 1.22(10), H 1.83(6)
  Aa^2), elastic incoherent scattering of a powder (H 1.79(4) Aa^2, free
  of extinction), H combined 1.80(3) Aa^2, and X-rays (Li 1.01(2) Aa^2,
  the weighted fits of Table 3, 1.001 to 1.081 Aa^2 depending on the form
  factor of Li, with the outer reflections deviating towards the neutron
  value, p. 627). The X-ray value is not used: it depends on the form
  factor and has no correction for thermal diffuse scattering, which
  lowers B.
- J. L. Anderson, J. Nasise, K. Philipson and F. E. Pretzel, "Isotopic
  effects on the thermal expansion of lithium hydride", J. Phys. Chem.
  Solids 31 (1970) 613, https://doi.org/10.1016/0022-3697(70)90195-2:
  cells of 6LiH, 7LiH, 6LiD, 7LiD and 7LiT at -190, 25, 140 and 240C
  (Table 1) and mean expansion coefficients (Table 3), in `input/`. The
  isotope order of the cells reverses at 240C for LiH and at 140C for
  LiD, against the trend the paper describes, within the accuracy of
  flotation. Not all ratios of Table 4 follow from Table 3 (alpha_H/alpha_D
  for 7Li: 19.8/24.8 = 0.798, printed 0.805).
- V. J. Haerkoenen, "On the breakdown of the Born-Oppenheimer
  approximation in LiH and LiD", J. Phys.: Condens. Matter (2026),
  https://doi.org/10.1088/1361-648X/ae3a2c (read in the arXiv version
  2312.07411v3): DFT (PBE, DFPT phonons) at its relaxed cell, 4.003 Aa,
  2% below the measured one. msd of H per direction 0.0221 Aa^2 at 293K
  (p. 6) and 0.0203 Aa^2 at 20K (0.217 bohr^2 in three dimensions, p. 9).
  No VDOS or msd of Li in numbers.
- J. L. Verble, "Lattice dynamics of lithium hydride", Los Alamos
  Scientific Laboratory report LA-3750 (1967), https://doi.org/10.2172/4506438
  (read in the scan): phonon frequencies of a single crystal of 7LiD
  measured by coherent inelastic neutron scattering (triple axis, 300K,
  a0=4.0693 Aa, uncertainties 3 to 5%, abstract) along [z00], [0zz] and
  [zzz] (Tables 1 to 3, pp. 41-42), four shell models fitted to them
  (Table 4, p. 55) and their elastic constants and eps_inf against the
  measured C11, C44 (unpublished, S. P. Marsh) and eps_inf (Table 5,
  p. 57), all in `input/`. The model of `ncdataprep.rocksalt` with the
  parameters of Table 4 gives C11, C12, C44 and eps_inf of Table 5 within
  0.5% for all four models, with alpha in units of v (printed in 10^-24
  cm^3, a misprint). The
  shell-core constants k of Table 5 are half of what these parameters
  give (21.1 and 12.3 e^2/2v for models IV and III, printed 10.59 and
  6.15 e^2/2v): the printed values fit the unit e^2/v.
- EXFOR search (`ncdataprep exfor`): `'LIH|LI-H\b|LITHIUM.?HYDR|LI7H|LI6H'
  --process ''` (none), `'3-LI-CMP' --process ''` (none), `'1-H-CMP' '\bLI'`
  (none), `'HYDRIDE'` (109 subentries, Zr, Ti, Y and other hydrides, no
  LiH), `'LI.?H\b|LITHIUM' '(H|HYD)'` (64, none on LiH). No total cross
  section of LiH.

## Structure

Rock salt (Fm-3m), Li at (0,0,0), H at (0,0,1/2), a=4.0834 Aa. Bragg cross
sections of the structures compared (LiD cell with D replaced by H):

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curves of the file (phonondb of 2018 and OCLIMAX, by K. Ramic)
against the phonondb entry on NIMS MDR (analysed with phonopy,
`scripts/phonons.py`, no imaginary modes), the shell model IV of Verble
1967 (see the test against 7LiD below) and the total DOS of the Materials
Project:

![VDOS](results/plots/vdos.svg)

| | msd at 293.15K, file | phonondb curve | msd at 20K, file | phonondb | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- | --- |
| H | 0.02625 | 0.02268 | 0.02074 | 0.02006 Aa^2 | 107.2 | 108.7 meV |
| Li | 0.01692 | 0.01331 | 0.00817 | 0.00764 Aa^2 | 42.2 | 43.3 meV |

The curves agree in the optical band (H, 80-140 meV), which dominates the
H dynamics at low temperature. Measured moments of the H VDOS at 20K
(INS, Boronat et al. 2004) against those of the curves:

| | msd of H [Aa^2] | mean kinetic energy [meV] | Einstein energy [meV] |
| --- | --- | --- | --- |
| INS (20K), per direction | 0.0207(3) | 80(1) | 109.2(9) |
| file | 0.0207 | 80.4 | 108.5 |
| phonondb | 0.0201 | 81.5 | 110.0 |

(the paper gives the 3D msd, 0.062(1) Aa^2, divided by 3 here). Both
curves fit well, the file slightly better.

The spectrum itself (Z_H of Fig. 2 of Boronat et al., digitised by a
script from the vector drawing, `input/boronat2004_fig2.csv`, on the
absolute scale of the figure: Z_H is normalised to 1, eq. (1), p. 3),
against the curves of H broadened by the TOSCA-II resolution (Gaussian,
FWHM 1.6% of E: 1.6 meV at the lower optical peak, p. 13, within the 1.3
to 2.3% of p. 5). The digitised points give an Einstein energy of 109.1
meV and a mean kinetic energy of 79.7 meV, against 109.2(9) and 80(1) meV
in the text. From 60 to 156 meV (the optical bands, more than 97% of Z_H,
p. 12):

![Spectrum of H at 20.1 K](results/plots/h_spectrum.svg)

| LiH, Z_H at 20.1K | measured | file | phonondb | shell model IV |
| --- | --- | --- | --- | --- |
| area, 60 to 156 meV | 0.974 | 0.980 | 0.983 | 0.981 |
| mean energy [meV] | 109.1 | 108.7 | 109.9 | 105.0 |
| peak of the lower (TO) band [meV] | 98.7 | 99.5 | 103.8 | 101.4 |
| peak of the upper (LO) band [meV] | 128.1 | 128.2 | 129.9 | 117.3 |
| 5 / 50 / 95% of the area below [meV] | 83.9 / 104.0 / 137.8 | 89.5 / 104.2 / 130.0 | 89.0 / 105.8 / 131.8 | 85.9 / 102.6 / 126.1 |
| rms difference [1/meV] (of the measured peak) | | 0.0087 (27%) | 0.0081 (25%) | 0.0072 (22%) |

The file puts both peaks within 0.8 meV of the measured ones, phonondb
its lower peak 5.1 meV too high, the shell model its upper peak 10.8 meV
too low. The measured bands are much broader than all curves (the lower
peak half as high as that of the file), more than the resolution
explains: Boronat et al. ascribe this to the anharmonic dynamics of H
(p. 13, the TO band 5.1 meV wider than in the DDM13 lattice dynamics).
The rms differences are dominated by this width, so they favour the
broadest curve (the shell model) and do not rank the candidates. The
peak positions and the mean energy favour the curves of the file.

At room temperature the msd also depends on the acoustic band. The file
has more weight there, including noise below 10 meV (the first points of
its grid alternate between about 0 and 0.003 per eV), which raises its
msd at 293K by 16% (H) and 27% (Li) above phonondb.

Neutron diffraction on single crystals of 7LiH (Vidal and Vidal-Valat
1986, D9 at the ILL, corrected for absorption, extinction and thermal
diffuse scattering, msd = B/(8 pi^2) of their iterative Fourier method,
Table 4, which they prefer to their least squares refinement (LINEX, the
U of Table 2), whose B are within 1% and whose standard deviations are
used), and Calder et al. 1962 (natural LiH, room temperature, Table 1,
see Sources), against the curves (natural Li,
1.1% lighter than 7Li, which raises the msd by at most about 1%):

| | T [K] | measured [Aa^2] | file | phonondb |
| --- | --- | --- | --- | --- |
| H | 93 | 0.0188(2) | 0.0217 (+15.5%) | 0.0204 (+8.4%) |
| H | 160 | 0.0196(4) | 0.0229 (+16.8%) | 0.0209 (+6.4%) |
| H | 293 | 0.0217(2) | 0.0262 (+20.8%) | 0.0227 (+4.4%) |
| H, Calder (neutron) | 293 | 0.0228(4) | (+15%) | (-0.5%) |
| Li | 93 | 0.0081(1) | 0.0093 (+14.4%) | 0.0081 (-0.4%) |
| Li | 160 | 0.0096(3) | 0.0114 (+18.0%) | 0.0094 (-2.6%) |
| Li | 293 | 0.0151(2) | 0.0169 (+11.8%) | 0.0133 (-12.1%) |
| Li, Calder (neutron) | 293 | 0.0155(13) | (+9%) | (-14%) |
| Li, Calder (X-ray, not used) | 293 | 0.0128(3) | (+32%) | (+4%) |

![msd](results/plots/msd.svg)

The levels favour phonondb, the rise with temperature (set by the lowest
phonon energies) is mixed: from 93 to 293K the measured msd of Li rises
by 0.0070(2) Aa^2, that of the file by 0.0076 (+9%), that of phonondb by
0.0052 (-26%), while that of H rises by 0.0029(3) Aa^2, the file by
0.0045 (+55%), phonondb by 0.0023 (-21%). The diffraction values of H are
also inconsistent with the INS: at 93K they are 9% below the INS value at
20.1K (0.0207(3) Aa^2), though the msd can only rise with temperature, so
one of the two (or both) is off by at least that much (the extrapolation
to 20K of Boronat et al., 0.0186 Aa^2, grey in the plot, shows the same).
If the H values of Vidal and Vidal-Valat were 9% low throughout, the file
would be 6-11% above them and phonondb 0-4% below. The DFT of Haerkoenen
2026 (PBE, at a cell 2% too small) gives 0.0221 Aa^2 for H at 293K and
0.0203 Aa^2 at 20K, close to phonondb (0.0227 and 0.0201): like phonondb
it is made at a compressed cell, so it is no independent test of the
room temperature msd. Their 7LiD values
(not compared, the file being LiH) are Li 0.0075, 0.0086 and 0.0131
Aa^2, D 0.0139, 0.0149 and 0.0182 Aa^2 at 83, 160 and 293K (B of the
iterative method, Table 4).

Heat capacity and entropy against NIST-JANAF (per mol of atoms, 100 to
900K). The lower panel gives the change of all phonon energies which would
match the measured entropy, positive when the curves are too soft:

![Heat capacity and entropy](results/plots/thermo.svg)

| | Cv/Cp-1 at 100K | 200K | 298K | phonon energies from S at 200K | 298K | 500K |
| --- | --- | --- | --- | --- | --- | --- |
| file | -0.055 | -0.042 | -0.032 | -2.5% | -2.9% | -3.7% |
| phonondb | -0.140 | -0.067 | -0.046 | -6.6% | -6.3% | -6.5% |

The thermodynamic data prefer the file (more weight in the acoustic band),
the diffraction msd prefer phonondb. Cp-Cv and anharmonicity grow
quickly above 500K (Cp of JANAF reaches 31 J/(K mol atoms) at 900K). The
phonondb calculation is made at its PBEsol cell, 2.6% smaller than
measured, which makes its acoustic phonons stiffer. The phonondb variant
is `output/LiH_sg225_LithiumHydride_phonondb.ncmat`.

### Test against the phonons of 7LiD

Verble 1967 measured the phonon branches of 7LiD at 300K (Tables 1 to 3,
68 frequencies, 3 to 5% uncertainty) and fitted shell models to them and
to C11, C44 and eps_inf (Tables 4 and 5). No dispersion of LiH is
measured. The test assumes the same harmonic force constants for LiH and
7LiD (Born-Oppenheimer, mass scaling): the force constants of phonondb
and of model IV are diagonalised with the masses of 7Li and D
(`scripts/shellmodel.py`, `output/dispersion_7lid.json`) and compared
with the measured branches, and the model gives a VDOS of LiH with the
masses of Li and H (mesh 40^3). This neglects the cell differences (7LiD
0.33% smaller than 7LiH at 25C, Anderson et al.), anharmonic zero-point
effects, larger in LiH, and the temperature: the model holds for 300K,
the phonondb force constants for its compressed cell. Elastic constants
do not depend on the masses in this approximation, so those of the
branches compare directly with Table 5. Branches named by their
polarisation (Delta1 along [100], Delta5 normal to it, Sigma1 along
[011], Sigma3 along [100], Sigma4 along [01-1], not measured, Lambda1
along [111], Lambda3 normal to it):

![Dispersion of 7LiD](results/plots/dispersion.svg)

| 7LiD, calculated against measured | phonondb mean | rms | model IV mean | rms |
| --- | --- | --- | --- | --- |
| all 68 points | +4.3% | 6.0% | +0.1% | 2.5% |
| acoustic (36) | +5.3% | 7.5% | -0.1% | 3.2% |
| optic (32) | +3.2% | 3.5% | +0.3% | 1.5% |
| Delta5 (TA), 7 | +8.0% | 8.5% | +0.0% | 1.5% |
| Delta1 (LA), 6 | +9.2% | 9.2% | -0.1% | 0.8% |
| Delta5 (TO), 11 | +2.3% | 2.4% | +0.8% | 1.0% |
| Sigma3 (TA2), 5 | +5.7% | 5.8% | +1.8% | 2.3% |
| Sigma1 (LA), 5 | +6.2% | 6.3% | +0.7% | 2.0% |
| Sigma3 (TO2), 6 | +3.2% | 3.6% | +1.1% | 1.8% |
| Sigma1 (LO), 4 | +3.3% | 3.6% | +0.8% | 1.1% |
| Lambda3 (TA), 6 | +7.9% | 8.5% | -2.4% | 6.5% |
| Lambda1 (LA), 7 | -3.7% | 5.4% | -0.1% | 2.4% |
| Lambda3 (TO), 11 | +4.1% | 4.2% | -0.8% | 1.9% |

| 7LiD [10^11 dyn/cm^2] | C11 | C12 | C44 |
| --- | --- | --- | --- |
| measured (Table 5) | 6.26 | | 4.19 |
| model IV (Table 5) | 6.93 | 0.304 | 4.71 |
| model IV, slopes of the branches | 6.93 (+11%) | 0.30 | 4.72 (+13%) |
| phonondb, slopes of the branches | 8.60 (+37%) | 1.81 | 4.70 (+12%) |

The phonondb branches are too high, the acoustic ones most (+8 to +9%
along [z00]), as expected from its cell 2.6% too small. The fit of model
IV is no independent test (it is fitted to these points), but its LiH
curves are tested by the data on LiH. Its H band lies 4% lower than in
the file and phonondb (see the VDOS plot):

| LiH | file | phonondb | model IV | measured |
| --- | --- | --- | --- | --- |
| Cv/Cp-1, 100K | -0.055 | -0.140 | +0.013 | |
| Cv/Cp-1, 200K / 298K | -0.042 / -0.032 | -0.067 / -0.046 | -0.008 / -0.007 | |
| phonon energies from S, 298K / 500K | -2.9% / -3.7% | -6.3% / -6.5% | -0.5% / -1.1% | |
| msd H 20K | 0.0207 | 0.0201 | 0.0210 | 0.0207(3) (INS) |
| kinetic / Einstein energy of H, 20K [meV] | 80.4 / 108.5 | 81.5 / 110.0 | 77.7 / 104.8 | 80(1) / 109.2(9) |
| msd H 93 / 160 / 293K | +15.5 / +16.8 / +20.8% | +8.4 / +6.4 / +4.4% | +13.3 / +11.2 / +9.5% | Vidal |
| msd H 293K | +15% | -0.5% | +4.4% | 0.0228(4) (Calder) |
| msd Li 93 / 160 / 293K | +14.4 / +18.0 / +11.8% | -0.4 / -2.6 / -12.1% | +6.9 / +6.2 / -2.2% | Vidal |
| msd Li 293K | +9.5% | -13.9% | -4.2% | 0.0155(13) (Calder) |

Cp exceeds the harmonic Cv by thermal expansion: T V beta^2 K, with the
expansion of 7LiH of Anderson et al. (from -190 to 25C or 25 to 140C) and
a bulk modulus from the measured C11 and the C12 of model IV or of
phonondb, gives 0.9 to 4.5% of Cp at 200 and 298.15K, a range which
holds the Cv of the file and nearly that of model IV (0.7 to 0.8% below
Cp), so these temperatures do not decide. At 100K Cp-Cv is below 1.9% of
Cp, so model IV (Cv 1.3% above Cp) is 1.3 to 3.2% too high there, the
file 3.6 to 5.5% and phonondb 12.1 to 14.0% too low.

Low temperature heat capacity: with C12 unknown (Verble: no consistent
value measured), the measured C11 and C44 of 7LiD give a Debye
temperature at 0K of LiH of 1025 to 1122K for C12 from that of phonondb
(1.81) to that of model I (-1.47), 1080K with model IV. The harmonic Cv
of model IV gives 1151 and 1100K at 10 and 20K (1247 and 1336K at 5 and
2K, too coarse a mesh), phonondb 1095 to 1141K from 2 to 20K. The file
gives 668, 613 and 746K at 5, 10 and 20K: the noise of its first grid
points makes its Cv 3 to 6 times too large there.

Summary of the test: model IV is the best of the three for the
thermodynamic data and the Li msd, and its acoustic branches match 7LiD.
The file matches the INS spectrum of H at 20K, which model IV misses by
3% (kinetic energy) and 4% (Einstein energy), beyond the 1% uncertainty,
and by 10.8 meV in the peak of the upper optical band.
Whether that is the mass scaling, the temperature of the fit (300K) or
the model cannot be told from these data. No candidate is clearly better
in all tests, so the file keeps its curves (policy of this batch) and
the choice is left open (`open.json`).

## Validation

Old and new file, and the phonondb and shell model variants, at 293.15
and 77K. The Bragg
edges move by 0.24%. The phonondb curves change the scattering off the
Bragg peaks by less than 1.2% (0.5 to 8 Aa, 293.15 and 77K):

![Cross sections](results/plots/xs.svg)

No total cross section of LiH is in EXFOR. Delivered to ncrystal-datalib
(`results/datalib/`, written by `scripts/plots.py`): plots of the heat
capacity against NIST-JANAF H-014 up to 300K, of the entropy up to 900K,
of the msd of H against the INS value at 20.1K and the diffraction values
of Vidal and Vidal-Valat (93, 160 and 293K) and Calder et al. (293K,
neutron), without the extrapolation to 20K of
Boronat et al., with the measured moments of the H VDOS in its comment,
of the msd of Li against the same diffraction values, and of the phonon
spectra against the digitised Z_H of Boronat et al. (peak positions and
mean energies in its comment), with the phonondb and shell model
variants as extra data files (with the test against 7LiD in their
reasons), and the summary of `results/summary.md`. The spectrum of H is
measured only in a figure, so it was digitised (see Sources).

## Open issues

- Decision for the maintainer: VDOS curves of the file (20K moments and
  peak positions of the spectrum of H, rise of the Li msd), of phonondb (levels of the H msd from 93 to 293K)
  or of the shell model IV of Verble 1967 (heat capacity, entropy, Li
  msd, low temperature Cv, measured 7LiD phonons), see `open.json`.
- A measured dispersion or a temperature dependent INS spectrum of LiH
  itself would separate mass scaling from model errors.
- The cell: settled by Anderson et al. 1970 (X-ray powder, 7LiH 4.0829
  Aa at 25C, 0.01% below the file): 4.0834 Aa is kept, the single crystal
  value of Vidal and Vidal-Valat, 4.0752(11) Aa, is 0.17% low at 293K.
- A total cross section measurement of LiH (Li-7 enriched) would be a good
  validation of the H dynamics. None was found.

## References

- R. L. Smith and J. W. Miser, NASA TM X-483 (1963),
  https://ntrs.nasa.gov/citations/19720066808
- E. Zintl and A. Harder, Z. Phys. Chem. B 28 (1935) 478 (COD 1010895)
- H. Wu et al., Acta Cryst. B 63 (2007) 63,
  https://doi.org/10.1107/S0108768106046465
- J. Boronat, C. Cazorla, D. Colognesi and M. Zoppi, Phys. Rev. B 69 (2004)
  174302, https://doi.org/10.1103/PhysRevB.69.174302
- J. P. Vidal and G. Vidal-Valat, Acta Cryst. B 42 (1986) 131,
  https://doi.org/10.1107/S0108768186098476
- R. S. Calder, W. Cochran, D. Griffiths and R. D. Lowde, J. Phys. Chem.
  Solids 23 (1962) 621, https://doi.org/10.1016/0022-3697(62)90522-X
- J. L. Anderson, J. Nasise, K. Philipson and F. E. Pretzel, J. Phys.
  Chem. Solids 31 (1970) 613, https://doi.org/10.1016/0022-3697(70)90195-2
- J. L. Verble, Los Alamos Scientific Laboratory report LA-3750 (1967),
  Tables 1 to 5, https://doi.org/10.2172/4506438
- R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods, Phys.
  Rev. 131 (1963) 1030, https://doi.org/10.1103/PhysRev.131.1030
- V. J. Haerkoenen, J. Phys.: Condens. Matter (2026),
  https://doi.org/10.1088/1361-648X/ae3a2c
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-23703,
  https://mdr.nims.go.jp/datasets/adb9283f-09c8-4d2a-b40c-1a0a5b5229f1
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data, Monograph 9 (1998), table H-014,
  https://doi.org/10.18434/T42S31

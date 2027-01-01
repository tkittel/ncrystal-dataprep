# AlN_sg186_AluminumNitride

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, and nothing needs a quick
  fix.
- **Proposed, not applied** (`output/AlN_sg186_AluminumNitride.ncmat`,
  questions in `open.json`):
  - the VDOS curves of the phonondb calculation of mp-661 (PBEsol, with
    Born charges) as calculated with phonopy, instead of the curves made
    with OCLIMAX from the 2018 version of the same entry without Born
    charges. Harmonic Cv against the Cp of NIST-JANAF Al-071 at 100, 200
    and 298.15 K: file +13.7%, +4.6%, +1.9%, phonondb +7.9%, +2.7%,
    +1.0%. Harmonic entropy at 298.15 K: file 21.40, phonondb 20.80 J/(K
    mol AlN), against 20.14(21) (NIST-JANAF) and 20.89 (Sedmidubsky et al.
    2009). The msd at 293 K go down by 7% (Al) and 4% (N).
  - the structure cited from the single crystal refinement of Schulz and
    Thiemann 1977 (a = 3.110, c = 4.980 Aa, u = 0.3821(3), R = 0.015)
    instead of the DFT paper of Xu and Ching 1993, which used the same
    measured cell and u = 0.382. Bragg cross sections change by 0.01%.
  - uij of Al with the shape of phonondb at 293 K (anisotropy 0.088,
    measured 0.079), N isotropic (anisotropy 0.041, measured 0.045, both
    below `matutils.ANISO_THRESHOLD`).
  - a header following `docs/ncmat_style.md` and the agreed title of
    `docs/titles.md`, with the decomposition at about 2800 K from
    NIST-JANAF instead of 2770 K.
- An alternative with the force constants and Born charges of the
  Materials Project (`output/AlN_sg186_AluminumNitride_mp.ncmat`, pheasy)
  gives the same heat capacity and entropy within 0.2% and is shown as an
  extra data file. It is softer at low energy (E2(low) -7.7%, mean sound
  velocity -9.6%), closer for the LO modes (-1.6% and -1.4%, phonondb
  -2.5% and -2.3%).
- All DFT candidates are a little soft at low energy: the lowest Raman
  mode (E2) is 6.5% (phonondb) and 7.7% (Materials Project) below the
  measured one, and the mean sound velocity 7.0% and 9.6% below that of
  the elastic constants measured on a single crystal by Brillouin
  scattering (McNeil et al. 1993: 7.08(9) km/s, Debye temperature
  965(12) K). The transverse acoustic velocities of phonondb are 5 to 7%
  low, its longitudinal ones within 2.6%. The calorimetry does not settle a
  scaling (see Dynamics).
- The X-ray displacements of Schulz and Thiemann 1977 are 16% (Al) and
  25% (N) above phonondb, which the heat capacity rules out.

## Review of the existing file

Structure: COD 9011657 (AMCSD 0015171, from Xu and Ching 1993, Phys. Rev.
B 48, 4335), P6_3mc, a = 3.110, c = 4.980 Aa, u = 0.382, density 3.2633
g/cm3. The data file matches the entry, with the origin moved by c/2 (Al
at z = 1/2, N at 0.882). Xu and Ching computed electronic and optical
properties with the measured structure (their Table I): the refinement
behind these numbers is that of Schulz and Thiemann 1977 (single crystal
X-ray, a = 3.110(1), c = 4.980(1) Aa, u = 0.3821(3)). Other entries agree:
COD 9008860 (Wyckoff 1963, a = 3.111, c = 4.978 Aa, u = 0.385), COD
1010514 (Ott 1924, a = 3.113, c = 4.981 Aa, u = 0.38), the neutron powder
data of Nipko and Loong 1998 at 297 K (a = 3.112, c = 4.980 Aa, u =
0.382) and the X-ray data of Kroencke et al. 2008 at room temperature (a =
3.112, c = 4.981 Aa). mp-661 (DFT, a = 3.1286, c = 5.0170 Aa) is cited.

Header, against `docs/ncmat_style.md`:

- "Structure converted with ncrystal_onlinedb2ncmat from:" names a tool
  which no longer exists, and the structure is cited from a DFT paper
  instead of the diffraction study.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp) no longer answers. The
  entry is in the NIMS Materials Data Repository
  (https://mdr.nims.go.jp/datasets/ffea10fa-87bd-42ee-ae3c-aecfe5e0d7c9).
- The OCLIMAX reference has a third author (Kolesnikov): Crossref (doi
  10.1021/acs.jctc.0c00569) has only Y. Q. Cheng and A. J.
  Ramirez-Cuesta. No DOI.
- The title spells "Aluminum": `docs/titles.md` agrees on "Aluminium
  nitride (AlN, hexagonal, SG-186 / P6_3mc)".
- The phase range, 0 to 2770 K: the Gibbs energy of formation of
  NIST-JANAF Al-071 reaches zero just above 2800 K (-0.74 kJ/mol at 2800
  K, +21.4 at 2900 K), where AlN decomposes into Al vapour and N2 at 1
  bar. JANAF gives no transition in the crystal.
- Only mp-661 is listed as compatible: COD 9008860 also agrees.
- The VDOS grids start at 23.2 meV for both elements, with E^2 below, and
  the curves lack the LO-TO splitting (they end at 107.3 meV and have the
  peak of the unsplit longitudinal optical branches near 100 meV, as
  curves without Born charges): not stated.

None of these is an error of the data. The proposed file fixes all of
them.

## Sources

- COD 9011657, 9008860 and 1010514 (CC0), mp-661 (CC BY 4.0).
- H. Schulz and K. H. Thiemann 1977: single crystal X-ray refinement of
  AlN and GaN (automatic diffractometer, absorption corrected by Gaussian
  integration, isotropic extinction refined, R = 0.015 for AlN):
  lattice parameters (Table 1), z of N and the isotropic and anisotropic
  displacements U (isotropic refinement), U11 (= U22 = 2 U12) and U33
  (anisotropic refinement, Table 2, given x100), temperature not stated.
  Ueq = (2 U11 + U33)/3 is 0.00380 (Al) and 0.00447 Aa^2 (N), against U of
  the isotropic refinement 0.0038(2) and 0.0044(2). Not in COD. In `input/schulz1977.csv`.
- D. Sedmidubsky, J. Leitner, P. Svoboda, Z. Sofer and J. Machacek 2009:
  heat capacity of AlN from 2 to 300 K by relaxation calorimetry (PPMS) on
  a sintered pellet (the accuracy of the Cp is claimed not to exceed 3%,
  with caveats for porous samples), S(298.15 K) = 20.89 J/(K mol) and
  H(298.15 K) - H(0) = 3.992 kJ/mol (Table 1, no uncertainties printed).
  Their Cp is given only as a figure. In `input/sedmidubsky2009.csv`.
- NIST-JANAF table Al-071 (AlN, cr), Cp and S from 100 to 1000 K. Its text
  (scanned PDF of the 1998 edition, AlN on printed p. 129): Cp below room
  temperature from the adiabatic calorimetry of Mah, King, Weller and
  Christensen 1961 (U.S. Bureau of Mines RI 5716, 53 to 296 K), S(298.15
  K) = 20.14 +- 0.21 J/(K mol) based on S(50 K) = 0.0692 cal/(K mol), and
  the independent values of Demidenko et al. 1975 (55 to 330 K): S(298.15
  K) = 4.804 cal/(K mol) = 20.100 J/(K mol), H(298.15 K) - H(0) = 925
  cal/mol = 3.870 kJ/mol. In `input/janaf_Al-071_text.csv`.
- L. E. McNeil, M. Grimsditch and R. H. French 1993: Raman and Brillouin
  scattering at room temperature on an amber single crystal grown by
  sublimation-recondensation (343(17) ppm by weight of oxygen). Table II:
  the six Raman modes (252 and 660 cm^-1 E2, 614 A1(TO), 673 E1(TO), 893
  A1(LO), 916 E1(LO), all +-1.0 cm^-1, the silent B1 modes not seen).
  Table IV: the five elastic constants with their uncertainties (C11
  410.5(100), C33 388.5(100), C44 124.6(45), C12 148.5(100), C13 98.9(35)
  GPa), with the density 3.255 g/cm3 of the text (0.25% below the X-ray
  density of the cell, 3.2633). The temperature dependence and widths of
  the modes are only in figures. In `input/mcneil1993_table2.csv` and
  `input/mcneil1993_table4.csv`.
- M. Schwoerer-Boehning, A. T. Macrander, M. Pabst and P. Pavone 1999:
  phonon dispersion of AlN by inelastic X-ray scattering (resolution about
  9 meV, no error bars, temperature not stated) along Gamma-K-M-Gamma-A,
  in Fig. 2 only, together with their LDA calculation. Not digitised:
  `ncdataprep.digitise` traces curves, not markers, the points sit on the
  calculated lines, and the elastic constants and Raman energies of McNeil
  et al. already measure the acoustic slopes and the zone centre that
  decide between the candidates. The text calls the agreement of their
  calculation with the points remarkable, with minor discrepancies where
  close branches were not resolved.
- J. C. Nipko and C.-K. Loong 1998: generalised phonon density of states
  of AlN powder by inelastic neutron scattering (figure only), and their
  Table II: zone centre energies from the Raman data of McNeil et al. 1993
  (the same values in meV, rounded) and longitudinal and shear sound
  velocities of polycrystalline AlN from Gerlich et al. 1986 (10.1 and 6.3
  km/s). Its model column was fitted to the Raman energies, so it is not
  compared. In the text a Debye
  temperature at 0 K of 800 to 825 K from specific heat data. In
  `input/nipko1998.csv`.
- H. Kroencke, S. Figge, B. M. Epelbaum and D. Hommel 2008: lattice
  parameters of bulk AlN from 20 to 1210 K (open access, used for the room
  temperature cell only).
- phonondb mp-661 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/ffea10fa-87bd-42ee-ae3c-aecfe5e0d7c9
- Materials Project phonons of mp-661 (pheasy, CC BY 4.0): force
  constants fetched with `fetch.mp_force_constants`, Born charges and
  dielectric tensor with `fetch.mp_born` (applied by `phonons.load_mp`).
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'\bALN\b'`, `'AL-N\b'`, `'ALUMIN.*NITR'`, `'NITRIDE'`,
  `'13-AL-CMP'`, `'7-N-CMP'`. Hits: MeV data only (the N total cross
  section from AlN of Finlay 1993 in 13569004, the kerma of Schrewe 2000
  in 22507002 and 22507017, the elastic data of Petler 1985 in 12973003),
  and other compounds (11026036 is Al2O3, 23102006 AlMg3). No thermal
  cross sections of AlN.
- Not open access, not read: the Cp of Mah et al. 1961 (not available)
  and of Koshchenko et al. 1984 (from 5 K, papers_wanted of `open.json`).

## Structure

P6_3mc, Al at (1/3,2/3,0), N at (1/3,2/3,u). Bragg cross sections of the
structures, all with the dynamics of the file:

![Structures compared](results/plots/structures.svg)

| | a [Aa] | c [Aa] | u | density [g/cm3] | Bragg vs data file (mean, max) |
| --- | --- | --- | --- | --- | --- |
| COD 9011657 (data file) | 3.110 | 4.980 | 0.382 | 3.2633 | |
| Schulz and Thiemann 1977 (proposed) | 3.110 | 4.980 | 0.3821 | 3.2633 | 0.01%, 0.0% |
| COD 9008860 (Wyckoff 1963) | 3.111 | 4.978 | 0.385 | 3.2625 | 0.23%, 44% |
| COD 1010514 (Ott 1924) | 3.113 | 4.981 | 0.38 | 3.2564 | 0.29%, 93% |
| mp-661 (DFT) | 3.1286 | 5.0170 | | 3.2009 | 2.9%, 90% |
| phonondb mp-661 (PBEsol) | 3.1137 | 4.9832 | 0.3820 | | |

The large maxima are weak reflections near Bragg edges that move with the
cell or depend on u. The proposed file keeps the cell of the data file,
which is that of Schulz and Thiemann.

**uij** (Aa^2, before NCrystal scales them to the msd of the VDOS), from
phonopy at 293 K (`scripts/phonons.py`), site symmetry 3m (U22 = U11,
U12 = U11/2, U13 = U23 = 0), against Schulz and Thiemann:

| Site | phonondb U11, U33 | anisotropy | Materials Project | Schulz U11, U33 | anisotropy |
| --- | --- | --- | --- | --- | --- |
| Al | 0.00310, 0.00338 | 0.088 | 0.00310, 0.00346 (0.110) | 0.0037(2), 0.0040(2) | 0.079 |
| N | 0.00346, 0.00361 | 0.041 | 0.00348, 0.00370 (0.062) | 0.0044(2), 0.0046(4) | 0.045 |

Both find U33 > U11 on both sites, phonondb with ratios closer to the
measured ones. Al is above `matutils.ANISO_THRESHOLD` (0.05) and gets the
phonondb shape, N stays isotropic. In the Materials Project alternative
both sites are above the threshold and get uij. The uij of Al change the Bragg cross sections by 0.004% on
average (0.01% at most). Schulz and Thiemann note that the older
refinements of Sirota et al. found displacements two to three times larger
along c than normal to it, which neither the calculations nor their own
data support.

## Dynamics

The VDOS curves of the file come from phonondb (version of 2018-04-17)
through OCLIMAX (K. Ramic), without Born charges, and start at 23.2 meV.
They have more weight at low energy than phonopy gives for the same entry
(Al 3.1% and N 1.4% of the curves below 20 meV, against 2.3% and 1.1%).

Candidates (`scripts/phonons.py`, phonopy, no imaginary modes in any):

| | msd Al, N at 293 K [Aa^2] | mean energy Al, N [meV] | Cv/Cp-1 at 100, 200, 298.15 K | S at 298.15 K [J/(K mol AlN)] |
| --- | --- | --- | --- | --- |
| data file (NCrystal 4.4.6) | 0.00352, 0.00374 | 51.92, 74.86 | +13.7, +4.6, +1.9% | 21.40 |
| phonondb, with Born charges (proposed) | 0.00327, 0.00359 | 52.75, 75.58 | +7.9, +2.7, +1.0% | 20.80 |
| Materials Project (pheasy, with Born charges) | 0.00331, 0.00364 | 52.81, 75.55 | +8.1, +2.7, +0.9% | 20.82 |
| phonondb without Born charges (phonopy mesh sums) | 0.00319, 0.00351 | | +7.2, +2.7, +1.0% | 20.74 |
| measured | 0.00380(15), 0.00447(19) (Schulz 1977) | | (NIST-JANAF) | 20.14(21) JANAF, 20.10 Demidenko, 20.89 Sedmidubsky |

phonopy msd of phonondb on meshes of 15x15x9, 23x23x15 and 31x31x19
extrapolated in 1/mesh: Al 0.00326, N 0.00357 Aa^2 (the curves: 0.00327,
0.00359). The LO modes reach 111.0 meV (along a) and 107.9 meV (along c).

![VDOS](results/plots/vdos.svg)

### Heat capacity and entropy

Cv per mol of atoms against the Cp of NIST-JANAF Al-071 (divided by 2),
and the change of the phonon energies implied by the entropy:

![Heat capacity](results/plots/thermo.svg)

A harmonic Cv can not exceed Cp. The file has too much weight at low
energies (Cv 13.7% above Cp at 100 K). phonondb and the Materials Project
agree with each other within 0.2% and are much closer, but still 7.9%
above Cp at 100 K. H(298.15 K) - H(0): file 4.059, phonondb 3.975 kJ/mol,
against 3.871 (JANAF), 3.870 (Demidenko) and 3.992 (Sedmidubsky).

The measurements are not consistent with each other at the level of a few
percent: Sedmidubsky et al. find S(298.15 K) 3.7% above JANAF (more than
the 1% of JANAF, and close to the 3% claimed for their Cp), and phonondb
lies between them (+3.3% and -0.4%). A check, not proposed: the phonondb energies
scaled by 1.02 give Cv/Cp-1 of +3.4% at 100 K and S 0.3% above JANAF at
298.15 K. Scaled by 1.035 they bring Cv to Cp at 100 K (+0.2%) but S
1.8% below JANAF and 5.4% below Sedmidubsky. Scaling only the low
energies by the ratio of the E2(low) mode (x1.070 below 30 meV, x1.009
above 70 meV), about what the elastic constants ask for, gives Cv 3.6%
below Cp at 100 K and S 2.1% below JANAF at 298.15 K. No scaling fits all
three measurements, and the low temperature Cp behind JANAF (Mah et al. 1961)
and the Cp below 50 K of Koshchenko et al. 1984 could not be read
(`open.json`). The proposed file keeps phonondb as calculated.

Above 600 K Cv falls below Cp (-2.4% at 1000 K), from thermal expansion
and anharmonicity.

### Dispersion and sound velocities

![Dispersion](results/plots/dispersion.svg)

Zone centre energies (meV) against the Raman data of McNeil et al. 1993
(Table II, cm^-1 converted, +-0.12 meV):

| | E2(low) | B1 (silent) | A1(TO) | E2(high) | E1(TO) | A1(LO) | E1(LO) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| measured | 31.24 | | 76.13 | 81.83 | 83.44 | 110.72 | 113.57 |
| phonondb | 29.20 (-6.5%) | 67.27 | 75.44 (-0.9%) | 81.20 (-0.8%) | 82.52 (-1.1%) | 107.94 (-2.5%) | 111.00 (-2.3%) |
| Materials Project | 28.85 (-7.7%) | 66.91 | 76.83 (+0.9%) | 81.46 (-0.5%) | 83.81 (+0.4%) | 108.92 (-1.6%) | 112.01 (-1.4%) |

Sound velocities (km/s) of the elastic constants of McNeil et al. 1993
(Table IV, Brillouin scattering, with their density 3.255 g/cm3: along a
sqrt(C44/rho), sqrt(C66/rho) and sqrt(C11/rho), along c sqrt(C44/rho) and
sqrt(C33/rho)), against those of the calculations from the slopes at 0.01
r.l.u., and the Debye mean <1/v^3>^(-1/3) over directions (Christoffel
equations, errors from the constants varied within theirs):

| | along a (TA, TA, LA) | along c (TA, TA, LA) | Debye mean | Debye temperature |
| --- | --- | --- | --- | --- |
| measured (McNeil et al. 1993) | 6.19(11), 6.34(17), 11.23(14) | 6.19(11), 6.19(11), 10.93(14) | 7.08(9) | 965(12) K |
| phonondb | 5.75 (-7.0%), 5.95 (-6.2%), 10.94 (-2.6%) | 5.86 (-5.2%), 5.86, 10.91 (-0.1%) | 6.59 (-7.0%) | 898 K |
| Materials Project | 5.80 (-6.3%), 6.05 (-4.7%), 10.92 (-2.7%) | 5.50 (-11.1%), 5.50, 9.61 (-12.1%) | 6.41 (-9.6%) | 873 K |
| phonondb without Born charges | 5.43 (-12.2%), 5.94 (-6.4%), 10.95 (-2.5%) | 5.86 (-5.2%), 5.86, 12.88 (+17.9%) | 6.90 (-2.6%) | 940 K |
| polycrystal (Gerlich et al. 1986) | | | 6.94 | 946 K |

The E^2 parts of the VDOS curves below their first points give Debye
temperatures of 826 K (data file, from 23.2 meV), 862 K (phonondb) and 837
K (Materials Project): the curves start where the dispersion is no longer
linear, so these are lower than the sound velocities give. The
polycrystal velocities (10.1 and 6.3 km/s, quoted by Nipko and Loong)
average to 2% below the single crystal ones.

Without Born charges the longitudinal acoustic branch along c is far too
steep (+17.9%) and the LO-TO splitting measured by Raman is missing, so
its closer mean velocity is not a better result. With its Born charges
the longitudinal acoustic branch of the Materials Project along c is at
9.61 km/s, 12.1% below C33, which makes it the softest candidate.
phonondb gets both longitudinal velocities within 2.6%, while its
transverse acoustic ones are 5 to 7% low and its E2(low) mode (the
transverse acoustic branch folded back at A) 6.5% low: its low energy
modes are about 6% soft, which is in line with Cv 7.9% above the Cp of
JANAF at 100 K, but more than the 3.5% that would bring Cv to that Cp (see
above). The Debye temperature of 800 to 825 K from specific heat quoted by
Nipko and Loong is far below that of the elastic constants (965(12) K, at
room temperature) and of all candidates.

### Displacements

The only measured displacements are those of the X-ray refinement of
Schulz and Thiemann 1977 (temperature not stated, room temperature
assumed): Ueq Al 0.00380(15), N 0.00447(19) Aa^2.

![msd](results/plots/msd.svg)

They are 16% (Al) and 25% (N) above phonondb, and 8% and 20% above the
file. Displacements that large would need modes softer by about a tenth
(msd scales as 1/E^2 at room temperature), which would raise Cv far above
Cp below room temperature: the refined values are not purely thermal ones
(X-ray refinements often carry systematic errors in displacement
parameters, for example from the absorption and extinction corrections).
They are shown on the validation page with that comment.

## Validation

The proposed file against the file of NCrystal 4.4.6: the inelastic cross
section changes by -6.7%, -4.3% and -3.5% at 1, 4 and 10 Aa at 293.15 K,
and by -5.6%, -10.8% and -13.3% at 20 K. The cross section without Bragg
diffraction changes by at most 3.3% (at 1 Aa, 293.15 K), as absorption
and incoherent scattering of N dominate it at long wavelengths. The
coherent elastic cross section changes by +1.2% (1 Aa) and +0.3% (2 Aa)
at 293.15 K:

![Cross sections](results/plots/xs.svg)

No measured thermal cross sections of AlN (see Sources). AlN scatters
mostly coherently (N: 11.0 b coherent), so powder inelastic spectra test
the VDOS only weakly.

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file as the data file: plots of the
heat capacity against NIST-JANAF Al-071 up to 1000 K, of the entropy
against NIST-JANAF and the value of Sedmidubsky et al. 2009, of the msd of
Al and N and the uij of Al against Schulz and Thiemann 1977, of the phonon
dispersion against the Raman energies and the sound velocities of the
elastic constants of McNeil et al. 1993, with the branches of phonondb
and of the Materials Project, and of the phonon spectra (no measured data
in numbers), with the Materials Project alternative as an extra data
file, and the summary of `results/summary.md`. The sound velocities of
the polycrystal have no direction, so they are only in the comment of the
dispersion plot. The inelastic X-ray dispersion of Schwoerer-Boehning et
al. 1999 is not shown (Fig. 2 only, not digitised, see Sources).

## Open issues

- The proposed file (VDOS, structure reference, uij, header): decisions
  for the maintainer in `open.json`.
- phonondb is about 6% soft in the low energy modes (E2(low) -6.5%,
  transverse sound velocities -5 to -7% against the single crystal elastic
  constants of McNeil et al. 1993, Cv 7.9% above Cp at 100 K), but the
  calorimetry (JANAF against Sedmidubsky et al.) is not consistent enough
  to fix a scaling, and the scaling the spectroscopy asks for puts Cv 3.6%
  below the Cp of JANAF at 100 K. The Cp of Mah et al. 1961 (not
  available) and of Koshchenko et al. 1984 (papers_wanted) would help
  decide it.
- The measured displacements disagree with all candidates and with the
  heat capacity. No neutron diffraction refinement with displacements was
  found.

## References

- H. Schulz and K. H. Thiemann, Solid State Commun. 23 (1977) 815-819,
  https://doi.org/10.1016/0038-1098(77)90959-0
- Y.-N. Xu and W. Y. Ching, Phys. Rev. B 48 (1993) 4335,
  https://doi.org/10.1103/PhysRevB.48.4335, COD 9011657.
- D. Sedmidubsky, J. Leitner, P. Svoboda, Z. Sofer and J. Machacek, J.
  Therm. Anal. Calorim. 95 (2009) 403-407,
  https://doi.org/10.1007/s10973-008-9246-1
- J. C. Nipko and C.-K. Loong, Phys. Rev. B 57 (1998) 10550-10554,
  https://doi.org/10.1103/PhysRevB.57.10550
- L. E. McNeil, M. Grimsditch and R. H. French, J. Am. Ceram. Soc. 76
  (1993) 1132-1136, https://doi.org/10.1111/j.1151-2916.1993.tb03730.x
- M. Schwoerer-Boehning, A. T. Macrander, M. Pabst and P. Pavone, phys.
  stat. sol. (b) 215 (1999) 177-180,
  https://doi.org/10.1002/(SICI)1521-3951(199909)215:1<177::AID-PSSB177>3.0.CO;2-8
- H. Kroencke, S. Figge, B. M. Epelbaum and D. Hommel, Acta Phys. Pol. A
  114 (2008) 1193-1200, https://doi.org/10.12693/APhysPolA.114.1193
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), table Al-071.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-661,
  https://mdr.nims.go.jp/datasets/ffea10fa-87bd-42ee-ae3c-aecfe5e0d7c9
- Materials Project, mp-661, https://www.materialsproject.org/materials/mp-661
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569

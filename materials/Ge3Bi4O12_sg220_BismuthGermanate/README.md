# Ge3Bi4O12_sg220_BismuthGermanate

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, so there is no quick fix.
  The cell, a=10.524 Aa, is 0.05% above the precise room temperature
  values (10.5180 to 10.5193 Aa), so the density is 0.16% low.
- **Proposed, not applied**: the VDOS curves of phonondb mp-23560 (PBEsol,
  NIMS Materials Data Repository) with their energies below 5 meV scaled
  up by 1.19, tapering linearly to no change at 20 meV, plus the
  anisotropic displacements (uij) of O and Ge of the same calculation, the
  representative positions of COD 1536787 and a header following
  `docs/ncmat_style.md` (`output/Ge3Bi4O12_sg220_BismuthGermanate.ncmat`).
  The factor is the ratio of the Debye temperatures of the acoustic modes
  from the measured elastic constants (329 K) and from the sound
  velocities of phonondb (276 K). The end of the taper (20 meV) is fitted
  to the heat capacity of Popov et al. 2010 from 60 to 100 K. The
  proposed file is within -0.1 to +1.4% of that heat capacity from 60 to
  300 K, but above it by more than its stated 1% at 80 to 90 and 110 to
  150 K (up to +1.45% at 140 K, +1.56% with Cp - Cv), while Junod and
  Roulet 1984 lie 1.6 to 3.2% above Popov et al. It fits the X-ray
  displacements of Bi and Ge (2% above them at 293 K, O 14% above), and
  their rise from 220 to 480 K, not used in the fit, is 3 to 9% faster
  than measured. The validation page is written for this proposed file
  as the data file.
- No candidate agrees with all measurements within their uncertainties
  (see Decision below), so the choice is left to the maintainer.
- Alternative: the phonondb curves as calculated
  (`output/Ge3Bi4O12_sg220_BismuthGermanate_phonondb.ncmat`, an extra data
  file on the page). Its heat capacity is 5.8% above the measured one at
  60 K and its msd at 293 K are 29 to 38% above the X-ray values. The
  curves of NCrystal 4.4.6 (phonondb of 2018 through OCLIMAX) are softer
  still (8.2% at 60 K, msd 50 to 56% above).
- Sources with errors: Popov et al. 2010 print the elastic constants of
  Schweppe 1969 with c12 and c44 exchanged (their own sound velocities
  need the exchanged values), and their printed entropy S(T)-S(60 K)
  does not follow from their Cp at 80 K and from 180 to 290 K. Denisov et
  al. 2010 (DSC) give a heat capacity at 298 K 8% above the adiabatic
  calorimetry of Popov et al. (see Sources).
- Junod and Roulet 1984 (calorimetry from 100 to 360 K) lie 1.6 to 3.2%
  above Popov et al. 2010, so the heat capacity from 100 K up decides
  nothing: all three candidates are within -2.1 to +1.0% of it. The
  single crystal transmission of Parshin et al. 2023 from 7 to 260 K is
  in a figure only and not digitised, so it is not used. No heat capacity
  below 56 K was found, so no measured heat capacity tests the scaling
  directly.
- Header problems of the file, to fix with any change of it: see below.

## Review of the existing file

Structure: COD 1536787 (Radaev et al. 1990, Kristallografiya 35, 361,
neutron diffraction on single crystals, positions only, Uiso given as 0)
has a=10.524 Aa at 293 K. The file has the same structure: its Bragg
cross sections at 293.15 K are identical to those of the COD entry with
the dynamics of the file. Ge and O are written at other representative
positions than in the CIF file (Ge 0,1/4,3/8 for 3/8,0,1/4, O
.0377,.12332,.68049 for .06951,.12668,.2877), equivalent under the space
group, which matters only once uij are added. Density 7.0993 g/cm3 from
the cell. The phase range, 0 to 1323 K, is the melting point (1050 C).

Cell: precise room temperature values are 10.5187(2) Aa (NBS powder
pattern at 25 C with an internal Si standard, NBS Monograph 25 section
20, 1984, read in the original), 10.5180(5) Aa (mean over ten crystals of
Serebrennikova et al. 2026, with a calibrated diffractometer) and
10.5193(1) Aa (their single crystal refinement at 300 K). The file is
0.05% above them, so its density is 0.16% low: well below a quick fix.
Other values: 10.513(5) and 10.495 Aa (Table 1 of Fischer and Waldner
1982, neutron powder and an X-ray value they quote), 10.497(8) Aa (COD
1007142, Durif and Averbuch-Pouchot 1982) and 10.168 Aa at 7.3 GPa (COD
2017362). mp-23560 (PBE) has 10.506 Aa, the phonondb
entry (PBEsol) 10.469 Aa.

Header, against `docs/ncmat_style.md`:

- The title line, "Bismuth germanate, (BGO, Ge3(BiO3)4, ...", has a stray
  comma and the formula grouped as a bismuthate: the compound is an
  orthogermanate, Bi4(GeO4)3, of the eulytite type.
- "converted with ncrystal_onlinedb2ncmat" names a tool which no longer
  exists. The Radaev reference has no journal and only the first author.
- Reference [2] says "Ge3Bi3O12", and its phonondb address
  (phonondb.mtl.kyoto-u.ac.jp) no longer resolves. The entry is in the
  NIMS Materials Data Repository
  (https://mdr.nims.go.jp/datasets/95605119-d1d4-4788-9a00-73bb0b6ee38b).
- The OCLIMAX reference gives Kolesnikov as a third author (Crossref, doi
  10.1021/acs.jctc.0c00569, has only Cheng and Ramirez-Cuesta), and one
  line has 81 characters. No DOIs are given.
- COD 1007142, which agrees, is not listed as compatible.

The VDOS curves (phonondb of 2018 through OCLIMAX by K. Ramic) follow the
phonopy partial DOS of the same force constants within one grid step
(triage), but are softer at low energies: msd at 293 K of the file 0.01076
(Bi), 0.00828 (Ge) and 0.01809 Aa^2 (O), against 0.00952, 0.00710 and
0.01618 from the phonondb curves through NCrystal. All sites are
isotropic in the file, while O (site symmetry 1) is strongly anisotropic
in both the measurements and the calculation.

None of these is an error of the data that needs a quick fix, so the file
stays as it is until the maintainer decides on the proposal.

## Sources

- COD 1536787 (structure of the file), 1007142 and 2017362, and mp-23560
  (Materials Project, CIF and elastic tensor), fetched by
  `scripts/fetch.py`.
- phonondb mp-23560 in the NIMS Materials Data Repository (PBEsol, 1x1x1
  supercell of the conventional cell, 76 atoms, no Born charges, no
  imaginary modes).
- Serebrennikova, Shlegel and Gromilov, CrystEngComm 28 (2026) 130, doi
  10.1039/d5ce00563a: single crystal X-ray refinements (Mo Ka, crystal of
  about 50 microns, multi-scan absorption correction, extinction refined,
  R1 0.011 to 0.015) at ten temperatures from 140 to 480 K, with uij of
  all sites. The values are read from the CIF files of the supplementary
  data (CCDC 2388565 and 2428450 to 2428458,
  `input/serebrennikova2026_uij.csv`): their Ueq agree with Table S2. Each refinement has its own choice of
  representative positions and origin: `plots.py` moves the uij to the
  positions of the data file with the operations of the space group (no
  inversion needed). Also the cell and the thermal expansion
  (alpha = -4.369e-11 T^2 + 3.067e-8 T + 1.121e-6 1/K, 100 to 500 K),
  used for Cp - Cv.
- Popov, Moiseev, Shlegel and Ivannikova, Phys. Solid State 52 (2010)
  1855 (Russian original Fiz. Tverd. Tela 52 (2010) 1729), doi
  10.1134/S1063783410090118: adiabatic calorimetry with step heating on a
  crushed Czochralski crystal, 56 to 300 K, stated uncertainty 1%,
  smoothed values tabulated from 50 to 300 K (the row at 50 K, printed
  "90" and outside the range measured, is not used). Transcribed from the
  table on p. 1731 of the Russian original. The table also gives
  H(T)-H(60 K) and S(T)-S(60 K). H agrees with the integral of Cp within
  0.03 kJ/mol at every step, S does not: S(80 K) = 37.73 is 1.0 below the
  integral (probably a misprint for 38.73), the printed step from 170 to
  180 K is 32.4 against 16.4 J/(K mol), and from 180 to 290 K S is 10 to
  27 J/(K mol) above the integral, while S(300 K) = 389.3 agrees with it
  (389.5). Only Cp is used, and the entropy gained from 60 to 300 K is
  computed from it. They also quote the elastic constants of
  Schweppe 1969 (IEEE Trans. Sonics Ultrason. 16, 219) as c11 = 1.158,
  c12 = 0.436 and c44 = 0.270 x 10^11 N/m^2, and give from them the sound
  velocities vl = 4.0 and vS1 = vS2 = 2.5 km/s. With the density of
  7.110 g/cm3, vl = sqrt(c11/rho) = 4.04 km/s agrees, but
  vS = sqrt(c44/rho) is 1.95 km/s with the printed c44, and 2.48 km/s with
  c44 = 43.6 GPa: c12 and c44 are exchanged in the print. The elastic
  tensor of the Materials Project (PBE) for mp-23560, c11 = 108, c12 = 22
  and c44 = 40 GPa, supports the exchanged values. Schweppe 1969 itself
  is used only as quoted (see Open issues).
- Fischer and Waldner, Solid State Commun. 44 (1982) 657, doi
  10.1016/0038-1098(82)90575-0: Rietveld refinement of neutron powder
  diffraction at room temperature, Table 1 transcribed (column Ge/N, 43
  reflections, R_wp 0.108): B of Bi 0.43(8) Aa^2 (B of Ge and O
  constrained to one value, 0.69(5) Aa^2, not used).
- Morris et al., NBS Monograph 25 section 20 (1984), doi
  10.6028/NBS.MONO.25-20 (free at NIST): the cell.
- Junod and Roulet, J. Cryst. Growth 69 (1984) 138, doi
  10.1016/0022-0248(84)90020-4: adiabatic calorimetry with constant
  heating power on a 2.17 g single crystal (Harshaw, aluminised against
  radiation losses), 100 to 360 K. The points are in Fig. 1 only, with a
  cubic fit in J/(kg K) (Eq. 1, RMS deviation 0.3%, valid from 100 to
  360 K) and the specific heat at 20 C, 303(3) J/(kg K) (Table 1), both
  transcribed. The fit gives 302.5 J/(kg K) at 293.15 K and Debye
  temperatures of 463 and 666 K at 100 and 360 K (the text gives about
  460 and 670 K). Per mol Bi4Ge3O12 (1245.80 g) it is 2.5, 3.1, 3.0, 2.6
  and 1.6% above Popov et al. at 100, 150, 200, 250 and 300 K, beyond the
  1% stated by Popov et al. Nothing below 100 K.
- Denisov, Denisova, Irtyugo and Biront, Phys. Solid State 52 (2010)
  1362 (Russian original Fiz. Tverd. Tela 52 (2010) 1274), doi
  10.1134/S1063783410070073: DSC on single crystals from 400 to 1100 K,
  Eq. 1 (Cp = 408.79 + 86.20e-3 T - 26.77e5/T^2 J/(K mol)) and the table
  of Cp and Cv from 400 to 1000 K, transcribed. Eq. 1 gives 404.4
  J/(K mol) at 298.15 K, 8% above the 374.0 of Popov et al. at 300 K,
  while Cp - Cv from the expansion is only 1.1 to 1.3 J/(K mol): the fit
  is not valid at room temperature. Their Cv (from Cp with a Grueneisen
  constant of 1.18) at 500 K, 424.25, breaks the sequence (422.18, 424.25,
  445.47 at 400, 500, 600 K): the other rows imply one expansion
  coefficient, this one about three times it, probably a misprint for
  about 434.
- Parshin, Borisova, Glazkov, Dyuzheva-Maltseva and Em, Phys. At. Nucl.
  86 (2023) 1749, doi 10.1134/S1063778823080124: transmission of 1.67 Aa
  neutrons through 28 mm of a BGO single crystal from 7.3 to about 260 K.
  The total cross section is in figures only (Fig. 3), with a
  temperature independent excess of 16.9 b per Bi4Ge3O12 that the authors
  ascribe to absorbing impurities, and no correction for multiple
  scattering, which lowers the measured cross section (p. 1755). Their
  Table 1 compares model msd with "experimental" values that are the B of
  Fischer and Waldner 1982 converted (0.43 and 0.69 Aa^2 give 0.0054 and
  0.0087 Aa^2): not an independent measurement.
- Read, not used: Milenov et al., Mater. Sci. Eng. B 138 (2007) 35 (single
  crystal X-ray, no displacements given) and Grzechnik 2009 (COD 2017362,
  Uiso at 7.3 GPa only).
- EXFOR has no cross sections of Bi4Ge3O12 (searched for the compound,
  its names and the elements in compounds). The only neutron measurement
  found is the single crystal transmission of Parshin et al. 2023. No
  measured phonon dispersion or inelastic spectrum of BGO was found, and
  no heat capacity below 56 K (Crossref searched for the compound and its
  names with heat capacity and specific heat).

## Structure

The proposed file keeps the structure of the file (COD 1536787, a=10.524
Aa) and writes Ge and O at the representative positions of the CIF file,
to which the uij belong. Structures compared at 293.15 K, with the
dynamics of the file (`structures.svg`): COD 1007142 differs by 1.4% on
average in the Bragg cross section, mp-23560 by 3.5%, and COD 2017362 (at
7.3 GPa) by 11%.

![Bragg cross sections of the structures](results/plots/structures.svg)

## Dynamics

`scripts/phonons.py` runs phonopy on the phonondb force constants (11^3
mesh for the uij and msd, 25^3 for the VDOS, kept so that memory stays
below 1 GB, no imaginary modes). It finds the setting of phonondb against
the data file (`phonons.match_setting`), computes the VDOS per element,
the uij of the sites from 140 to 480 K, the msd per element on 9^3 to
13^3 meshes (extrapolated to 0.00917, 0.00688 and 0.01584 Aa^2 at 293 K
for Bi, Ge and O, while the curves through NCrystal give 3.8, 3.2 and 2.1%
more, from the E^2 extension below 2 meV and the smearing of the 25^3
mesh at low energies), the
sound velocities from the slopes of the acoustic branches, and the lowest
branches along [100], [110] and [111].

### Acoustic modes

| | c11 | c12 | c44 (GPa) | Debye temperature |
|---|---|---|---|---|
| Schweppe 1969, c12 and c44 exchanged | 115.8 | 27.0 | 43.6 | 329 K |
| Schweppe 1969 as printed by Popov et al. | 115.8 | 43.6 | 27.0 | 276 K |
| Materials Project mp-23560 (PBE) | 108 | 22 | 40 | 318 K |
| phonondb mp-23560 (from its sound velocities) | 118.3 | 73.6 | 37.0 | 276 K |

Sound velocities (m/s), measured (exchanged constants) against phonondb:
[100] TA 2476 against 2265, LA 4036 against 4050. [110] TA 2476 and 2499
against 1761 and 2265, LA 4022 against 4293. [111] TA 2491 against 1943,
LA 4017 against 4371. The phonondb calculation, made in a single
conventional cell of 10.47 Aa, has its transverse acoustic modes too soft
(by 9 to 29%) and c12 nearly three times the measured value. The Debye
temperatures are averages of v^-3 over directions and branches. That the
printed constants of Popov et al. give the same Debye temperature as
phonondb is a coincidence.

### The proposal

Heat capacity and msd point the same way: the phonondb curves are too
soft at low energies. `scripts/produce.py` scales the energies below
e1 = 5 meV by s = 329/276 = 1.19 (`phonons.warp`), tapering linearly to no
change at e2 = 20 meV, so that the acoustic modes have the Debye
temperature of the measured elastic constants. e1 is below the lowest
optical mode at Gamma (5.9 meV) and above most of the acoustic branches.
e2 was chosen with the heat capacity from 60 to 100 K: with e2 = 10 or
12 meV (e1 = 5 or 6 meV) the heat capacity at 60 K stays 4.6 or 3.8%
above the measured one, with 20 meV it is 0.6% above. So s comes from
the elastic constants alone, e2 from the heat capacity, and the rise of
the X-ray msd with temperature is an independent test. Variants
(`plots.variants`: Cv/Cp - 1 at 60 K, rise of the msd from 220 to 480 K
over the measured one for Bi, Ge, O):

| scaling | Cv/Cp - 1 at 60 K | msd rise / measured |
|---|---|---|
| none (phonondb) | +5.8% | 1.39, 1.39, 1.32 |
| 1.19 below 5 meV, to 1 at 10 meV | +4.6% | 1.09, 1.14, 1.13 |
| 1.19 below 6 meV, to 1 at 12 meV | +3.8% | 1.06, 1.12, 1.11 |
| 1.19 below 5 meV, to 1 at 20 meV (proposed) | +0.6% | 1.03, 1.09, 1.07 |
| 1.19 below 8 meV, to 1 at 20 meV | -0.5% | 1.01, 1.07, 1.05 |
| all energies x1.04 | +1.3% | 1.29, 1.28, 1.22 |

The uniform scaling by 1.04 fits the heat capacity about as well, but
not the msd: the error is in the low energy modes. After the scaling the
sound velocities (m/s, scaled phonondb against the measured elastic
constants) are, for TA, TA and LA: [100] 2695, 2695 and 4820 against
2476, 2476 and 4036, [110] 2095, 2695 and 5109 against 2476, 2499 and
4022, [111] 2312, 2312 and 5201 against 2491, 2491 and 4017
(`dispersion.svg`). So the transverse branches are 15% below to 9%
above the measured ones, and the longitudinal ones 19 to 29% above,
while unscaled phonondb has them right ([100] 4050 against 4036 m/s).
The scaling corrects the average of the acoustic modes, which is set by
the transverse ones, not each branch.

The linear taper of `phonons.warp` distorts the curves between e1 and
e2: it maps 10 to 20 meV onto 11.27 to 20 meV, with a slope of 0.747
just below 20 meV, so the VDOS there is raised by a factor 1.34 and
drops by the same factor at 20 meV. At e1 the slope falls from 1.19 to
1.127, a step of 1.056 in the density. Against phonondb at the same
energies the proposed Bi VDOS is 1.42, 1.91, 1.28 and 1.57 times higher
at 17, 18, 19 and 19.5 meV (Ge 1.32, 1.26, 1.15 and 1.43), as its
features shift into that band. These are artefacts of the chosen map,
not measured features. A smooth taper would avoid the steps, but would
need e2 to be chosen again.

![Lowest phonon branches against sound velocities](results/plots/dispersion.svg)

![VDOS curves](results/plots/vdos.svg)

### Displacements

phonopy gives O (site symmetry 1) one long principal axis, Ge (-4) a
moderate anisotropy (U11/U22 = 0.83, smaller along the -4 axis) and Bi
(.3.) an isotropic tensor (anisotropy 0.001). The X-ray refinements of
Serebrennikova et al. agree: at 300 K the principal values of O are
0.0043, 0.0082 and 0.0239 Aa^2 (phonopy at 293 K: 0.0071, 0.0095 and
0.0302), with the axes within 10 degrees from 220 to 480 K (32 degrees at
140 K and 19 at 180 K, where the measured anisotropy is lower). Ge has
U11/U22 of 0.71 to 0.89 (phonopy 0.83). Bi has a measured anisotropy of
0.02 to 0.09: U12 = U13 = U23 is -0.00004(7) Aa^2 at 260 K, -0.00013(7)
at 300 K and grows to -0.00035(7) at 480 K (displacements smaller along
the 3-fold axis), while phonopy gives 0.001 (harmonic, at any
temperature). At room temperature the measured anisotropy (0.055) is at
the threshold of `matutils.ANISO_THRESHOLD` (0.05) and only 2 standard
uncertainties, so Bi is left isotropic. The growth with temperature may
be anharmonic. The proposed file has the phonopy uij shapes of O and Ge at
293 K (Ge symmetrised to U22 = U33). `compare.check_uij` reproduces its
squared structure factors to 1e-13.

![Shapes of the uij](results/plots/uij.svg)

## Validation

Heat capacity (Popov et al. 2010, per mol Bi4Ge3O12): Cv/Cp - 1 at 60,
80, 100, 150, 200 and 300 K is +0.6, +1.0, +0.7, +1.2, +0.7 and -0.0% for
the proposed file, +5.8, +3.7, +2.3, +1.8, +1.0 and +0.1% for phonondb as
calculated, +8.2, +5.4, +3.4, +2.5, +1.4 and +0.3% for NCrystal 4.4.6. Cp
- Cv from the expansion and the elastic constants is 0.13 to 0.15, 0.55
to 0.65 and 1.10 to 1.31 J/(K mol) at 100, 200 and 300 K (0.3% at 300 K).
A harmonic Cv should stay below Cp, but every candidate exceeds it by
more than the stated 1% somewhere: the proposed file at 80 to 90 and 110
to 150 K (largest +1.45% at 140 K, +1.56% with Cp - Cv at K_T 62.5 GPa),
phonondb as calculated at 60 to 170 and 190 K (largest +5.80% at 60 K),
NCrystal 4.4.6 at 60 to 230 K (largest +8.20% at 60 K). From 60 to 100 K
the agreement of the proposed file is partly fitted (e2).
The entropy gained from 60 to 300 K is 392.2 (proposed), 396.0
(phonondb) and 399.0 J/(K mol) (NCrystal 4.4.6), against 389.3 from the
measured Cp.

The calorimetry of Junod and Roulet 1984 (values of their fit) is 1.6 to
3.2% above that of Popov et al. from 100 to 300 K. Against it,
(Cv + (Cp - Cv))/Cp - 1, with Cp - Cv as above (K_T 62.5 GPa):

| | 100 K | 120 K | 150 K | 200 K | 250 K | 300 K | 360 K |
|---|---|---|---|---|---|---|---|
| proposed | -1.7% | -1.5% | -1.7% | -2.1% | -1.8% | -1.3% | -0.8% |
| phonondb as calculated | -0.2% | -0.5% | -1.2% | -1.8% | -1.7% | -1.1% | -0.8% |
| NCrystal 4.4.6 | +1.0% | +0.4% | -0.5% | -1.4% | -1.3% | -0.9% | -0.6% |

The entropy gained from 100 to 300 K is 314.2, 315.7 and 317.4 J/(K mol)
for the three files, against 320.5 from Junod and Roulet and 312.0 from
Popov et al. So the two calorimetries disagree by as much as the
candidates differ above 100 K, and Junod and Roulet do not decide between
them. Read alone, they would favour the softer curves at 100 K (NCrystal
4.4.6 then exceeds Cp by 1.0%, within the 1% of Junod and Roulet), but
the proposed curves follow their shape best: from 100 to 250 K the ratio
stays within -2.1 to -1.5% for the proposed file, as a constant scale
error of either calorimetry would give, against -1.8 to -0.2% for
phonondb and -1.4 to +1.0% for NCrystal 4.4.6. The choice of the taper
(20 meV) rests on Popov et al. from 60 to 100 K, where only they
measured.

Above 400 K the candidates differ by less than 0.2%. Against the DSC of
Denisov et al. 2010 their Cv is 4.0 to 4.2% below Cp at 400 K, 2.5 to
2.8% at 500 and 600 K, and 6.3% at 1000 K, where the measured Cp (492.3
J/(K mol)) is above the classical limit of 3R per atom (473.9). Cp - Cv
from the expansion at 400 K is only about 1.5 J/(K mol) (0.4%), so this
data set, whose fit is 8% above the adiabatic calorimetry at 298 K, is
not used.

![Heat capacity](results/plots/heatcapacity.svg)

Displacements at 293 K against the X-ray Ueq (interpolated):

| | Bi | Ge | O |
|---|---|---|---|
| proposed | +2% | +2% | +14% |
| phonondb as calculated | +38% | +29% | +38% |
| NCrystal 4.4.6 | +56% | +50% | +54% |

The rise from 220 to 480 K over the measured one: proposed 1.03, 1.09,
1.07, phonondb 1.39, 1.39, 1.32, NCrystal 4.4.6 1.58, 1.63, 1.49. The
neutron B of Bi of Fischer and Waldner 1982, 0.43(8) Aa^2 (msd
0.0054(10) Aa^2), is 21% below the X-ray value at 293 K, and 1.6 sigma
below the proposed file (0.00705 Aa^2). The excess of O at 293 K is mostly
an offset (the fitted lines differ by 0.0010 Aa^2 at 0 K): X-ray Ueq of
light atoms beside heavy ones carry larger systematic errors.

![Mean squared displacements](results/plots/msd.svg)

Cross sections: the proposed file changes the total cross section of the
polycrystal by -2.1 to +0.7% below 6 Aa at 293 K (the coherent elastic
part by +28% at 1 Aa, through the Debye-Waller factor). Without Bragg
scattering, as in transmission through a single crystal away from
reflections, the candidates differ much more: 2.60 (proposed), 2.98
(phonondb) and 3.28 barn/atom (NCrystal 4.4.6) at 1 Aa and 293 K, 1.23,
1.43 and 1.58 at 2 Aa. The single crystal transmission of Parshin et al.
2023 at 1.67 Aa tests this through its rise with temperature, which cancels the
temperature independent excess of that sample. From 7.3 to 260 K the
total without Bragg scattering rises by 0.833 (proposed), 1.051
(phonondb) and 1.210 barn/atom (NCrystal 4.4.6), 15.8, 20.0 and 23.0 b
per Bi4Ge3O12. The measured rise is shown only in a figure (Fig. 3 of
the publication), not digitised, so it is not used as evidence.
Multiple scattering, not corrected, lowers it, and so may reflections
of the crystal.

![Total cross sections](results/plots/xs.svg)

![Cross sections without Bragg scattering](results/plots/xs_single_crystal.svg)

### Decision

No candidate agrees with all measurements within their uncertainties
(docs/process.md, step 5). The proposed curves exceed the Cp of Popov et
al. 2010 by more than its 1% at 80 to 90 and 110 to 150 K (up to +1.45%),
and they are adjusted by hand (a scaling from quoted elastic constants,
with the end of the taper fitted to the same heat capacity), which the
process allows only when no single candidate agrees. phonondb as
calculated exceeds that Cp by up to 5.8% (60 to 190 K beyond 1%) and
its msd at 293 K are 29 to 38% above the X-ray values, NCrystal 4.4.6 by
up to 8.2% and 50 to 56%. Against Junod and Roulet 1984, 1.6 to 3.2%
above Popov et al., only NCrystal 4.4.6 exceeds Cp (up to +1.0% at
100 K, Cp - Cv included), and the proposed curves are 1.5 to 2.1% below
it from 100 to 250 K. So the excess of the proposed curves is smaller
than the disagreement between the two calorimetries. The proposed curves
are the best candidate held in the heat capacity below 100 K and in the
displacements, the independent msd rise included, and the choice is
left to the maintainer (`open.json`).

## Open issues

- Papers wanted (`open.json`): Schweppe 1969 (the elastic constants, which
  set the factor 1.19 and settle the exchange of c12 and c44).
- No measurement tests the low energy modes through the heat capacity
  below 56 K: Junod and Roulet 1984 start at 100 K, and Parshin et al.
  2023 give the transmission at one wavelength, in figures only.
- No own calculation: the primitive cell has 28 atoms (76 in the
  conventional cell of phonondb), expected to take much longer than the
  few hours on 4 cores that docs/process.md allows without asking.
  Whether the long wave anomaly of phonondb (c12 of 74 GPa) comes from
  its single conventional supercell is not tested, nor the effect of
  LO-TO splitting (phonondb has no Born charges).
- The two calorimetries from 100 to 300 K (Popov et al. 2010, Junod and
  Roulet 1984) differ by 1.6 to 3.2%, beyond their stated uncertainties.
- Not checked: Radaev et al. 1990 (Kristallografiya, the structure of the
  file, positions held in COD, any displacements superseded by the X-ray
  refinements at ten temperatures), Kuz'micheva et al. 2018 (Arabian J.
  Chem., open access but behind a bot check).
- Decisions for the maintainer (`open.json`): the VDOS and uij, and the
  cell.

## References

- Radaev S F et al., Kristallografiya 35 (1990) 361 (COD 1536787).
- Serebrennikova P S, Shlegel V N and Gromilov S A, CrystEngComm 28
  (2026) 130, https://doi.org/10.1039/d5ce00563a
- Popov P A, Moiseev N V, Shlegel V N and Ivannikova N V, Phys. Solid
  State 52 (2010) 1855, https://doi.org/10.1134/S1063783410090118
- Fischer P and Waldner F, Solid State Commun. 44 (1982) 657,
  https://doi.org/10.1016/0038-1098(82)90575-0
- Morris M C et al., NBS Monograph 25 section 20 (1984) 18,
  https://doi.org/10.6028/NBS.MONO.25-20
- Schweppe H, IEEE Trans. Sonics Ultrason. 16 (1969) 219 (as quoted by
  Popov et al.)
- Junod A and Roulet C, J. Cryst. Growth 69 (1984) 138,
  https://doi.org/10.1016/0022-0248(84)90020-4
- Denisov V M, Denisova L T, Irtyugo L A and Biront V S, Phys. Solid
  State 52 (2010) 1362, https://doi.org/10.1134/S1063783410070073
- Parshin P P, Borisova P A, Glazkov V P, Dyuzheva-Maltseva E V and Em V
  T, Phys. At. Nucl. 86 (2023) 1749,
  https://doi.org/10.1134/S1063778823080124
- Milenov T I et al., Mater. Sci. Eng. B 138 (2007) 35,
  https://doi.org/10.1016/j.mseb.2007.01.001
- Togo A and Tanaka I, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonopy), phonondb
  mp-23560,
  https://mdr.nims.go.jp/datasets/95605119-d1d4-4788-9a00-73bb0b6ee38b
- Materials Project mp-23560,
  https://www.materialsproject.org/materials/mp-23560

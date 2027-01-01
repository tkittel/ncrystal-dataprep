# KF_sg225_PotassiumFlouride

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, so there is no quick fix.
- **Proposed, not applied**: the VDOS curves of shell model IV of Buhrer
  1970 (Table 3), fitted there to the phonon frequencies he measured at
  room temperature (own calculation, `scripts/shellmodel.py`), with a
  header following `docs/ncmat_style.md`
  (`output/KF_sg225_PotassiumFlouride.ncmat`). Against the calorimetry of
  Westrum and Pitzer 1949 its harmonic Cv is +1.7%, +1.4% and +1.2% from
  Cp on average over 16 to 25, 25 to 50 and 50 to 100 K, at most +2.9%
  (at 43 K) above 25 K (phonondb +7.5%, +4.6% and +2.8%, at most +5.5%,
  file +30.2%, +12.7% and +4.5%), and its frequencies are off by rms 4.4%
  from the 67 measured ones, a fit to them (phonondb 5.2%). Its harmonic
  entropy at 298.15 K is -1.14% (-1.8 sigma) from that of Westrum and
  Pitzer (phonondb -0.25%, file +1.06%): to match it, its phonon energies
  must be 1.6% lower, which raises its mass-weighted temperature factor at
  293 K by 3.2%, from 1.249 to 1.288 Aa^2 (phonondb: 0.35% lower, 1.287
  to 1.296 Aa^2). No candidate passes all checks: every Cv exceeds Cp
  below 100 K, and near room temperature the entropy favours phonondb.
  The two differ little in cross sections (total within 0.2% at 293.15
  K, coherent elastic +2.4% at 1 Aa). The validation page is written for
  this proposed file as the data file.
- **Alternative** (`output/KF_sg225_PotassiumFlouride_phonondb.ncmat`):
  the curves of phonondb mp-463 with the LO-TO splitting. Closer near
  room temperature (entropy, see above), and in the transverse sound
  velocities, worse at low temperatures (Cv).
- Header problems of the file, to fix with any change of it: dead phonondb
  address, a third author (Kolesnikov) wrongly given for the OCLIMAX paper,
  a line of 81 characters, the name of a tool which no longer exists, no
  book title in the Wyckoff reference, the start of the VDOS grid at
  7.25meV and the missing LO-TO splitting not stated, F written at
  (0,0,1/2) instead of (1/2,1/2,1/2) of the CIF file (same orbit 4b).
- The file name misspells Fluoride (listed in FILE_NAMES.md).

## Review of the existing file

Structure: COD 9008652 (Wyckoff, Crystal Structures vol. 1, 1963, p.
85-237, via AMCSD 0011330) has a=5.347 Aa and density 2.524 g/cm3. Both
are the values of the NBS powder pattern at 26C (H. E. Swanson and E.
Tatge, NBS Circular 539 vol. I (1953), p. 64, read in the original), so
the cell is a room temperature cell in angstrom (not in kX units, as the
Wyckoff cells of LiF and NaF were). NBS lists earlier values converted to
angstrom: 5.37 (Posnjak and Wyckoff 1922), 5.344 (Broch, Oftedal and Pabst
1929), 5.367 (Finch and Fordham 1938, electron diffraction), 5.34 (Mehmel
1948). COD 1010978 (Broch et al. 1929, a=5.3437(35)) agrees within 0.06%
and is listed as compatible in the file. These two are the only rock salt
KF entries of COD. The file density, 2.5242 g/cm3, follows from its cell.
The phase range, 0 to 1131K, agrees with the melting point of NIST-JANAF
(table F-017).

mp-463 (Materials Project, rock salt KF, a=5.3088 Aa from DFT, 0.7%
smaller than measured) is cited and compatible. Its phonondb entry has the
PBEsol cell a=5.3682 Aa, 0.4% larger than measured.

Header, against `docs/ncmat_style.md`:

- "Structure converted with ncrystal_onlinedb2ncmat from:" names a tool
  which no longer exists. The Wyckoff reference has no book title (COD:
  Crystal Structures, vol. 1).
- The OCLIMAX reference gives three authors: Crossref (doi
  10.1021/acs.jctc.0c00569) has only Y. Q. Cheng and A. J. Ramirez-Cuesta.
  Its first line has 81 characters.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp) no longer resolves.
  The entry is in the NIMS Materials Data Repository
  (https://mdr.nims.go.jp/datasets/9f410c8e-1a31-4e42-b083-bd3c4b0834e8),
  a calculation of the same entry made after 2018.
- The VDOS grid starts at 7.25 meV (NCrystal fills the part below with
  E^2), and the curves lack the LO-TO splitting: neither is stated.
- F is at (0,0,1/2), the CIF file has (1/2,1/2,1/2): the same orbit (4b),
  so nothing changes.

None of these is an error of the data, so the file stays as it is until
the maintainer decides on the VDOS (see `open.json`). The proposed file
fixes all of them.

## Sources

- COD 9008652, 1010978 (CC0), mp-463 (CC BY 4.0).
- H. E. Swanson and E. Tatge, NBS Circular 539, vol. I, 64 (1953),
  https://doi.org/10.6028/NBS.CIRC.539v1: KF section (cell, density and
  earlier values).
- phonondb mp-463 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/9f410c8e-1a31-4e42-b083-bd3c4b0834e8
- NIST-JANAF table F-017 (KF, crystal and liquid), Cp and S per mol of KF.
  Below 323 K from the adiabatic calorimetry of Westrum and Pitzer 1949,
  tabulated at 100, 200, 298.15 and 300 K only, with S(298.15 K) = 66.547
  +- 0.21 J/(K mol).
- E. F. Westrum and K. S. Pitzer 1949 (read): the measured Cp of KF, 48
  points from 16.05 to 322.63 K (Table I, `input/westrum1949_table1.csv`,
  adiabatic calorimetry on 62.553 g, accuracy 0.2%, several per cent at
  the lowest temperatures), in defined calories of 4.1833 international
  joules (4.1840 J), and S(298.16 K) = 15.91(10) cal/(K mol), 66.57(42)
  J/(K mol), with 0.04 cal/(K mol) from a Debye extrapolation below 16 K
  (Table IX, `input/westrum1949_table9.csv`). The smoothed value of Table
  III at 20 K (0.276 cal/(K mol)) is 4.7% above the measured points around
  it (0.2609 at 19.95 K, 0.3018 at 20.70 K): only Table I is used.
- W. Buhrer 1970 (read): phonon frequencies of KF at room temperature by
  inelastic neutron scattering (triple axis, constant Q, single crystal),
  67 values with errors along [00z], [zz0] and [zzz] (Table 2), the
  constants he used (Table 1: a0, c11, c12, c44 of Marshall and Miller
  1967, printed 1968 in his references, dielectric constants) and the parameters of four models (Table 3),
  in `input/buhrer1970_table*.csv`. Model IV, a shell model with both ions
  polarisable and second neighbour forces, fits best (standard error 1.35 x
  10^12 rad/s). His g(omega) and Debye temperatures are in figures only.
- R. P. Lowndes and D. H. Martin 1969: TO frequency at Gamma (far infrared
  transmission of thin films, Table 3), static (Table 2) and
  high-frequency (Table 6) dielectric constants of KF at 2 and 290 K, from
  which the LO frequency follows by the Lyddane-Sachs-Teller relation.
  The values of KF, from an independent transcription of the tables, are
  in `input/lowndes1969_tables.csv`.
- N. M. Butt, J. Bashir and M. Nasir Khan 1993, Table 1: the recommended
  temperature factor of KF at 293 K. Only the mass-weighted mean of those
  of K and F is given, Bbar = 1.21(2) Aa^2, and a Debye temperature of
  316(3) K, from Beg et al. 1981 (concentration dependence of the Debye
  temperature of KxRb1-xF, not read) and Buhrer 1970, whose paper gives no
  temperature factor and only the Debye temperatures of the heat capacity
  of model IV (Fig. 3). Bbar is, within 1%, the Debye-model value of
  Theta (their eq. 3 with the mean mass of K and F gives 1.20 Aa^2, and
  the 3 K of Theta give the 0.02 Aa^2 of Bbar), so it is no measurement
  of its own, and at least in part it comes from model IV. It is not an
  independent check of the shell model, and its uncertainty is not used.
  In `input/butt1993_table1.csv` (from an independent transcription of
  the table).
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''`):
  `'\bKF\b'`, `'\bK-F\b'`, `'POTASSIUM.?FLUOR'`, `'19-K-CMP'`,
  `'9-F-CMP'`, all below 100 eV. Found: one Maxwellian-averaged K
  scattering cross section from a KF sample (Goldhaber 1937, 22518027),
  K41Cl and K metal transmissions (Guber 2007, 14155004) and F compounds
  other than KF (Teflon, fluoropolymers, MgF2). The triage also found MeV
  totals of KF (Abfalterer et al., 13753013, 13794006). No total cross
  sections of KF in the thermal or epithermal range.
- Searched without result for open access tables: measured phonon
  dispersion of KF other than Buhrer 1970, inelastic spectra of KF powder,
  temperature factors of K and F separately. The elastic constants of KF
  at 4.2 K (Lewis, Lehoczky and Briscoe 1967) were not read: those at room
  temperature come from Table 1 of Buhrer.

## Structure

Rock salt (Fm-3m), K at (0,0,0), F at (1/2,1/2,1/2), a=5.347 Aa. Bragg
cross sections of the two COD structures and of mp-463:

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curves of the file come from phonondb (version of 2018-04-17)
through OCLIMAX (K. Ramic), on a grid from 7.25 to 33.25 meV. The triage
showed that they match the phonondb entry of the NIMS repository without
the non-analytic term, shifted down by about half their grid step (0.12
meV), and that the excess of their msd over phonopy comes from the missing
LO-TO splitting (about 2%), the E^2 filling below 7.25 meV and extra
weight of the OCLIMAX curves up to about 10 meV.

The phonondb entry of the NIMS repository is analysed with phonopy
(`scripts/phonons.py`, Born charges included, no imaginary modes, PBEsol
cell 0.4% larger than measured). Its curves (Gaussian smearing on a 109^3
mesh) are the alternative
`output/KF_sg225_PotassiumFlouride_phonondb.ncmat`:

| | msd at 293K, file | phonondb curve | phonopy (extrapolated) | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| K | 0.01758 | 0.01577 | 0.01571 Aa^2 | 16.79 | 17.06 meV |
| F | 0.01883 | 0.01740 | 0.01735 Aa^2 | 23.14 | 23.40 meV |

The phonopy msd converge slowly with the mesh (31^3, 41^3, 61^3: K
0.01532, 0.01542, 0.01551 Aa^2), so they are extrapolated linearly in
1/mesh from the last two. Without the non-analytic term phonopy gives
1.8% more (27^3 mesh: K 0.01555 against 0.01526, F 0.01721 against
0.01690 Aa^2). The curves of phonondb reach 40.5 meV, those of the shell
model 41.0 meV, those of the file end at 33.25 meV:

![VDOS](results/plots/vdos.svg)

### Own calculation: shell model IV of Buhrer 1970

`scripts/shellmodel.py` computes the phonons of model IV of Table 3 of
Buhrer 1970 with `ncdataprep.rocksalt` (the shell model of Cowley et al.
1963, which Buhrer follows: short range forces between the shells, Ewald
sums for the Coulomb terms). The parameters are taken as printed (A12
10.760, B12 -1.130, A11 0.317, B11 -0.054, A22 -0.247, B22 0.085 in
e^2/2v, Z 0.961, alpha1 1.233 Aa^3, d1 -0.060, alpha2 0.455 Aa^3, d2
0.040), at a0 = 5.347 Aa (his Table 1, also the cell of the data file),
with B12 as printed rather than from the equilibrium condition (which
would give -1.138), the polarisabilities in units of v = a0^3/4. With the
modes named by their polarisation (along [zz0] T is the branch polarised
along [001], in his (110) scattering plane) the model gives a standard
error of 1.41 x 10^12 rad/s over the 67 measured frequencies, against
the printed 1.35, so the model is reproduced. The header of the proposed
file gives both. The VDOS per element and
msd come from a shifted 40^3 mesh (Gaussian broadening 0.3 meV,
`output/vdos_shellmodel.txt`, `output/shellmodel.json`), cut below 2 meV
in the data file (NCrystal extends it as E^2 there). The sums over the
mesh converge from below (msd of K at 293 K 0.01499 and 0.01509 Aa^2 on
24^3 and 40^3 meshes, 0.0152 extrapolated linearly in 1/n), in line with
the 0.01529 Aa^2 of the data file. The model has eps_inf = 1.68 (1.85
measured, Table 1), so it does not reproduce the dielectric constants
exactly.

### Dispersion

Frequencies of the calculations with force constants against Table 2 of
Buhrer 1970 (room temperature, errors about 2%), mean and rms of
calculated/measured - 1:

| | all (67) | LO (14) | TO (17) | LA (19) | TA (17) |
| --- | --- | --- | --- | --- | --- |
| shell model IV | -0.8%, 4.4% | -0.3%, 3.6% | -1.1%, 3.5% | -1.7%, 4.7% | +0.2%, 5.4% |
| phonondb with LO-TO | -2.1%, 5.2% | -2.2%, 4.7% | -2.1%, 3.4% | -1.6%, 5.4% | -2.6%, 6.6% |
| phonondb without (force constants of the file) | -2.3%, 7.2% | -6.0%, 12.3% | -0.9%, 3.2% | -0.4%, 5.2% | -3.0%, 6.2% |

The shell model is a fit to these points, so it should match them best.
phonondb is 2 to 3% soft in every branch but TO, its LO branch near Gamma
needs the non-analytic term. At Gamma the optical frequencies (Lowndes
and Martin 1969 give the TO frequency and the dielectric constants, so
the LO frequency follows from w_LO = w_TO sqrt(e0/einf)):

| | TO | LO |
| --- | --- | --- |
| Lowndes and Martin, 290 K | 194 cm-1, 24.05 meV | 334.5 cm-1, 41.47 meV |
| Lowndes and Martin, 2 K | 201.5 cm-1, 24.98 meV | 334.0 cm-1, 41.41 meV |
| Buhrer 1970, neutrons, room temperature | 38.1(8) x 10^12 rad/s, 25.1 meV | |
| shell model IV | 23.40 meV | 39.74 meV |
| phonondb with Born charges | 23.25 meV | 39.19 meV |
| phonondb without (as the file) | 23.25 meV | 23.25 meV |

The file lacks the LO branch beyond 33 meV altogether:

![Dispersion](results/plots/dispersion.svg)

### Elastic constants

Sound velocities of the elastic constants at room temperature of Table 1
of Buhrer 1970 (Marshall and Miller 1967: c11, c12, c44 = 64.80, 16.06,
12.52 GPa, with the density of the data file), against the slopes of the
acoustic branches:

| km/s | L [100] | T [100] | L [110] | T [1-10] [110] | T [001] [110] |
| --- | --- | --- | --- | --- | --- |
| elastic constants | 5.067 | 2.227 | 4.580 | 3.107 | 2.227 |
| shell model IV | +3.4% | +8.8% | +3.6% | +5.9% | +8.8% |
| phonondb with LO-TO | +7.4% | +3.9% | +6.4% | +7.6% | +3.9% |

Both are stiffer than the ultrasonic values at room temperature. For the
shell model this is a property of the neutron data it was fitted to: the
first TA point of Table 2 (6.1 x 10^12 rad/s at zeta = 0.2 along [00z])
corresponds to 2.60 km/s. The Debye temperature of these elastic
constants is 313 K, against 333 K (shell model), 326 K (phonondb) and 292
K (file) from the low energy ends of the curves (theta0, E^2 law as
NCrystal extends them). Elastic constants at 4.2 K (Lewis et al. 1967)
would give the 0 K limit, which is higher than that of room temperature.

### Heat capacity at low temperatures

Cv against the Cp of Westrum and Pitzer 1949 (Table I), mean of Cv/Cp - 1
over ranges of their points, entropy against theirs (rows integrated in
ln T, T^3 law below 16 K) and theta0:

| | 16-25 K | 25-50 K | 50-100 K | 100-200 K | 200-323 K | S(25 K) | S(50 K) | S(100 K) | S(298.15 K) | theta0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| file | +30.2% | +12.7% | +4.5% | -0.2% | -3.2% | +29.8% | +14.1% | +6.7% | +1.06% | 292 K |
| shell model IV | +1.7% | +1.4% | +1.2% | -1.2% | -3.5% | +0.4% | +1.6% | +1.3% | -1.14% | 333 K |
| phonondb | +7.5% | +4.6% | +2.8% | -0.6% | -3.3% | +6.3% | +4.9% | +3.2% | -0.25% | 326 K |

S(298.15 K) is against their S(298.16 K) = 66.57(42) J/(K mol KF): the
shell model is -1.8 sigma, phonondb -0.4 sigma, the file +1.7 sigma. No
thermal expansion of KF is held, so Cp - Cv is not subtracted. It grows
with temperature, and above about 120 K Cp exceeds every harmonic Cv. A
harmonic Cv can not exceed Cp: below 100 K all curves do, the shell model
least (by 1.2 to 1.7% on average, at most +2.9% at 43 K above 25 K,
beyond the 0.2% accuracy of the calorimetry from about 25 K, phonondb at
most +5.5% at 30 K). Below 20 K the rows scatter by several per cent
(shell model +9.2% at 16.05 K, +0.2% at 18.55 K). The shell model was
fitted to frequencies measured at room temperature, which are lower than
at low temperatures, so a small excess is expected.

For the same reason its harmonic entropy should match the measured one
near room temperature, where frequencies measured at that temperature
already carry the effect of thermal expansion. It is 1.14% low instead:
its phonon energies must be 1.6% lower to match S(298.16 K)
(`compare.softening_file`), those of phonondb 0.35% lower. With all
energies so scaled, the mass-weighted temperature factor at 293 K of the
shell model rises by 3.2% (1.249 to 1.288 Aa^2), that of phonondb by 0.7%
(1.287 to 1.296 Aa^2). So near room temperature the entropy favours
phonondb, whose msd needs almost no change, while at low temperatures the
heat capacity favours the shell model. The uncertainty of S(298.16 K),
0.63%, corresponds to about 0.9% in the phonon energies, so the shell
model is off by about 1.8 sigma there:

![Heat capacity, low temperatures](results/plots/heatcapacity_lowtemp.svg)

### Displacements

No measured displacements of K or F were found. The mass-weighted mean
temperature factor of Butt et al. 1993 at 293 K, Bbar = 1.21 Aa^2, is,
within 1%, the Debye-model value of their Debye temperature of 316 K,
from Beg et al. 1981 and from the heat capacity of model IV of Buhrer
1970 (see Sources), so it does not test the shell model. Against it: 1.249
Aa^2 from the shell model (+3.2%), 1.287 Aa^2 from phonondb (+6.4%,
phonopy extrapolated 1.283) and 1.421 Aa^2 from the curves of the file
(+17.4%). The entropy at 298.15 K implies 1.288 Aa^2 for the shell model
and 1.296 Aa^2 for phonondb (see Heat capacity at low temperatures):

![msd](results/plots/msd.svg)

## Validation

Heat capacity against NIST-JANAF (divided by 2), at 100, 200 and 298.15 K:
the shell model is +0.5%, -2.6% and -3.9% off, phonondb +1.5%, -2.3% and
-3.7%, the file +2.3%, -2.1% and -3.6%. The mean phonon energies that give
the entropy of NIST-JANAF differ from those of the curves by +0.6%, -0.2%
and -1.6% (shell model), +1.9%, +1.0% and -0.3% (phonondb) and +4.2%,
+3.0% and +1.6% (file) at the same temperatures. At 298.15 K the harmonic
entropy is 65.81 J/(K mol KF) for the shell model, 66.40 for phonondb and
67.27 for the file, against 66.547 +- 0.21 (NIST-JANAF) and 66.57(42)
(Westrum and Pitzer). At higher temperatures anharmonic softening raises
the measured entropy over harmonic ones:

![Heat capacity](results/plots/heatcapacity.svg)

No measured total cross sections (see Sources). The proposed file against
the file of NCrystal 4.4.6: the total cross section, absorption included,
changes by -0.5% to +0.5% below 6 Aa and -0.3% at 10 Aa at 293.15K, the
scattering cross section alone by -2.9% to +0.7% below 6 Aa and -3.0% at
10 Aa, the coherent elastic one
by +10.4% at 1 Aa and +4.0% at 2 Aa (through the msd), Bragg edges do not
move:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file
(`output/KF_sg225_PotassiumFlouride.ncmat`, VDOS of shell model IV) as the
data file: plots of the heat capacity against Westrum and Pitzer 1949
(Table I, 16 to 323 K) and NIST-JANAF F-017 up to 300 K (where Cp - Cv
exceeds the differences between the candidates), of the entropy up to
1100 K (NIST-JANAF), of the phonon dispersion (Buhrer 1970 and the optical
frequencies at Gamma of Lowndes and Martin 1969, against the branches of
the shell model, tied to the data file, and of phonondb with the
non-analytic term, tied to the alternative) and of the phonon spectra
(no data), and the summary of `results/summary.md`. The alternative
`KF_sg225_PotassiumFlouride_phonondb.ncmat` is an extra data file. The
file of NCrystal 4.4.6 is not shipped: the comments and the summary give
the numbers of its curves (OCLIMAX, phonondb input files of 2018, without
the LO-TO splitting) by their source. The branches without the
non-analytic term are in the dispersion plot of the Dynamics section
only. The temperature factor of Butt et al. 1993 is a mean over both
elements, which the msd plots of the website can not show: it is in the
msd plot of the Dynamics section, and in the comment of the entropy plot.
The Debye temperature of the elastic constants and the sound velocities
are in the Dynamics section and the comment of the heat capacity plot.
The entropy-implied changes of the phonon energies and temperature
factors near room temperature are in the comment of the entropy plot.

## Open issues

- The VDOS: keep the curves of the file, take those of shell model IV of
  Buhrer 1970 (proposed) or those of phonondb with the LO-TO splitting
  (alternative). No candidate passes all checks: all three are soft at
  low energies against the heat capacity below 100 K, the shell model
  least, and near room temperature the entropy favours phonondb
  (`open.json`).
- No measured displacements of K or F: the value of Butt et al. 1993 is
  a Debye-model value, partly from model IV itself.
- No thermal expansion or isothermal bulk modulus of KF is held, so
  Cp - Cv is not subtracted from the measured heat capacity.
- The header problems listed in the Summary, if the VDOS is kept.
- Renaming the file to KF_sg225_PotassiumFluoride.ncmat (FILE_NAMES.md).

## References

- R. W. G. Wyckoff, Crystal Structures vol. 1, 2nd ed. (1963), COD 9008652.
- E. Broch, I. Oftedal and A. Pabst, Z. Phys. Chem. B 3 (1929) 209, COD
  1010978.
- H. E. Swanson and E. Tatge, Standard X-ray diffraction powder patterns,
  NBS Circular 539, vol. I (1953), https://doi.org/10.6028/NBS.CIRC.539v1
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), table F-017.
- E. F. Westrum and K. S. Pitzer, J. Am. Chem. Soc. 71 (1949) 1940,
  https://doi.org/10.1021/ja01174a012
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473,
  https://doi.org/10.1098/rspa.1969.0021
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
  https://doi.org/10.1107/S0108767392006974
- W. Buhrer, Phys. Status Solidi 41 (1970) 789,
  https://doi.org/10.1002/pssb.19700410235
- R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods, Phys.
  Rev. 131 (1963) 1030, https://doi.org/10.1103/PhysRev.131.1030
- B. J. Marshall and R. E. Miller, J. Appl. Phys. 38 (1967) 4749,
  https://doi.org/10.1063/1.1709213, as cited by Buhrer 1970 (Table 1,
  not read, year misprinted 1968 in his reference 14).
- J. T. Lewis, A. Lehoczky and C. V. Briscoe, Phys. Rev. 161 (1967) 877,
  https://doi.org/10.1103/PhysRev.161.877, not read.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-463,
  https://mdr.nims.go.jp/datasets/9f410c8e-1a31-4e42-b083-bd3c4b0834e8
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569

# NaF_sg225_SodiumFlouride

## Summary

- **Cell corrected**: a=4.634 Aa at 29.6C (Deshpande 1961, COD 9007457)
  instead of 4.62 Aa (COD 9008679, Wyckoff 1963), apparently a value in
  kX units (4.629 Aa) taken as Aa. Volume +0.9%, density from 2.8282 to
  2.8026 g/cm3, Bragg edges 0.3% longer in wavelength (e.g. (111) from
  5.335 to 5.351 Aa).
- Header: structure source and the note on the old cell, mineral name,
  melting point 1269K (NIST-JANAF, was 1266K), COD 1562978 added to the
  compatible structures, dead phonondb address replaced by the entry in
  the NIMS Materials Data Repository, tool name dropped, note that the
  sites are isotropic (no uij). F listed at (1/2,1/2,1/2) as in the CIF.
- VDOS curves of NCrystal 4.4.6 kept in `results/`, with their known
  problems stated in the header: they start at 13.5 meV and end at
  43.2 meV without the LO branch (measured 52.3 meV), their Cv is 39 to
  51% above the Cp measured from 2.3 to 20K (Birch et al. 1979), their
  msd at 293K 5 to 11% above the X-ray values, and the JANAF entropy
  implies phonon energies 2.5 to 5.3% above theirs. They fail every check.
- **Proposed, not applied**: the VDOS of the shell model VI of Buyers
  1967, fitted to the phonons he measured at room temperature
  (`output/NaF_sg225_SodiumFlouride.ncmat`, also as
  `output/NaF_sg225_SodiumFlouride_buyers.ncmat`). It gives the measured
  frequencies best (rms 2.4%, LO top 12.44 THz against 12.65(35)), the
  Cp from 2 to 20K within 1.0% on average (Debye temperature at 0K 489K
  against 488(2)K) and the JANAF entropy within 1.1% in phonon energy.
  **No candidate passes every check**: its msd at 293K is 4.8% (Na) and
  5.1% (F) below the X-ray value of Howard and Jones 1977, outside the 95%
  limits of 2.8% (about 4% at the measured cell instead of the 4.62 Aa of
  the model), 3.6% and 5.8% (1.5 and 1.0 standard deviations) below that
  of Sharma 1974 as corrected in 1975. Its Cv is 1.5% above the JANAF Cp
  at 100K, as are the others. The validation page is written for this
  proposed file as the data file (`results/` keeps the VDOS of NCrystal
  4.4.6 until the maintainer decides).
- Alternative: the VDOS of phonondb mp-682 in the NIMS repository
  (`output/NaF_sg225_SodiumFlouride_phonondb.ncmat`), whose msd at 293K
  agrees with both X-ray studies (within 0.4% of Howard and Jones, 1.8% of
  Sharma). But its acoustic modes are too soft: Cv is 12 to 17% above the
  Cp measured from 2 to 20K at every point (Debye temperature at 0K
  468K), its TA frequency at X 4.5% below that measured at room
  temperature, and its whole msd excess over the shell model comes from
  phonon energies below 20 meV. So its agreement in msd can be accidental
  (docs/process.md). The two X-ray studies are the only independent
  measurements of the msd: the value recommended by Butt et al. 1993 is a
  compilation that includes both.
- The file name misspells Fluoride (listed in FILE_NAMES.md).

## Review of the existing file

The file cites COD 9008679 (Wyckoff, Crystal Structures vol. 1, 1963,
via AMCSD), a=4.62 Aa. The measurements give 4.633-4.639 Aa:

| Source | a [Aa] |
| --- | --- |
| COD 9008679 (Wyckoff 1963, old file) | 4.62 |
| COD 1011141 (Barth and Lunde 1927, villiaumite) | 4.614 |
| Straumanis, Ievins and Karlsons 1939 (4.62345 kX at 25C, in Aa in NBS Circular 539) | 4.63279 |
| NBS Circular 539 vol. I (Swanson and Tatge 1953), 25C | 4.6342 |
| COD 9007457 (Deshpande 1961, Acta Cryst. 14, 794), 29.6C | 4.634 |
| COD 1562978 (Shirako et al. 2012, synchrotron powder), 300K | 4.6391(5) |
| mp-682 (Materials Project, DFT) | 4.5718 |
| phonondb mp-682 (PBEsol) | 4.6282 |

COD 9008679 is 0.3% below the measurements. With 1 kX = 1.00202 Aa (as
used by NBS) it is 4.629 Aa, close to the kX value of Straumanis et al.
(4.62345 kX), so it is apparently a kX value taken as Aa, as in the LiF
entry of the same book (see LiF_sg225_LithiumFlouride). The book was not
checked. It is listed in UPSTREAM_ERRORS.md. COD 1011282 (Bragg 1920,
4.78 Aa) is not considered.

Deshpande 1961 (COD 9007457, one of a series of entries from 29.6 to
254C) is used: a database entry with a DOI and the temperature stated,
in agreement with NBS and Straumanis et al. (within 0.02% once their
values at 25C are expanded to 29.6C). The paper (Table 1) gives
4.6340 Aa at 29.6C (accuracy 0.0001 Aa, X-ray powder, sample dried over
P2O5), as the COD entry and the data file, and cells up to 4.6726 Aa at
254C. Its linear expansion coefficient at 30C is 34.00e-6/K (Table 2).
Shirako et al. 2012 (from a study of NaNiF3) is 0.1% larger than all
others and is listed as compatible. NBS gives a density of 2.799 g/cm3
from its cell (new file 2.8026 from a=4.634, the CIF 2.803, old file
2.8282).

Other header points: the melting point is 1269K in NIST-JANAF (table
F-033), the file said 1266K. The phonondb address
(phonondb.mtl.kyoto-u.ac.jp) no longer resolves: replaced by the entry in
the NIMS Materials Data Repository, a later calculation of the same entry.
"Structure converted with ncrystal_onlinedb2ncmat" names a tool which no
longer exists.

## Sources

- COD 9007457, 9008679, 1562978, 1011141 (CC0), mp-682 (CC BY 4.0).
- H. E. Swanson and E. Tatge, NBS Circular 539, vol. I, 63 (1953),
  https://doi.org/10.6028/NBS.CIRC.539v1: NaF section (cell, density and
  earlier values, read in the original).
- phonondb mp-682 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/5cd3f5f6-cf68-4b2e-a68c-260039764f96
- NIST-JANAF table F-033 (NaF, crystal), Cp per mol of NaF.
- W. J. L. Buyers 1967: measured frequencies (p. 925 text, Tables II and
  V), shell model parameters (Table III) and model frequencies (Table V,
  to check the recalculation).
- C. J. Howard and R. D. G. Jones, Acta Cryst. A33 (1977) 776: B of Na and
  F from X-ray diffraction (Table 3 and text), in
  `input/howard1977_table3.csv`.
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171:
  recommended B of Na and F at 293K and their sources (Table 1, row NaF),
  in `input/butt1993_table1_naf.csv`.
- V. C. Sharma, Acta Cryst. A30 (1974) 299, and its erratum, Acta Cryst.
  A31 (1975) 157: B of Na and F from X-ray diffraction on a single crystal
  at room temperature, as corrected by the erratum (text), in
  `input/sharma1975_text.csv`.
- R. P. Lowndes and D. H. Martin 1969, Tables 2, 3 and 6: eps0, TO
  frequency (infrared transmission of thin films) and eps_inf of NaF at 2
  and 290 K (`input/lowndes1969_naf.csv`).
- J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. 32 (1979)
  463: Cp of a single crystal from 2.3 to 20 K (Table 1(a), 57 points),
  in `input/birch1979_table1a.csv`, the limiting Debye temperature
  488(2) K, that of the elastic constants at 4 K 491.5(24) K, molar
  volume and adiabatic bulk modulus at 4 K (Table 2), and the expansion
  coefficient alpha = 1.34e-11 T^3 /K of White and Collins (p. 465).
- V. T. Deshpande, Acta Cryst. 14 (1961) 794: cells from 29.6 to 254C
  (Table 1) and expansion coefficients (Table 2), read in the original.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'NAF\b|NA-F\b|SODIUM.?FLUOR' --process ''` (26 subentries, all sample
  lines read), `'11-NA-CMP' --process ''` (4, all NaCl, Na2SO4 or NaNO3),
  `'9-F-CMP'` (2, MgF2), `'11-NA-23\('` with `--emax 1` (12, none on
  NaF). No total cross sections of NaF in the thermal range. NaF was
  used for single values only: Dunning et al. 1935 (12634010, F, one
  Maxwellian average), Goldhaber and Briggs 1937 (22518020, Na
  scattering), Koester et al. 1988 and 1990 (derived scattering lengths,
  and 22217019 at 1970 eV), Merzbacher et al. 1959 (11367, keV
  resonances). None is useful for validation.

## Structure

Rock salt (Fm-3m), Na at (0,0,0), F at (1/2,1/2,1/2), a=4.634 Aa. Bragg
cross sections of the structures compared:

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curves of the file (phonondb of 2018 and OCLIMAX, by K. Ramic)
are compared with those of phonondb mp-682 in the NIMS repository, analysed here with
phonopy (Born charges included, `scripts/phonons.py`, no imaginary modes,
PBEsol cell only 0.13% smaller than measured), and with those of the shell
model VI of Buyers 1967 (recalculated with `scripts/shellmodel.py` from the
parameters of his Table III):

| | msd at 293K, file | phonondb curve | phonopy | shell model | mean energy, file | phonondb | shell model |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Na | 0.01256 | 0.01151 | 0.01122 | 0.01091 Aa^2 | 25.67 | 25.97 | 26.44 meV |
| F | 0.01214 | 0.01144 | 0.01115 | 0.01089 Aa^2 | 28.48 | 28.76 | 29.18 meV |

(msd from NCrystal at 293.15K for the curves, and directly from phonopy
at 293K.)

![VDOS](results/plots/vdos.svg)

Buyers measured the dispersion of NaF at room temperature by inelastic
neutron scattering. Only a few frequencies are tabulated (the rest is in
figures). Against the shell model and phonondb (THz, 1 THz = 4.136 meV,
wave vectors in units of 2pi/a):

| | measured | shell model | phonondb |
| --- | --- | --- | --- |
| Gamma TO, LO (q to 0, Table II) | 7.51(8), 12.65(35) | 7.43, 12.44 | 7.34, 12.10 |
| TA (0,0,1) | 4.39(4) | 4.33 | 4.19 |
| LO (0,0,0.984) | 8.52(15) | 8.32 | 8.52 |
| LA (0,0,0.972) | 7.94(18) | 7.76 | 7.78 |
| TO (0.488,0.488,0.488) | 6.19(7) | 6.11 | 5.95 |
| LA (0.988,0.988,0) | 7.65(8) | 7.71 | 7.61 |

`scripts/plots.py` takes the phonondb mode of the same index as the model
mode nearest to the measurement. For the two LA rows that is another
branch: the phonondb LA frequencies are 7.62 at (0,0,0.972) and 7.78 at
(0.988,0.988,0) (mean deviation over all 20 then -2.6%, rms 3.9%).

Buyers also gives 13 frequencies off the symmetry directions (Table V).
Over all 20 (modes taken by index as in the table), the model is off by
-0.5% on average (rms 2.4%, at most +7%), phonondb by -2.5% (rms 3.6%, at
most -7%). The model reproduces the model frequencies
of Table V within 0.012 THz only with a=4.62 Aa (with the measured 4.634
Aa they come out about 0.4% lower), so that cell is used. The LO branch
reaches 52.3 meV. The file ends at 43.2 meV with a peak at 41 meV, so the
calculation behind it probably lacked the LO-TO splitting (phonondb with
Born charges reaches 50 meV). The shell model curves are stiffer than
those of the file: msd 13% (Na) and 10% (F) lower, mean energies 3% and
2% higher.

Measured displacements: Howard and Jones 1977 (X-ray diffraction on a
single crystal with Ag Ka and Mo Ka at about 20C, taken as 293K, corrected
for first order thermal diffuse scattering, with a refined extinction
correction) refined B_Na and B_F with six sets of scattering factors
(Table 3), of which they accept AM2 (best), AM1 and HF. Their result is
the mean Bbar = (B_Na + B_F)/2 = 0.905 +- 0.025 Aa^2, a 95% confidence
limit which allows for the choice among these three, while the difference
B_F - B_Na is not determined (0.007 Aa^2 with AM2, zero not rejected,
-0.053 Aa^2 with HF). With AM2 B_Na = 0.901(5), B_F = 0.908(4) Aa^2, and
with a type II extinction correction 0.911(5) and 0.912(5) Aa^2. Bbar as
a msd, B/(8 pi^2) = 0.01146 +- 0.00032 Aa^2, against the curves at 293K:

| | Na | F |
| --- | --- | --- |
| file | 0.01255 (+9.5%) | 0.01213 (+5.8%) |
| phonondb | 0.01151 (+0.4%) | 0.01144 (-0.2%) |
| shell model | 0.01091 (-4.8%) | 0.01088 (-5.1%) |

Only phonondb is within the 95% limits (2.8%). The difference between
the elements does not change this: phonondb is within 1% of the AM2 values
of both.

Butt, Bashir and Khan 1993 (Table 1, p. 172) recommend B = 0.91(1) Aa^2
for both elements at 293K, combined from four X-ray studies: Meisalo and
Merisalo 1966, Pathak and Trivedi 1974, Sharma 1974 and Howard and Jones
1977 (the first three not read), with and without the correction for
thermal diffuse scattering. It is not independent of Howard and Jones,
and agrees with their value (0.905). As msd, 0.01153(13) Aa^2: file
+8.9% (Na) and +5.3% (F), phonondb -0.1% and -0.8%, shell model -5.4%
and -5.6%. As a compilation of Howard and Jones, Sharma and two others it
is not a third measurement.

Sharma 1974 (X-ray diffraction, Mo Ka, 61 reflections, on a sphere
ground from a single crystal at room temperature, taken as 293K,
corrected for extinction and thermal diffuse scattering) gives B of Na
and F, which an erratum (Sharma 1975) corrects to 0.893(21) and
0.912(54) Aa^2 (from 0.860(10) and 0.880(50)). As msd, 0.01131(27) and
0.01155(68) Aa^2: file +11.0% (4.7 sigma) and +5.0%, phonondb +1.8% (0.7
sigma) and -1.0% (0.2 sigma), shell model -3.6% (1.5 sigma) and -5.8%
(1.0 sigma). The corrected values agree with Howard and Jones and Butt et
al. within 1.5%. phonondb is within one standard deviation, the shell
model within 1.5. The values of 1974 (msd
0.01092 and 0.01116 Aa^2) are superseded: comparisons made with them
(the file about 15% above for Na) no longer hold. Butt et al. cite
Sharma 1974, whether with the corrected values is not known.

The lattice parameter of the crystal of Howard and Jones, 4.630 Aa at 20C (p.
778, not used), is 0.09% below that of the file (4.634 Aa at 29.6C). The
only other measured displacements found with numbers are
the Uiso at 300K of COD 1562978 (Shirako et al. 2012, synchrotron powder,
NaF a side phase): F 0.012(5) Aa^2 agrees with all curves, Na 0.005(3)
Aa^2 is 2.0-2.6 sigma below them, too uncertain to choose (open circles):

![msd](results/plots/msd.svg)

Heat capacity below 20K: Birch, Collins and White 1979 measured Cp of
a single crystal (Harshaw, 40.78 g) from 2.3 to 20 K (57 points, scatter
below 1.5%), with a limiting Debye temperature of 488(2) K, in agreement
with 491.5(24) K from the elastic constants at 4 K (Lewis et al. 1967, as
given there). Cp - Cv = T V (3 alpha)^2 Bs, with alpha = 1.34e-11 T^3 /K
(White and Collins 1973, as given there), is 5e-6 of Cp at 20 K, so the
measured Cp is compared with Cv directly:

![Heat capacity below 25 K](results/plots/lowtemp.svg)

| Cv/Cp - 1 | 2-5 K | 5-10 K | 10-20 K | Debye temperature at 0 K |
| --- | --- | --- | --- | --- |
| NCrystal 4.4.6 (OCLIMAX, grid from 13.5 meV) | +46.9% | +48.3% | +44.7% | 429 K |
| phonondb | +13.1% | +14.4% | +14.4% | 468 K |
| shell model VI (proposed) | -1.0% | -0.8% | -0.7% | 489 K |
| measured | | | | 488(2) K |

(Means over the measured points in each range, 12, 16 and 29 points.
Single points: phonondb +11.9 to +16.8%, shell model -2.4 to +1.0%.)
Only the shell model is within the scatter on average (13 of 57 single
points are beyond 1.5%, at most -2.4%). phonondb is above the measured Cp
at every point, which a harmonic Cv must not be. phonondb has acoustic modes
about 4.5% too slow (Cv scales as the inverse cube of the sound
velocities), as its TA frequency at X (4.190 THz against 4.39(4)
measured at room temperature, -4.5%) shows. The curves of the file start at 13.5 meV and
NCrystal extends them as E^2 below: 45 to 48% too high. Harrison et al.
1968 found 466(5) K below 15 K, which Birch et al. set out to recheck.

Lowndes and Martin 1969 measured the TO frequency by infrared
transmission of thin films (0.5%), and eps0 and eps_inf (Tables 2, 3 and
6). The LO frequency follows from the Lyddane-Sachs-Teller relation,
omega_LO = omega_TO sqrt(eps0/eps_inf) (about 0.6%). Against the
candidates (THz):

| | 290 K | 2 K | shell model | phonondb | file |
| --- | --- | --- | --- | --- | --- |
| TO | 7.390 | 7.855 | 7.427 (+0.5%, -5.4%) | 7.344 (-0.6%, -6.5%) | no force constants |
| LO (Lyddane-Sachs-Teller) | 12.627 | 12.913 | 12.435 (-1.5%, -3.7%) | 12.100 (-4.2%, -6.3%) | no LO-TO splitting, top 10.46 (-17.2%, -19.0%) |

(Differences against 290 K, then 2 K.) At room temperature the infrared
values agree with the neutron ones of Buyers (TO 7.51(8), LO 12.65(35)
THz) within 1.6% (TO, 1.5 standard deviations of Buyers) and 0.2% (LO).
The TO frequency falls by 5.9% from 2 to 290 K. Both calculations match
the 290 K TO frequency within 0.6%. phonondb is 4.2% low in LO (its
eps_inf, 1.88, is 8% above the measured 1.74), the shell model 1.5%.
The curves of the file end 17% below the LO frequency. This confirms the
comparison with Buyers and changes no conclusion.

Where the msd difference comes from (`scripts/plots.py`, the msd of
NCrystal at 293K shared out by phonon energy as the integral of
g(E)/E coth(E/2kT)): phonondb minus shell model is +0.00032 Aa^2 below
10 meV, +0.00038 from 10 to 20 meV, +0.00001 from 20 to 30 meV and
-0.00011 above (Na, total +0.00060, +5.5%), and +0.00030, +0.00027,
+0.00003 and -0.00005 Aa^2 (F, total +0.00056, +5.1%). So the whole
excess of phonondb comes from below 20 meV, where its heat capacity below
20K and its TA frequency at X show it to be too soft, at 0 K and at room
temperature alike. docs/process.md warns that a softer curve can match
measured displacements by accident. The two measured routes to the msd
at 293K disagree: the dispersion measured at room temperature, through
the shell model (rms 2.4%), gives about 0.0109 Aa^2, the X-ray B 0.0115
Aa^2. Howard and Jones (p. 780) note that their Bbar "is highly
correlated with the scale", and (p. 781) cite Bbar = 0.8678 Aa^2 (msd
0.01099 Aa^2) derived for room temperature by Reid and Smith 1970 from
the dispersion of Buyers and other data (not read), within 1% of the
shell model curves. With
the measured 4.634 Aa instead of 4.62 Aa the shell model frequencies are
0.4% lower and its msd 0.8% (Na) and 0.9% (F) larger (mesh of 24^3, not
by the scripts), which narrows the gap to Howard and Jones to about -4%.

Proposed, not applied: the shell model curves
(`output/NaF_sg225_SodiumFlouride.ncmat`, also as
`output/NaF_sg225_SodiumFlouride_buyers.ncmat`). They win every check
that tests the spectrum: the heat capacity below 20K within its scatter
on average, the measured frequencies (rms 2.4% against 3.6%), the LO top
and the infrared TO and LO frequencies at 290 K, and the entropy. They
fail one: their msd at 293K is 5% below the X-ray value of Howard and
Jones (95% limits 2.8%) and 4 to 6% below that of Sharma (1.0 to 1.5
standard deviations). The phonondb curves
(`output/NaF_sg225_SodiumFlouride_phonondb.ncmat`), the main
alternative, agree with both X-ray values, but fail the heat capacity
below 20K (12 to 17% above Cp, a lower bound of the error of their
acoustic part) and are 4.5% low in the TA frequency at X. No candidate
agrees with all the measurements. In cross sections the two differ
little: without Bragg scattering the shell model is 2.0% (1 Aa) and 0.5%
(8 Aa) below phonondb at 293.15K, 1.5% and 0.1% at 77K, and 0.9% at
1 Aa and 20K. The 5% in msd raises the Bragg cross section from 0.9 to
1.1 Aa by 3.4% at 293.15K (1.2% at 77K), the intensities of single
reflections near d = 1 Aa by 1.7 to 2.6%. (Printed once, not by the
scripts.)

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
2). At 100, 200 and 298K the file is +4.7%, -1.0% and -3.4% off, the
phonondb curves +3.5%, -1.4% and -3.6%, the shell model +1.5%, -2.0% and
-3.9%. At 100K all three are above Cp, so none passes this check there
(NIST-JANAF states no uncertainty). The shell model describes the phonons
at room temperature, softer than at 100K (the TO frequency falls by 5.9%
from 2 to 290 K). Above, the difference grows with Cp-Cv and
anharmonicity. The mean
phonon energies that give the JANAF entropy are higher than those of the
curves by 5.3%, 3.8% and 2.5% (file), 3.2%, 2.2% and 1.0% (phonondb) and
1.1%, 0.4% and -0.8% (shell model). The file is too soft, the shell model
fits best:

![Heat capacity](results/plots/heatcapacity.svg)

No measured total cross sections (see Sources). The file of NCrystal
4.4.6, that of `results/` (cell corrected) and the proposed file at 293.15
and 77K: the cell moves the Bragg edges. Against `results/` the shell
model curves raise the Bragg cross section from 0.9 to 1.1 Aa by 8.3% at
293.15K (2.7% at 77K, phonondb 4.7% and 1.5%) and lower the total cross
section without Bragg scattering by up to 4.9% (3.4%). The total of the
polycrystal changes by at most 1.0% (0.2%):

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), written for the proposed file
(`output/NaF_sg225_SodiumFlouride.ncmat`, VDOS of the shell model) as the
data file: plots of the heat capacity against Birch et al. 1979 below 25K,
and with NIST-JANAF F-033 up to 300K, of
the entropy up to 1200K, of the phonon dispersion (the frequencies of
Buyers on the symmetry directions, against the branches of the shell
model, tied to the data file, and of phonondb, with the modes named by their
polarisation, the LA mode at (0.988,0.988,0) taken as the higher of the
two polarised along the wave vector, and the TO and LO frequencies of
Lowndes and Martin 1969 at 2 and 290 K), of the msd of Na and of F against
Bbar of Howard and Jones 1977, the B of Sharma 1974 as corrected in 1975
and the B recommended by Butt et al. 1993,
and of the phonon spectra, with phonondb as an extra data file (its
reason gives its msd agreement and its soft acoustic modes), and the
summary of `results/summary.md`. The
file of NCrystal 4.4.6 is not shipped: the comments and the summary give
the numbers of its curves (OCLIMAX, phonondb input files of 2018) by their
source.
The Uiso of COD 1562978 are not shown: NaF was a second phase in that
refinement of NaNiF3 samples, and the uncertainties are 40 to 60%.

## Open issues

- Displacements only at room temperature: Howard and Jones 1977 (X-ray),
  Sharma 1974 as corrected in 1975 (X-ray) and the value Butt et al. 1993
  recommend from four studies (both among them), which agree within 1.5%.
  The other studies (Meisalo and Merisalo 1966, powder, Bbar 1.08 +- 0.07
  Aa^2 as cited by Howard and Jones, Pathak and Trivedi 1974) were not
  read.
- Keep the curves of the file or take those of the shell model of Buyers
  1967 (proposed) or of phonondb: a choice for the maintainer (see
  `open.json`). No candidate agrees with all measurements: the shell model
  is 5% below the X-ray msd, phonondb 12 to 17% above the heat capacity
  below 20K, and all three are above the JANAF Cp at 100K. Until then
  `results/` keeps the curves of NCrystal 4.4.6, and the validation page
  is written for the proposed file.
- Renaming the file to NaF_sg225_SodiumFluoride.ncmat (FILE_NAMES.md).

## References

- V. T. Deshpande, Acta Cryst. 14, 794 (1961),
  https://doi.org/10.1107/S0365110X61002357
- H. E. Swanson and E. Tatge, Standard X-ray diffraction powder patterns,
  NBS Circular 539, vol. I (1953), https://doi.org/10.6028/NBS.CIRC.539v1
- W. J. L. Buyers, Phys. Rev. 153, 923 (1967),
  https://doi.org/10.1103/PhysRev.153.923
- J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. 32, 463
  (1979), https://doi.org/10.1071/PH790463
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49, 171 (1993),
  https://doi.org/10.1107/S0108767392006974
- C. J. Howard and R. D. G. Jones, Acta Cryst. A33, 776 (1977),
  https://doi.org/10.1107/S0567739477001922
- V. C. Sharma, Acta Cryst. A30, 299 (1974),
  https://doi.org/10.1107/S0567739474000659, and erratum, Acta Cryst. A31,
  157 (1975), https://doi.org/10.1107/S0567739475000307
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308, 473 (1969),
  https://doi.org/10.1098/rspa.1969.0021
- Y. Shirako et al., J. Solid State Chem. 191, 167 (2012),
  https://doi.org/10.1016/j.jssc.2012.03.004
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-682,
  https://mdr.nims.go.jp/datasets/5cd3f5f6-cf68-4b2e-a68c-260039764f96

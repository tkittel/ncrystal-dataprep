# KBr_sg225_PotassiumBromide

## Summary

- **File unchanged** (`results/KBr_sg225_PotassiumBromide.ncmat` is the
  file of NCrystal 4.4.6). The cell, a=6.6000 Aa (Wyckoff 1963, COD
  9008650, the NBS value at 25C), is right.
- **VDOS too soft**: the curves (phonondb of 2018 and OCLIMAX, by K.
  Ramic) are the phonondb force constants without the LO-TO splitting,
  with excess weight below 6 meV. Their msd at 293K, 0.0340 Aa^2 for K and
  Br, are 15% (3.9 sigma) above the Debye-Waller factor measured by
  neutron powder diffraction (Butt et al. 1976, B=2.33(9) Aa^2, msd
  0.0295(11) Aa^2), and 12 to 14% above the single crystal values of Bacon
  et al. 1973 and the recommended values of Butt et al. 1993, so Bragg
  intensities below d=1 Aa are 13% too low at 293K (7 to 11% at 77K).
  Their harmonic Cv is 76%, 50%, 23% and 8% above the Cv measured by Berg
  and Morrison 1957 at 5, 10, 20 and 50K. The NIST-JANAF entropy implies
  phonon energies 8.7% (100K) and 4.2% (298.15K) above those of the
  curves. Total cross sections are not affected (within 0.25%). The
  missing LO-TO splitting is not the cause: phonopy on the same force
  constants without it gives msd only 1.1% above those with it. The
  excess comes from how the curves were made (weight below 6 meV).
- **Proposed, not applied**: the curves of phonondb entry mp-23251 (NIMS
  Materials Data Repository) with the LO-TO splitting (`output/KBr_sg225_PotassiumBromide.ncmat`, same
  force constants as the file). Their msd at 293K agree with all precise
  measurements within 2%. Their frequencies are 4.9% below those measured
  at 90 K (Woods et al. 1963), 3.0-7.2% branch by branch and most on the
  TO branches (without the LO-TO splitting: 13.6-17.9% on the LO
  branches), as
  expected of a calculation near the room
  temperature volume (the TO frequency drops 7% from 2 to 290K, Lowndes
  and Martin 1969, and phonondb is 1.8% below the 290K value), and their
  Cv is 21% too high at 5 to 10K, 6% at 50K. Plus header fixes (title,
  melting point, dead phonondb address, OCLIMAX authors, DOIs, tool name).
- **Alternative** (`output/KBr_sg225_PotassiumBromide_shellmodel.ncmat`,
  own calculation): a shell model fitted to the 90 K frequencies (rms
  deviation 1.8%). Its Cv matches Berg and Morrison within 3.4% from 3 to
  100K and the JANAF entropy at 100K within 0.2%, but its msd at 293K are
  9 to 12% below the measured ones (the frequencies fall with rising
  temperature). Better for cryogenic use, worse at room temperature.
- **No candidate agrees** with all measurements within their
  uncertainties. The Cv of phonondb is above the measured Cp by more than
  its accuracy from 3 to 80K, that of the shell model from 10 to 50K (up
  to 3.4%), and the msd of the shell model are 9 to 12% below the precise
  measurements. The misfit is the softening of the phonons with rising
  temperature, which no single VDOS can follow, so no curve is spliced or
  adjusted.
- No measured total cross sections of KBr exist in EXFOR. The Br element
  data agree with liquid bromine within 1% from 0.03 to 3 eV. K is 8%
  below the K metal data of Joki et al. 1955, as known from K_sg229.

## Review of the existing file

The file cites COD 9008650 (Wyckoff, Crystal Structures vol. 1, 1963, via
AMCSD), a=6.6000 Aa. This is the value of the NBS powder pattern at 25C
(Swanson and Tatge 1953, NBS Circular 539 vol. I, p. 66-67, read in the
original), which also lists the earlier values reduced to Aa at 25C:

| Source | a [Aa] |
| --- | --- |
| COD 9008650 (Wyckoff 1963, file) | 6.6000 |
| NBS Circular 539 vol. I (Swanson and Tatge 1953), 25C | 6.6000 |
| Ott 1926, in NBS (kX converted to Aa, 25C) | 6.600 |
| COD 1010046 (Ott 1926, as published, kX) | 6.585(2) |
| Wasastjerna 1944, in NBS (from kX, last five lines) | 6.5916 |
| Vegard 1947, in NBS | 6.593 |
| COD 9009734 (Ahtee 1969, no temperature) | 6.5847 |
| mp-23251 (Materials Project, DFT) | 6.5891 |
| phonondb mp-23251 (PBEsol) | 6.5917 |

COD 1010046 gives Ott's value in kX as Aa (already in
UPSTREAM_ERRORS.md). COD 9009734 (Ahtee 1969, Ann. Acad. Sci. Fenn. A6
313, via AMCSD) is 0.23% below NBS. As 6.5847 kX = 6.5980 Aa, within
0.03% of NBS at 25C (thermal expansion 40.5e-6/K), it is probably also a
kX value taken as Aa. The paper was not checked (listed in
UPSTREAM_ERRORS.md). The density of the file, 2.7494 g/cm3, follows from
the cell (NBS quotes 2.7533 from older constants).

Other header points, not errors to be fixed by themselves (they go with the
proposed file):

- Title "Potassium Bromide, (KBr, ...)" with a stray comma.
- Phase range "0 to 1000K": NIST-JANAF Br-015 gives the melting point
  1007K.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp) no longer resolves.
  The calculation is in the NIMS Materials Data Repository.
- The OCLIMAX reference (J. Chem. Theory Comput. 16 (2020) 5212) lists
  A. I. Kolesnikov as an author. That paper is by Y. Q. Cheng and A. J.
  Ramirez-Cuesta only (Crossref, https://doi.org/10.1021/acs.jctc.0c00569).
  No DOIs are given.
- "converted with ncrystal_onlinedb2ncmat" names a tool that no longer
  exists.
- Br at (0,0,1/2) instead of (1/2,1/2,1/2) of the CIF: same 4b orbit,
  harmless.

## Sources

- COD 9008650, 1010046, 9009734 (CC0), mp-23251 structure and phonon DOS
  (Materials Project, CC BY 4.0).
- H. E. Swanson and E. Tatge, NBS Circular 539 vol. I (1953), p. 66-67,
  https://doi.org/10.6028/NBS.CIRC.539v1: KBr cell, earlier values,
  density.
- phonondb mp-23251 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/a9c62dd8-dc6f-411b-9f86-352f32b5d1b6,
  and the version of 2018-04-17 as archived by the WMD group, to compare
  the force constants behind the file.
- NIST-JANAF table Br-015 (KBr, crystal), Cp and S per mol of KBr. Cp
  below 272K is the calorimetry of Berg and Morrison 1957.
- W. T. Berg and J. A. Morrison 1957, Table 2: smoothed Cp and Cp-Cv of KBr
  from 2.5 to 270K (`input/berg1957_table2.csv`).
- A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W. Cochran 1963,
  Table III: phonon frequencies of KBr at 90K along [00z], [zz0] and
  [zzz] (`input/woods1963_table3.csv`). Tables II (optical frequencies at
  q=0, dielectric constants) and IV (nonsymmetric wave vectors, not used)
  in `input/woods1963_tables2-4.csv`.
- N. M. Butt et al. 1976: B of KBr at room temperature from neutron powder
  diffraction with a triple-axis spectrometer, with the structure factors
  corrected for a calculated thermal diffuse scattering (0.4 to 4.8% per
  reflection, Table 2, changing B by 0.08 Aa^2, p. 675, although Table 1
  does not mark the value as corrected), and their Table 1 of earlier room temperature B values of
  K and Br (`input/butt1976_table1.csv`).
- N. M. Butt, J. Bashir and M. Nasir Khan 1993, Table 1: recommended B of
  K and Br in KBr at 293K (`input/butt1993_table1_kbr.csv`).
- R. P. Lowndes and D. H. Martin 1969, Tables 2, 3 and 6: eps0, TO
  frequency and eps_inf of KBr at 2 and 290K
  (`input/lowndes1969_kbr.csv`).
- C. K. Shepard, J. G. Mullen and G. Schupp 1998: Debye-Waller factors of
  KBr (Moessbauer gamma-ray diffraction) from 90 to 900K. Only Debye
  temperatures of fits are given (KBr 197(5) K along h00, 224(10) K along
  hhh, with anharmonic terms, equal for K and Br), model dependent, not
  used for the plots.
- EXFOR search (`ncdataprep exfor`): `'KBR\b|K-BR\b|POTASSIUM.?BROM'
  --process ''` (40 subentries, scattering lengths and single points
  only), `'35-BR-CMP'` (none), `'19-K-CMP'` (Guber 2007, KCl only),
  `'35-BR-0\('` total cross sections up to 20 eV (Egelstaff and Taylor
  1950, 21376002, liquid bromine, and Koester et al. 1981, 21842019, two
  points). No total cross sections of KBr in the thermal range. For K:
  Joki et al. 1955 (11443003, K metal).
- The values of Table 1 of Butt et al. 1976 are cited on the validation
  page by their original publications (Pryor 1966, Meisalo and Inkinen
  1967, Atoji 1972, Bacon et al. 1973). The table dates Reid and Smith
  1973, the text and references 1970 (calculated, not shown). For Bacon
  et al. the table gives 2.39 and 2.36 Aa^2, the text 2.37(5) Aa^2 (mass
  weighted): the table values are used.

## Structure

Rock salt (Fm-3m), K at (0,0,0), Br at (1/2,1/2,1/2), a=6.6000 Aa. Bragg
cross sections of the structures compared (the other entries differ only
by the cell):

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

### Candidates

The VDOS curves of the file come from the phonondb force constants of
2018 without the LO-TO splitting: the force constants of the 2018
archive are identical to those of the NIMS entry (largest
difference 0), the 2018 phonopy.conf has no NAC tag, and the curves of
the file end at 18.25 meV like those without NAC (17.6 meV), while with
NAC the LO branch reaches 19.75 meV. The NIMS entry was analysed with
phonopy (`scripts/phonons.py`, Born charges Z*=+-1.131, eps_inf 2.604
(measured 2.36 to 2.39), 2x2x2 conventional supercell, PBEsol a=6.5917
Aa, 0.13% below the measured cell, no imaginary modes). Without NAC
phonopy gives msd at 293K of 0.02972 (K) and 0.02928 Aa^2 (Br), 1.1% above
those with NAC (`output/phonons.json`), against 0.03396 and 0.03394 Aa^2
of the curves of the file: their excess comes from how the curves were
made, not from the force constants. The shell model is described in Own
calculation.

| | msd at 293K, file | phonondb | shell model | phonopy (phonondb) | mean energy, file | phonondb | shell model |
| --- | --- | --- | --- | --- | --- | --- | --- |
| K | 0.03396 | 0.02997 | 0.02687 | 0.02941 Aa^2 | 12.84 | 13.03 | 13.83 meV |
| Br | 0.03394 | 0.02961 | 0.02657 | 0.02896 Aa^2 | 8.66 | 8.84 | 9.37 meV |

(msd from NCrystal for the curves, and from phonopy on a 53^3 mesh, still
about 2% low by the mesh extrapolation of the triage.) The total phonon DOS
of Materials Project (mp-23251, a=6.560 Aa) has a mean energy of 10.92
meV, close to phonondb (10.94 meV, file 10.75, shell model 11.60 meV).

The mean energies of the file are only 1.5 to 2% below phonondb, but it
has more weight at low energy: below 5 meV 4.6% (K) and 10.9% (Br),
phonondb 3.6% and 8.4%, shell model 3.0% and 6.8%. The E^2 extension below
the first grid point corresponds to a Debye temperature of 140 K
(phonondb 162 K, shell model 173 K, measured Cv at 3K 173 K). The low
energies set the msd and the low temperature heat capacity:

![VDOS](results/plots/vdos.svg)

### Phonon dispersion

Woods et al. measured the dispersion of KBr at 90K. The table gives the
length aq/2pi of the wave vector: along [zz0] and [zzz] it is sqrt(2) and
sqrt(3) times the coordinate (the printed 1.41 and 0.87 are X and L). The
modes of the calculations are named by their polarisation, which is pure
along these directions: L along the wave vector, T across it (along [zz0]
T along [001], the branch measured, which becomes LA at X, and T2 along
[1-10]), the lower of each pair acoustic, the higher optic. The TO
frequency at the zone centre measured by infrared transmission (Lowndes and
Martin 1969) is 3.687 THz at 2K and 3.418 THz at 290K (-7.3%). The LO
frequency follows from their dielectric constants (Tables 2 and 6) by the
Lyddane-Sachs-Teller relation, omega_LO = omega_TO sqrt(eps0/eps_inf)
(about 0.6%):

![Dispersion](results/plots/dispersion.svg)

Against the 70 distinct measured modes (each once: the four modes at X,
listed in Table III under [00z] and again under [zz0], counted under
[00z]). Without NAC means the force constants behind the file, not its
curves (made with OCLIMAX, with more weight below 6 meV):

| | mean | rms | largest | TA(X) | LA(X) | TO(Gamma) | LO(Gamma) | LO(X) | TA(L) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| measured [THz] | | | | 1.25 | 2.15 | 3.60 | 5.00 | 4.02 | 2.20 |
| phonondb | -4.9% | 5.2% | -10.5% | -4.5% | -2.5% | -6.8% | -4.5% | -9.1% | -6.5% |
| phonondb without NAC (force constants of the file) | -7.3% | 10.5% | -32.9% | -4.5% | -2.5% | -6.8% | -32.9% | -9.1% | -6.5% |
| shell model | +0.2% | 1.8% | +7.3% | -0.1% | +0.6% | -0.3% | -1.5% | -2.0% | -1.0% |

Branch by branch (as labelled by Woods et al., each mode once, the
points at Gamma and X on the [00z] branches, with the mean
and rms of the differences, from `scripts/plots.py`):

| branch | modes | phonondb | phonondb without NAC (force constants of the file) | shell model |
| --- | --- | --- | --- | --- |
| [00z] LA | 9 | -5.0%, 5.3% | -3.8%, 4.8% | -0.7%, 1.8% |
| [00z] TA | 8 | -4.9%, 5.0% | -4.9%, 5.0% | +0.5%, 1.8% |
| [00z] LO | 6 | -5.1%, 5.4% | -13.6%, 17.9% | -0.2%, 1.4% |
| [00z] TO | 6 | -6.6%, 6.6% | -6.6%, 6.6% | +0.1%, 0.5% |
| [zz0] LA | 6 | -4.6%, 4.9% | -3.3%, 3.8% | -0.2%, 2.2% |
| [zz0] TA | 5 | -3.2%, 3.5% | -3.1%, 3.5% | +2.4%, 3.6% |
| [zz0] LO | 4 | -3.9%, 4.0% | -16.3%, 20.6% | +0.2%, 1.2% |
| [zz0] TO | 2 | -7.2%, 7.2% | -7.2%, 7.2% | -0.2%, 0.4% |
| [zzz] LA | 6 | -4.1%, 4.2% | -3.7%, 3.7% | -0.3%, 1.3% |
| [zzz] TA | 8 | -5.5%, 5.9% | -6.5%, 6.8% | +0.8%, 2.6% |
| [zzz] LO | 6 | -3.0%, 3.1% | -17.9%, 21.1% | +0.2%, 0.4% |
| [zzz] TO | 4 | -7.1%, 7.1% | -4.8%, 5.0% | -0.1%, 0.5% |

phonondb is low on every branch, most on the TO branches (-6.6 to
-7.2%), whose zone centre mode softens most with temperature (-7.3% from 2
to 290K in the infrared data), and least on the LO branches along [zzz]
(-3.0%) and the TA branch along [zz0] (-3.2%). Without the LO-TO
splitting the branches differ mainly on the LO branches, 13.6 to 17.9% low
on average (rms up to 21%): along [zzz] the TO branch is closer (-4.8%)
and the TA branch further (-6.5%). The shell model is within 2.4% on
average on every branch (rms at most 3.6%, [zz0] TA).

phonondb is about 5% softer than the crystal at 90K, in the acoustic
(-4.7%) and the optic (-5.2%) modes alike. Its TO frequency (3.355 THz) is
9.0% below the 2K value and 1.8% below the 290K value: the PBEsol
calculation, at a cell close to the room temperature one, resembles the
crystal at room temperature. Woods et al. measured along [00z] and [zzz]
at 400K as well (p. 1028, Fig. 4): the TO frequencies fall by about 8% and
the LO frequencies by about 4% on average from 90 to 400K. Linear in
temperature, that is about 5.2% and 2.6% at 293K, against which the TO
branches of phonondb (-6.6 to -7.2% at 90K) are 1.4 to 2.1% low.

Against Lowndes and Martin (THz):

| | 290 K | 2 K | phonondb | shell model | file |
| --- | --- | --- | --- | --- | --- |
| TO | 3.418 | 3.687 | 3.355 (-1.8%, -9.0%) | 3.588 (+5.0%, -2.7%) | 3.355 (same force constants as phonondb) |
| LO (Lyddane-Sachs-Teller) | 4.925 | 5.071 | 4.776 (-3.0%, -5.8%) | 4.927 (+0.1%, -2.8%) | no LO-TO splitting, top 4.41 (-10.4%, -13.0%) |

(Differences against 290 K, then 2 K.) phonondb is closest to room
temperature in both modes: its LO is 3.0% low at 290 K, with an eps_inf
(2.60) 10% above the measured 2.36. The shell model, fitted at 90 K, lies
between the two temperatures, as expected. The curves of the file end
10% below the LO frequency at 290 K. Woods et al. measured LO(Gamma) at
5.00 THz at 90 K, between the 2 and 290 K values.

Table 4 of Lowndes and Martin prints the refractive index of KBr at 4 K
and 4678 Aa as 1.5738. The neighbouring values and their Sellmeier fit
(Table 5, within 4e-4 they state) point to 1.5838. The index is not
used here (eps_inf of Table 6 is).

### Displacements

Measured Debye-Waller factors of KBr at room temperature, as msd
B/(8 pi^2), against the candidates at 293K. Filled markers: corrected for
thermal diffuse scattering (in Butt et al. 1976 by calculation, which
changes B by 0.08 Aa^2, within its error). Butt et al. 1993 is a weighted mean of nine values, with and
without that correction, including some of the others:

![msd at room temperature](results/plots/msd_room.svg)

| | B_K | B_Br [Aa^2] | file K, Br | phonondb K, Br | shell model K, Br |
| --- | --- | --- | --- | --- | --- |
| Butt et al. 1976 (neutron powder, mean) | 2.33(9) | 2.33(9) | +15.1%, +15.0% | +1.6%, +0.3% | -9.0%, -10.0% |
| Bacon et al. 1973 (neutron, single crystal, TDS) | 2.39(5) | 2.36(5) | +12.2%, +13.5% | -1.0%, -0.9% | -11.3%, -11.2% |
| Butt et al. 1993 (recommended) | 2.36(4) | 2.38(4) | +13.6%, +12.6% | +0.3%, -1.8% | -10.2%, -11.9% |
| Meisalo and Inkinen 1967 (X-ray powder, TDS) | 2.45(15) | 2.23(15) | +9.4%, +20.2% | -3.4%, +4.8% | -13.5%, -6.0% |
| Pryor 1966 (neutron powder, TDS) | 2.17(30) | 2.67(30) | +23.6%, +0.4% | +9.1%, -12.4% | -2.3%, -21.5% |
| Atoji 1972 (neutron powder) | 2.6(2) | 2.5(2) | +3.1%, +7.2% | -9.0%, -6.5% | -18.4%, -16.1% |

The three precise values (uncertainties 2 to 4%) agree with phonondb
within 2%. The file is 12 to 15% above them, the shell model 9 to 12%
below. The older powder values scatter by +-10% between K and Br. Against
the temperature:

![msd](results/plots/msd.svg)

Bragg intensities of the proposed file against the file at 0.6, 0.8, 1,
1.5, 2 and 4 Aa: +15.1%, +15.1%, +14.6%, +11.0%, +7.4% and +2.3% at
293.15K (the file 13.1% low below d=1 Aa), +12.2%, +9.6%, +7.2%, +3.7%,
+2.2% and +0.6% at 77K. With the shell model +29% at d below 1 Aa at
293.15K. Total cross sections differ by at most 0.23% (proposed) and
0.39% (shell model) at 293.15K from 0.3 to 10 Aa.

### Decision

No candidate agrees with all measurements within their uncertainties:

- phonondb: Cv above the measured Cp by more than its accuracy from 3 to
  80K (+22.2% at 3K, +14.7% at 20K, +5.8% at 50K, +1.6% at 80K, against
  2%, 0.5% and 0.2%), msd at 293K within 2% of the precise values.
- Shell model: Cv above Cp by more than its accuracy from 10 to 50K (up
  to +3.4% at 15K, +0.4% at 50K), msd at 293K 9 to 12% below the precise
  values (uncertainties 2 to 4%).
- File: Cv up to 88% above Cp, msd 12 to 15% above.

The misfit of both candidates is the softening of the phonons with rising
temperature (the TO frequency falls 7.3% from 2 to 290K). A VDOS stiff
enough for the calorimetry below 100K gives displacements too small at
room temperature, and the reverse, so no spliced or adjusted curve would
do better than one of the two, and none is made.

The curves of the file are kept. The phonondb curves are written as the
proposed file (not applied): they agree with the measured displacements
at room temperature, where NCrystal is mostly used and where the
displacements set the Bragg intensities, and are closer to the calorimetry
than the file (Cv up to 150K, entropy up to 400K). The shell model curves
are the alternative for low temperatures. The choice is left to the
maintainer (see `open.json`).

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
2):

| | 100K | 200K | 298.15K |
| --- | --- | --- | --- |
| file | +0.5% | -3.5% | -6.3% |
| phonondb | +0.1% | -3.6% | -6.4% |
| shell model | -1.6% | -4.1% | -6.6% |

The phonon energies that give the JANAF entropy are higher than those of
the curves by:

| | 100K | 200K | 298.15K | 400K |
| --- | --- | --- | --- | --- |
| file | 8.7% | 6.5% | 4.2% | 1.9% |
| phonondb | 6.0% | 4.1% | 1.8% | -0.5% |
| shell model | 0.2% | -1.7% | -3.8% | -6.0% |

The measured entropy holds the softening with rising temperature, which
makes the shell model (90K frequencies) too stiff above 100K and the file
too soft everywhere:

![Heat capacity](results/plots/thermo.svg)

Below 100K, Cv of the curves against the Cv of Berg and Morrison (Cp less
their Cp-Cv, 1.5% of Cp at 100K), and the Debye temperatures from Cv:

| | 3K | 5K | 10K | 20K | 50K | 100K |
| --- | --- | --- | --- | --- | --- | --- |
| Debye temperature, measured | 173.1 | 169.9 | 158.8 | 161.7 | 179.3 | 182.5 K |
| file | +87.6% | +76.0% | +49.8% | +22.7% | +7.6% | +2.1% |
| phonondb | +22.2% | +20.7% | +20.8% | +14.7% | +6.3% | +1.7% |
| shell model | +1.1% | -0.1% | +2.0% | +2.3% | +0.9% | -0.0% |

The accuracy of the measurements is 2% at 3K, 0.5% from 10 to 20K and
0.2% above. The shell model, fitted only to the frequencies, reproduces
the calorimetry within 3.4% from 3 to 100K, but is above the measured Cp
by more than that accuracy from 10 to 50K (+2.0%, +3.4%, +2.3% at 10,
15 and 20K, +0.4% at 50K). phonondb is above it from 3 to 80K (+1.6% at
80K, +0.2% at 100K). The file is far off at low temperatures:

![Heat capacity below room temperature](results/plots/heatcapacity_low.svg)

No measured total cross sections of KBr (see Sources). File and candidates
at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Element data: NCrystal free atoms against EXFOR. Br against liquid
bromine (Egelstaff and Taylor 1950): mean ratio 1.011 (0.03 to 0.3 eV),
0.997 (0.3 to 3 eV), 0.990 (1 to 12 eV, 0.936 to 1.015 per point). Koester
et al. 1981: 0.973 at 1.26 eV and 0.935 at 5.19 eV, which rise with energy
in their data and are perhaps tails of Br resonances. The Br coherent
scattering length of NCrystal (6.795 fm) agrees with 6.78(4) fm of
Koester et al. and is 1.4% above 6.70(4) fm measured on KBr powder (Atoji
1972). K against K metal (Joki et al. 1955): 0.919, 0.917 and 0.922 in
the same ranges, the 8% deficit known from K_sg229.

![Elements](results/plots/elements.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against Berg and Morrison
1957 and NIST-JANAF from 3 to 300K, of the entropy up to 1000K, of the msd
of K and of Br against Butt et al. 1976 and Bacon et al. 1973 (the other
values of Table 1 of Butt et al. 1976 and Butt et al. 1993 on request), of
the phonon dispersion (Woods et al. 1963 and the infrared TO frequencies
of Lowndes and Martin, with the LO frequencies from their dielectric
constants, against phonondb and the shell model, phonondb
without NAC on request), and of the phonon spectra (no measured spectrum),
and the summary of `results/summary.md`. They are written for the proposed
`output/KBr_sg225_PotassiumBromide.ncmat` as the data file of the
material, with the shell model as extra data file, so the curves of
NCrystal 4.4.6 appear only in the README plots.

## Own calculation

`scripts/shellmodel.py` fits a shell model of the form of Cowley et al.
1963 (ncdataprep.rocksalt, dipole approximation, Ewald sums) to the 74
frequencies of Table III of Woods et al. (90K) without the repeats at
Gamma (70 distinct modes: the four at X, listed under [00z] and again
under [zz0], count twice), weighted by their
uncertainties, and to eps_inf = 2.39 at 2K (Lowndes and Martin, weighted
with 0.5%). Both ions are polarisable, with nearest neighbour short range
forces A, B and Br-Br forces A2, B2 between the shells, ionic charge Z,
and per ion the polarisability alpha (units of the primitive cell volume
v) and the short range polarisability d, at a=6.6000 Aa (the room
temperature cell: the parameters absorb the difference to the 90K cell).
The modes are matched to the published branches by polarisation, as for
the dispersion plot. The fit (scipy least_squares, from a generic start)
gives:

| A | B | A2 | B2 | Z | alpha_K [v] | d_K | alpha_Br [v] | d_Br |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 13.244 | -1.185 | -0.321 | 0.107 | 0.962 | 0.0291 | -0.091 | 0.0464 | 0.140 |

with chi^2 per point 0.45, mean deviation +0.2%, rms 1.8%, largest +7.3%
(TA along [zz0] at aq/2pi=0.4, measured 0.82(4) THz), eps_inf 2.389.
The parameters are
empirical: alpha_K (2.1 Aa^3) is larger and alpha_Br (3.3 Aa^3) smaller
than the free ion values, only their sum being fixed by eps_inf. The VDOS
per element and the msd come from a 36^3 shifted mesh with a Gaussian
broadening of 0.3 meV (`output/vdos_shellmodel.txt`,
`output/shellmodel.json`), and `scripts/produce.py` writes
`output/KBr_sg225_PotassiumBromide_shellmodel.ncmat` from them. The whole
script takes under a minute on one core.

## Open issues

- Keep the curves of the file, or take those of phonondb (proposed) or of
  the shell model, none of which agrees with all measurements: a choice
  for the maintainer, the default (keep) was
  taken (see `open.json`). If one is taken, the validation page is to be
  written for it as the data file.
- COD 9009734 (Ahtee 1969) probably in kX units: listed in
  UPSTREAM_ERRORS.md.
- A single VDOS can not follow the 5 to 7% softening of the phonons from
  low temperature to room temperature.

## References

- R. W. G. Wyckoff, Crystal Structures vol. 1 (1963), via COD 9008650.
- H. E. Swanson and E. Tatge, Standard X-ray diffraction powder patterns,
  NBS Circular 539, vol. I (1953), https://doi.org/10.6028/NBS.CIRC.539v1
- A. Togo and I. Tanaka, Scr. Mater. 108, 1 (2015),
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-23251,
  https://mdr.nims.go.jp/datasets/a9c62dd8-dc6f-411b-9f86-352f32b5d1b6
- W. T. Berg and J. A. Morrison, Proc. R. Soc. Lond. A 242, 467 (1957),
  https://doi.org/10.1098/rspa.1957.0189
- A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W. Cochran, Phys.
  Rev. 131, 1025 (1963), https://doi.org/10.1103/PhysRev.131.1025
- R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods, Phys.
  Rev. 131, 1030 (1963), https://doi.org/10.1103/PhysRev.131.1030
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308, 473 (1969),
  https://doi.org/10.1098/rspa.1969.0021
- N. M. Butt, N. Ahmed, M. M. Beg, M. A. Atta, J. Aslam and Q. H. Khan,
  Acta Cryst. A32, 674 (1976), https://doi.org/10.1107/S0567739476001435
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49, 171 (1993),
  https://doi.org/10.1107/S0108767392006974
- G. E. Bacon, D. H. Titterton and C. R. Walker, Z. Kristallogr. 137, 240
  (1973), https://doi.org/10.1524/zkri.1973.137.16.240
- V. Meisalo and O. Inkinen, Acta Cryst. 22, 58 (1967),
  https://doi.org/10.1107/S0365110X67000118
- A. W. Pryor, Acta Cryst. 20, 138 (1966),
  https://doi.org/10.1107/S0365110X66000252
- M. Atoji, Acta Cryst. A28, 663 (1972),
  https://doi.org/10.1107/S056773947200169X
- C. K. Shepard, J. G. Mullen and G. Schupp, Phys. Rev. B 57, 889 (1998),
  https://doi.org/10.1103/PhysRevB.57.889
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998),
  https://doi.org/10.18434/T42S31

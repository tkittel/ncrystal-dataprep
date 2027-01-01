# PbS_sg225_LeadSulfide

## Summary

- **File unchanged** (`results/PbS_sg225_LeadSulfide.ncmat` is the file of
  NCrystal 4.4.6). The structure and the cell, a=5.9362 Aa (Wyckoff 1963,
  COD 9008694, the NBS value at 26C), are right.
- **VDOS from unstable force constants**: the curves (phonondb of 2018 and
  OCLIMAX, by K. Ramic) come from the phonondb force constants of
  mp-21276 (PBEsol), whose transverse optic branch near the zone centre
  (-1.41 THz) and lowest branch at X (-3.47 THz) are imaginary, about 0.9%
  of all modes. Their msd are 8 to 12% (Pb) and 5 to 11% (S) below the
  Debye-Waller factors of Noda et al. 1987 (X-ray single crystal, 120 to
  298K). Their harmonic Cv is 1.6% below the calorimetry of Eastman and
  Rodebush 1918 (64 to 283K) on average (2.3% below 100K), which
  NIST-JANAF rejected above 200K as high, and within 2.1% of NIST-JANAF
  from 100 to 298.15K. Given the instability, they are
  surprisingly close to the measurements.
- **Proposed, not applied** (`output/PbS_sg225_LeadSulfide.ncmat`, own
  calculation): the curves of a shell model fitted to the phonon
  frequencies measured at 296K (Elcombe 1967, 58 values, rms deviation
  6.8%). msd 3 to 8% (Pb) and 9 to 14% (S) below Noda et al. 1987, Cv 0.9
  to 1.0% below Eastman and Rodebush (weak evidence, see Validation),
  within 2.0% of NIST-JANAF from 100 to 298.15K, and the lowest Debye
  temperature from Cv (132K near 12K) close to the 135K that Cardona et
  al. 2007 give from calorimetry down to 2K. Pb dominates the Bragg
  intensities (b^2 eleven times that of S), so the better Pb displacements
  matter most: at 293.15K the F^2 of the reflections at d = 0.50 to 1.05
  Aa are 1.7 to 7.0% (all indices even) and 5.2 to 19.8% (all odd) lower
  than with the file. But the NIST-JANAF entropy at
  100K is 4% (1.6 J/(K mol)) below that of the shell model and matches the
  file, which the available low temperature data can not settle (see Open
  issues). Plus header fixes (title, melting point, dead phonondb address,
  OCLIMAX authors, DOIs, tool name, mp-21276 no longer listed as
  compatible).
- **Alternatives** in `output/`: phonopy on phonondb mp-21276 with its Born
  charges (`_phonondb.ncmat`, Pb msd 15 to 19% low) and on the force
  constants of the Materials Project (`_mp.ncmat`, cell slightly distorted,
  S msd 16 to 21% low).
- No measured total cross sections of PbS exist in EXFOR. The element data
  are 1.8 to 2.6% (Pb) and up to 1.6% (S) below measured free atom cross
  sections at eV energies, as expected from the neutron-electron
  scattering, which NCrystal leaves out.

## Review of the existing file

The file cites COD 9008694 (Wyckoff, Crystal Structures vol. 1, 1963),
a=5.9362 Aa. This is the value of the NBS powder pattern at 26C (Swanson
and Fuyat 1953, NBS Circular 539 vol. II, p. 18-19, read in the
original). Other cells:

| Source | a [Aa] |
| --- | --- |
| COD 9008694 (Wyckoff 1963, file) | 5.9362 |
| NBS Circular 539 vol. II (Swanson and Fuyat 1953), 26C | 5.9362 |
| COD 9000001 (Ramsdell 1925) | 5.93 |
| COD 9013400, 9013401, 5000087, 9013402, 9013403 (Noda et al. 1987, 120, 150, 200, 250, 298K) | 5.9143, 5.9181, 5.9237, 5.9297, 5.9315 |
| phonondb mp-21276 (PBEsol) | 5.8677 |
| Materials Project force constants of mp-21276 (pheasy) | 5.9035 |
| mp-21276 structure (from its volume, see below) | 5.976 |

All COD entries are rock salt with the same sites and give Bragg cross
sections within 1.3% of the file (the cell only). The structure of
mp-21276 as served on 2026-12-29 is not cubic: spglib finds Pnma at a
tolerance of 0.001 to 0.01 Aa, Pmmn at 0.03 Aa and Fm-3m only at 0.1 Aa,
with a volume of 213.4 Aa^3 per four formula units (the file 209.2 Aa^3).
It is no longer listed as compatible in the proposed header, but cited
with a note, as for Rb_sg229. For UPSTREAM_ERRORS.md: the Materials
Project entry of galena is relaxed to a slightly distorted cell.

Header points, not errors to be fixed by themselves (they go with the
proposed file):

- Title "Lead sulfide (PbS, cubic, SG-225 / Fm-3m)": the agreed title
  (`docs/titles.md`) adds the mineral name galena.
- "Valid temperatures for this structure are 0 to 1391 K": NIST-JANAF
  Pb-008 gives the melting point 1386.5(15) K.
- "converted with ncrystal_onlinedb2ncmat" names a tool that no longer
  exists.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp) no longer resolves.
  The calculation is in the NIMS Materials Data Repository.
- The OCLIMAX reference lists A. I. Kolesnikov as an author. The paper is
  by Y. Q. Cheng and A. J. Ramirez-Cuesta only (Crossref,
  https://doi.org/10.1021/acs.jctc.0c00569). No DOIs are given.
- The header does not say that the force constants have imaginary modes.
- S at (0,0,1/2) instead of (1/2,1/2,1/2) of the CIF: same 4b orbit,
  harmless.

## Sources

- COD 9008694, 9000001, 9013400 to 9013403, 5000087 (CC0), mp-21276
  structure, force constants and phonon DOS (Materials Project, CC BY 4.0).
- H. E. Swanson and R. K. Fuyat, NBS Circular 539 vol. II (1953), p.
  18-19: PbS cell at 26C.
- phonondb mp-21276 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/6c97c259-6390-4865-a396-bdeca24bee2e,
  and the version of 2018-04-17 as archived by the WMD group, to compare
  the force constants behind the file.
- NIST-JANAF table Pb-008 (PbS, crystal), Cp and S per mol of PbS. Below
  300K it rests on Parkinson and Quarrington 1954 (20 to 260K) and
  Anderson 1932, above on drop calorimetry.
- M. M. Elcombe 1967, Table 1: phonon frequencies of natural galena at
  296K along [00z], [zz0] and [zzz] (`input/elcombe1967_table1.csv`), and
  from the text the elastic constants and eps_inf used for her models,
  C11=12.4(6), C12=3.3(3), C44=2.3(2) x 1e11 dyn/cm^2 and eps_inf=17.3(6).
  Table 2: the parameters of her rigid ion model I and shell models II to
  IV (`input/elcombe1967_table2.csv`), Table 3: the elastic constants and
  eps_inf of the models (`input/elcombe1967_table3.csv`, its column of
  measured values lists eps_inf = 17.2(0.34) of Schoolar and Zemel 1964,
  which the text calls in excellent agreement with the 17.3(6) used).
  The crystal had (1 to 2) x 1e19 free carriers per cm^3, which screen the
  LO mode at small wave vectors: at the zone centre and at (0.1,0.1,0.1)
  the table gives the observed value and one estimated without free
  carriers (6.70(25) and 6.68(25) THz), which are the ones fitted. The
  crystal was mounted with a (110) plane as scattering plane (p. 211), so
  the transverse modes along [zz0] are those polarised along [001] (their
  slope matches the TA along [00z], both set by C44).
- Y. Noda et al. 1987, Table 1: B of Pb and S at 120 to 298K from single
  crystal X-ray diffraction (Mo Kalpha, absorption and thermal diffuse
  scattering corrected, isotropic extinction refined), with the row of
  Noda et al. 1983 at 293K (Ag Kalpha), and from the text the neutron
  powder values at room temperature, B_Pb=1.1(1), B_S=1.0(3) Aa^2
  (`input/noda1987_table1_pbs.csv`). The COD entries of Noda et al. hold
  the same values as Uiso.
- N. M. Butt, J. Bashir and M. Nasir Khan 1993, Table 1: recommended B of
  PbS at room temperature, B+=1.36(10), B-=0.78(3) Aa^2, from two X-ray
  powder studies (`input/butt1993_table1_pbs.csv`).
- E. D. Eastman and W. H. Rodebush 1918, Table VI: Cp of galena from 64 to
  283K, error thought not to exceed 1% (`input/eastman1918_table6.csv`, per
  mol of PbS, which the magnitude shows although the tables are headed
  atomic heat capacities, converted with their 1 J = 0.2391 cal).
  NIST-JANAF (Pb-008) considered these values but rejected them above
  200K as high.
- M. Cardona et al. 2007 (arXiv 0705.1804, Phys. Rev. B 76, 075211): Cp
  of PbS from 1.8 to 270K, in figures only. Its text gives the Debye
  temperature from Cv: 210K for T to 0, a minimum of 135K at about 20K,
  about 230K above 230K, Cp-Cv=0.18 J/(K mol) at 280K (too small, see
  Validation), and their data agree with Parkinson and Quarrington within
  error bars. Used only as these numbers.
- A. H. Romero et al. 2008 (arXiv 0808.3152, Phys. Rev. B 78, 224302):
  lattice properties of PbS, PbSe and PbTe, measured data in figures
  only, not used.
- EXFOR search (`ncdataprep exfor`, all processes): `'\bPBS\b'`,
  `'GALENA'`, `'LEAD.?SULF|LEAD.?SULPH'`, `'PB.?S\b|PB-S\b|PB1S1'`,
  `'82-PB-CMP'`, `'16-S-CMP'`: only Fermi 1947 (12593019, 12593020,
  single points of scattering). No total cross sections of PbS. For the
  elements: Pb 22104002, 20603006, 11947005, S 30747002, 40615005,
  20603004.

## Structure

Rock salt (Fm-3m), Pb at (0,0,0), S at (1/2,1/2,1/2), a=5.9362 Aa. Bragg
cross sections of the structures compared (the entries differ only by the
cell):

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

### Candidates

The VDOS curves of the file come from the phonondb force constants of
2018: the force constants of the 2018 archive are identical to those of
the NIMS entry (largest difference 0), and its phonopy.conf has only the
DIM and PRIMITIVE_AXIS tags. The NIMS entry was analysed with phonopy
(`scripts/phonons.py`): Born charges Z*=+-3.700, eps_inf 8.48 (measured
17.3), 2x2x2 conventional supercell, PBEsol a=5.8677 Aa (1.2% below the
measured cell). Imaginary modes: TO at Gamma -1.41 THz, the lowest branch
at X -3.47 THz (the S longitudinal mode), 0.94% of the modes with NAC
(0.82% without). Modes below 0.05 THz are left out of the VDOS, so the msd
of S grows with the mesh (0.0135 to 0.0180 Aa^2 at 293K from 19^3 to
59^3). The force constants of the Materials Project for mp-21276
(pheasy, a=5.9035 Aa, no Born charges) are nearly stable (12
modes of 73000 imaginary, down to -0.14 THz near Gamma), but phonopy finds
only Cm symmetry: the TO at Gamma splits into 2.04, 2.35 and 2.56 THz and
the three X points differ. The shell model is described in Own
calculation.

| | msd at 293K, Pb | S [Aa^2] | mean energy, Pb | S [meV] | weight below 5 meV, Pb |
| --- | --- | --- | --- | --- | --- |
| file (NCrystal 4.4.6) | 0.01480 | 0.01447 | 7.54 | 19.83 | 0.128 |
| shell model (proposed) | 0.01558 | 0.01394 | 7.09 | 19.66 | 0.168 |
| phonondb with NAC | 0.01359 | 0.01515 | 7.73 | 20.13 | 0.083 |
| Materials Project | 0.01467 | 0.01277 | 7.59 | 21.05 | 0.107 |

![VDOS](results/plots/vdos.svg)

Grid start: NCrystal extends a VDOS below its first point as E^2. The
shell model curves are converged in the mesh from 1 meV (36^3 and 72^3
give the same g/E^2 within 0.2%), while below it the Gaussian broadening
of 0.3 meV raises g/E^2 (Pb: 1.15e6 at 0.5 meV against 1.00e6 at 1 meV,
in 1/eV^3 for the curve normalised to 1). Above 1 meV g/E^2 of Pb rises
quickly (by 26% from 1 to 2 meV, 52% to 2.5 meV), as the TA branches
soften, and at 1 meV it is still 27% above the Debye limit of the
elastic constants of the model (Debye temperature for T -> 0 218 K, g/E^2
of Pb 7.87e5). The curves start at 1 meV: 3.3% of the 1/E^2 weight of Pb
(and of S) lies below it, against 8.2% (Pb) and 6.2% (S) for a start at
2 meV, which gives a Pb msd at 293K 1.2% higher (0.01576 Aa^2, S 0.01390)
and a Debye temperature from Cv at 2K of 189 K instead of 201 K. If g/E^2
fell to the Debye limit below 1 meV, the Pb msd would be at most about
0.7% lower. The DFT curves (phonopy meshes) are noisy below 2 meV, where they
start.

### Phonon dispersion

Elcombe measured the dispersion of natural galena at 296K. The modes of
the calculations are named by their polarisation, which is pure along
these directions: L along the wave vector, T across it (along [zz0] T
along [001], the branch measured, and T2 along [1-10]), the lower of each
pair acoustic, the higher optic. For the DFT calculations, which have
imaginary modes (drawn as negative frequencies), the acoustic one of a
pair is instead the one in which Pb moves more, which holds across the
zone in PbS (mass ratio 6.5):

![Dispersion](results/plots/dispersion.svg)

Against the 58 measured values (with the LO values estimated without free
carriers):

| | mean | rms | median of abs. | TO(Gamma) | LO(Gamma) | TA(X) | LA(X) | TO(X) | LO(X) | TO(L) | LO(L) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| measured [THz] | | | | 1.95 | 6.70 | 1.20 | 1.64 | 2.65 | 2.77 | 5.82 | 7.13 |
| shell model | +0.4% | 6.8% | 4.1% | +18.1% | +3.4% | -8.7% | -1.9% | -0.7% | -3.0% | -13.5% | -3.1% |
| phonondb | -8.5% | 47.3% | 9.9% | imaginary | +4.4% | -14.3% | +10.2% | +10.1% | imaginary | +3.4% | -0.0% |
| Materials Project | +4.8% | 24.6% | 8.4% | +31.1% | -64.9% (no NAC) | -5.1% | +12.7% | +43.8% | +56.4% | +6.8% | +5.5% |

The VDOS curves of the file can not be compared with the dispersion
directly, but they come from the phonondb force constants. phonondb is
close to the measurements at L and for the LO branch, but its soft TO
branch near the zone centre and its unstable S mode near X are far off.
The Materials Project force constants have optic modes at X 44 to 56% too
high. The measured TO frequency at the zone centre, 1.95(15) THz
(corrected for the resolution), is very low: PbS is close to a
ferroelectric instability, which is what the DFT calculations exaggerate.

### Displacements

Measured Debye-Waller factors as msd B/(8 pi^2) against the candidates:

![msd](results/plots/msd.svg)

| | Pb, 120K | 150K | 200K | 250K | 298K | S, 120K | 150K | 200K | 250K | 298K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Noda et al. 1987, B [Aa^2] | 0.54(2) | 0.69(2) | 0.88(2) | 1.08(2) | 1.29(2) | 0.58(4) | 0.71(4) | 0.89(5) | 1.04(5) | 1.23(4) |
| file | -9.5% | -12.3% | -9.0% | -7.6% | -8.0% | -8.3% | -11.1% | -9.5% | -5.3% | -5.7% |
| shell model | -4.8% | -7.7% | -4.2% | -2.7% | -3.1% | -11.2% | -14.1% | -12.7% | -8.7% | -9.1% |
| phonondb | -16.7% | -19.4% | -16.4% | -15.1% | -15.5% | -4.5% | -7.3% | -5.4% | -0.9% | -1.2% |
| Materials Project | -10.3% | -13.0% | -9.8% | -8.4% | -8.8% | -17.8% | -20.8% | -19.8% | -16.3% | -16.8% |

At room temperature (293K) against the other measurements:

| | B_Pb | B_S [Aa^2] | file Pb, S | shell model Pb, S | phonondb Pb, S | Materials Project Pb, S |
| --- | --- | --- | --- | --- | --- | --- |
| Noda et al. 1983 (X-ray, Ag Kalpha) | 1.283(3) | 1.247(11) | -9.0%, -8.4% | -4.2%, -11.8% | -16.4%, -4.1% | -9.8%, -19.2% |
| Noda et al. 1987 (neutron powder) | 1.1(1) | 1.0(3) | +6.1%, +14.2% | +11.7%, +10.0% | -2.5%, +19.5% | +5.2%, +0.8% |
| Butt et al. 1993 (recommended, X-ray powder) | 1.36(10) | 0.78(3) | -14.1%, +46.4% | -9.6%, +41.1% | -21.2%, +53.3% | -14.9%, +29.2% |

The X-ray single crystal data (corrected for thermal diffuse scattering)
are the most precise. The two X-ray studies differ by 0.5% for Pb and
1.4% for S at 293 to 298K. The neutron powder values are 15% (Pb) and 19%
(S) lower, with uncertainties of 9% and 30%. The S value of Butt et al.
1993 is far below all others. No candidate fits both elements: the shell
model is best for Pb, phonondb for S, the file is in between. As Pb has
eleven times the b^2 of S, the Bragg intensities follow Pb. Per
reflection, at d = 0.50 to 1.05 Aa and 293.15K, F^2 of the proposed file
is 1.7% (440) to 7.0% (10 6 2) below that of the file for the
reflections with all indices even (Pb and S in phase) and 5.2% (531) to
19.8% (973) below for those with all odd (in opposite phase), at 77K
0.5 to 2.0% and 1.4 to 5.2% (phonondb +2.8 to +13.1% and +8.2 to +36.0%
at 293.15K, Materials Project +1.8 to +8.5% and -2.2 to -9.6%). The
Bragg cross sections of the polycrystal at wavelengths of 0.6, 0.8, 1,
1.5, 2 and 4 Aa are -4.3%, -4.0%, -3.4%, -2.0%, -1.3% and -0.4% from the
file at 293.15K, -2.8%, -1.9%, -1.3%, -0.6%, -0.4% and -0.1% at 77K
(phonondb +7.8% to +0.6% at 293.15K, Materials Project +2.0% to +0.3%).
Total cross sections differ by at most 0.81% (0.3 to 10 Aa) at
293.15K.

### Decision

The curves of the file are kept. Proposed, not applied: the shell model
curves, which rest on the measured phonon frequencies of the crystal at
room temperature instead of unstable DFT force constants, and which are
closer to the measured Pb displacements (which set the Bragg intensities),
to the calorimetry of Eastman and Rodebush (weak evidence, see
Validation) and to the lowest Debye temperature of Cardona et al. They
are further from the measured S
displacements and from the NIST-JANAF entropy below 300K (see
`open.json`).

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by 2),
and the change of the phonon energies implied by the JANAF entropy
(positive where the curves have the lower phonon energies):

| | Cv/Cp-1, 100K | 200K | 298.15K | 400K | entropy, 100K | 200K | 298.15K | 400K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| file | -0.6% | -1.9% | -2.1% | -2.8% | -0.1% | -0.8% | -1.6% | -2.3% |
| shell model | +0.2% | -1.7% | -2.0% | -2.8% | +4.1% | +3.0% | +2.1% | +1.4% |
| phonondb | -1.2% | -2.1% | -2.2% | -2.9% | -2.2% | -2.8% | -3.6% | -4.2% |
| Materials Project | -2.6% | -2.5% | -2.4% | -3.0% | -3.6% | -4.4% | -5.2% | -5.8% |

Cp - Cv = T V beta^2 K_T, with the linear expansion of the cells of Noda
et al. 1987 (1.69e-5/K fitted from 120 to 298K, 1.98e-5/K from 120 to
250K, as the cell at 298K lies below the trend) and the bulk modulus of
the elastic constants used by Elcombe, (C11 + 2 C12)/3 = 63 GPa, is 1.3
to 1.8% of Cv at 100K, 1.7 to 2.4% at 150K and 3.2 to 4.3% at 298.15K.
So the deficit of the harmonic Cv against the Cp of NIST-JANAF, 2.0 to
2.4% at 298.15K, is within Cp - Cv. Cardona et al. give Cp - Cv = 0.18
J/(K mol) at about 280K (arXiv 0705.1804, p. 2), which is what their equation (1)
gives with the linear instead of the volume expansion coefficient (the
volume coefficient gives 1.4 to 2.0 J/(K mol)). From about 150K Cp - Cv
is larger than the differences between the candidates (1.4% at 150K,
0.4% at 298.15K), so the heat capacity plot of the validation page ends
at 150K. The entropies at 298.15K are 91.34 (JANAF), 90.56 (file), 92.35
(shell model), 89.58 (phonondb) and 88.77 J/(K mol) (Materials Project).
From 100 to 298.15K JANAF gains 50.05 J/(K mol), the file 49.33 and the
shell model 49.44: the difference between file and shell model lies
below 100K.

![Heat capacity](results/plots/thermo.svg)

Below room temperature: Debye temperatures from Cv, and Cv against Cp of
Eastman and Rodebush (circles) and NIST-JANAF (squares):

![Heat capacity below room temperature](results/plots/heatcapacity_low.svg)

| | Cv/Cp(Eastman)-1, below 100K | above 100K | Debye temperature from Cv, 2K | 10K | 20K | 50K | 230K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cardona et al. 2007 (text) | | | 210 (T to 0) | | minimum 135 (about 20K) | | about 230 |
| file | -2.3% | -1.3% | 169 | 141 | 148 | 196 | 231 |
| shell model | -0.9% | -1.0% | 201 | 134 | 142 | 191 | 229 |
| phonondb | -3.1% | -1.7% | 179 | 147 | 152 | 198 | 235 |
| Materials Project | -4.9% | -2.4% | 166 | 143 | 150 | 203 | 242 |

The shell model is closest to Eastman and Rodebush below 100K and to the
low temperature Debye temperatures that Cardona et al. give (their T to 0
value includes calculations, the elastic constants of the shell model
give 218 K). This is weak evidence: the Cp of Eastman and Rodebush
scatters by about 1% point to point, about their stated error and the
difference between file and shell model below 100K (1.4 points), at 100K
it is 0.9% above NIST-JANAF, and NIST-JANAF, whose Cp below 300K rests on
Parkinson and Quarrington 1954 and Anderson 1932, rejected it above 200K
as high (table Pb-008, text).

No measured total cross sections of PbS (see Sources). File and proposed
file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Element data: NCrystal free atoms against EXFOR. Pb: mean ratios 0.982
(22104002, 20603006, single points at 0.3 to 12 eV) and 0.974 (11947005,
1 to 12 eV, 0.919 to 1.021 per point). S: 1.004 and 1.002 from 0.03 to 0.3
eV (30747002, 40615005), 0.985 to 0.996 from 0.3 to 3 eV, 0.984 to 0.993
from 1 to 12 eV. The 1.8 to 2.6% deficit of Pb at eV energies is about the
neutron-electron scattering term (2 Z |b_ne| / b, 2.3% for Pb, 1.5% for
S), which is in the measured free atom cross sections but not in the
NCrystal element data.

![Elements](results/plots/elements.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against Eastman and
Rodebush 1918 and NIST-JANAF up to 150K, of the entropy against
NIST-JANAF, of the
msd of Pb and of S against Noda et al. 1987, Noda et al. 1983 and the
neutron powder values (Butt et al. 1993 on request), of the phonon
dispersion (Elcombe 1967 against the shell model, phonondb and the
Materials Project on request), and of the phonon spectra (no measured
spectrum), and the summary of `results/summary.md`. They are written for
the proposed `output/PbS_sg225_LeadSulfide.ncmat` as the data file of the
material, with the phonondb and Materials Project files as extra data
files, so the curves of NCrystal 4.4.6 appear only in the README plots.

## Own calculation

`scripts/shellmodel.py` fits a shell model of the form of Cowley et al.
1963 (ncdataprep.rocksalt, dipole approximation, Ewald sums) to the 58
values of Table 1 of Elcombe 1967 (296K), with the LO values estimated
without free carriers at the zone centre and at (0.1,0.1,0.1) instead of
the observed screened ones, weighted by their uncertainties, and to the
elastic constants C11, C12 and C44 (from the sound velocities at a wave
vector of 0.01 x 2pi/a) and eps_inf=17.3(6), as used by Elcombe. Both ions
are polarisable, with nearest neighbour short range forces A, B, Pb-Pb
forces A1, B1 and S-S forces A2, B2 (between the shells), ionic charge Z,
and per ion the polarisability alpha (units of the primitive cell volume
v) and the short range polarisability d, at a=5.9362 Aa. eps_inf of the
model comes from the shell displacements in a uniform field with the
cores fixed (with the coupling of the shells by the nearest neighbour
forces) and the Lorentz field. The modes are matched to the published
branches by polarisation, as for the dispersion plot. The fit (scipy
least_squares, best of a generic start and the best of 25 random starts
of a trial run, which found the same minimum) gives:

| A | B | A1 | B1 | A2 | B2 | Z | alpha_Pb [v] | d_Pb | alpha_S [v] | d_S |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 43.197 | -7.324 | -5.736 | 0.686 | 0.465 | 0.106 | 2.157 | 0.0975 | -0.365 | 0.1218 | 1.125 |

with chi^2 per frequency 5.1, mean deviation +0.4%, rms 6.8% (0.24 THz),
largest +19.6% (TA along [zzz] at zeta=0.1, measured 0.46(3) THz), C11,
C12, C44 = 11.09, 2.82, 2.32 x 1e11 dyn/cm^2 and eps_inf 14.0. The model
can not reach the measured eps_inf (17.3) and the low TO frequency
(1.95 THz, model 2.30 THz) together, nor the equal long wave slopes of
the TA branches along [00z] and [zz0] (both set by C44, the measured
ones differ by 7% at zeta=0.2), and the TO branch along [zzz] is 11 to
14% low at zeta=0.3 to 0.5. The parameters are empirical (Z=2.16,
both polarisabilities large). A nine parameter model without the Pb-Pb
forces was not tried separately. The VDOS per element and the msd come
from a 36^3 shifted mesh with a Gaussian broadening of 0.3 meV
(`output/vdos_shellmodel.txt`, `output/shellmodel.json`), and
`scripts/produce.py` writes `output/PbS_sg225_LeadSulfide.ncmat` from
them, with the curves from 1 meV (see Candidates). The fit takes a few seconds, the whole script about a minute on one
core.

The same script recalculates Elcombe's models I to III from her Table 2
(`elcombe_models` in `output/shellmodel_fit.json`), with (12) as A, B,
(11) as A1, B1 and (22) as A2, B2:

| | rms | mean | chi^2 per frequency | C11, C12, C44 [1e11 dyn/cm^2] | printed (Table 3) | eps_inf | printed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| model I (rigid ion) | 20.6% | -7.9% | 61.0 | 7.05, 2.81, 1.53 | 6.97, 2.72, 1.51 | 1 | 1.00 |
| model II | 9.3% | -1.4% | 9.4 | 10.39, 3.73, 1.90 | 10.27, 3.70, 1.89 | 10.27 | 10.22 |
| model III | 7.0% | -1.1% | 6.4 | 10.56, 2.92, 2.25 | 10.85, 2.84, 2.25 | 13.54 | 13.79 |
| own fit | 6.8% | +0.4% | 5.1 | 11.09, 2.82, 2.32 | | 14.00 | |

The recalculated elastic constants and eps_inf agree with the printed
ones within 3% (the parameters are printed to two or three digits, A(12)
of model III as 42(5)), so the conventions match. The own fit is
Elcombe's model III refitted (A, B, A1, B1, A2, B2, Z = 43.2, -7.32,
-5.74, 0.69, 0.47, 0.11, 2.16 against her 42, -7.2, -5.4, 0.6, 0.3, 0.12,
2.14, polarisabilities within 1%), a little closer to the frequencies.
Her best model IV (chi 1.31 against 2.59 for model III, C11, C12, C44 =
11.39, 2.89, 2.72 and eps_inf 17.03) adds a shell-shell ratio alpha_s =
-21(16) and the parameters beta_T(12) = beta_T(21) = 3.8(5) of the form of
Cochran et al. for PbTe, which `ncdataprep.rocksalt` does not take: not
recalculated, its VDOS is in a figure only.

## Open issues

- Keep the curves of the file, or take those of the shell model
  (proposed): a choice for the maintainer, the default (keep) was taken
  (see `open.json`). If taken, the validation page is written for it.
- The heat capacity below 100K: NIST-JANAF (entropy 41.30 J/(K mol) at
  100K) matches the file (41.24), the shell model gives 42.91. Cardona et
  al. give a lowest Debye temperature of 135K (shell model 132K, file
  139K, phonondb 144K, Materials Project 141K, all near 12K), with their
  data only in figures. The table of Parkinson and Quarrington 1954
  (paper wanted, see `open.json`) would settle it.
- mp-21276 is a distorted cell in the Materials Project: for
  UPSTREAM_ERRORS.md.
- The free carriers of natural galena ((1 to 2) x 1e19 per cm^3 in the
  crystal of Elcombe) lower the LO frequency near the zone centre, which
  a VDOS can not follow. It matters little for the VDOS.

## References

- R. W. G. Wyckoff, Crystal Structures vol. 1 (1963), via COD 9008694.
- H. E. Swanson and R. K. Fuyat, Standard X-ray diffraction powder
  patterns, NBS Circular 539, vol. II (1953),
  https://doi.org/10.6028/NBS.CIRC.539v2
- A. Togo and I. Tanaka, Scr. Mater. 108, 1 (2015),
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-21276,
  https://mdr.nims.go.jp/datasets/6c97c259-6390-4865-a396-bdeca24bee2e
- A. Jain et al., APL Materials 1, 011002 (2013),
  https://doi.org/10.1063/1.4812323 (Materials Project, mp-21276)
- M. M. Elcombe, Proc. R. Soc. Lond. A 300, 210 (1967),
  https://doi.org/10.1098/rspa.1967.0166
- R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods, Phys.
  Rev. 131, 1030 (1963), https://doi.org/10.1103/PhysRev.131.1030
- Y. Noda, K. Masumoto, S. Ohba, Y. Saito, K. Toriumi, Y. Iwata and I.
  Shibuya, Acta Cryst. C43, 1443 (1987),
  https://doi.org/10.1107/S0108270187091509
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49, 171 (1993),
  https://doi.org/10.1107/S0108767392006974
- E. D. Eastman and W. H. Rodebush, J. Am. Chem. Soc. 40, 489 (1918),
  https://doi.org/10.1021/ja02236a005
- M. Cardona, R. K. Kremer, R. Lauck, G. Siegle, J. Serrano and A. H.
  Romero, Phys. Rev. B 76, 075211 (2007),
  https://doi.org/10.1103/PhysRevB.76.075211 (arXiv 0705.1804)
- A. H. Romero, M. Cardona, R. K. Kremer, R. Lauck, G. Siegle, J. Serrano
  and X. C. Gonze, Phys. Rev. B 78, 224302 (2008),
  https://doi.org/10.1103/PhysRevB.78.224302 (arXiv 0808.3152)
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998),
  https://doi.org/10.18434/T42S31

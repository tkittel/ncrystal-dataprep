# ZnF2_sg136_ZincFlouride

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, so there is no quick fix.
- **Proposed, not applied** (`output/ZnF2_sg136_ZincFlouride.ncmat`):
  - uij added for both sites, with the shapes measured by synchrotron
    X-ray diffraction at 293 K (O'Toole and Streltsov 2001, COD 2103615).
    F is strongly anisotropic (anisotropy 0.84, largest along [1-10]), Zn
    moderately (0.27). F is listed at (x,x,0) as in the CIF files.
  - VDOS curves of the phonondb calculation of mp-1873 (PBEsol, Born
    charges) with the phonon energies scaled: by 1.033 above 30 meV (the
    mean ratio of the measured to calculated Raman frequencies of the Eg,
    A1g and B2g modes) and by 1.076 below 15 meV (fitted to the heat
    capacity of Stout and Catalano 1955 up to 150 K), linear in between.
    An empirical correction, the last resort of `docs/process.md`: no
    single candidate agrees with the calorimetry. It also moves the msd at
    293 K further from the only X-ray Ueq, the Cv from 150 to 300 K
    further below Cp minus an estimated Cp-Cv, and the infrared TO modes
    from 30 to 48 meV above the measured ones (see Choice).
  - Header following `docs/ncmat_style.md`.
- The curves of the file are too soft: their harmonic Cv is 32% above the
  measured Cp at 20 K, 16% at 50 K and 6.3% at 100 K, and their entropy at
  298.16 K 4.6% too high (27 times the stated error). phonondb is a little
  better (24%, 12%, 4.9%, +3.4%), but its Raman frequencies are 3% low and
  its B1g mode 17% low. The force constants of the Materials Project
  (mp-1873, pheasy, with Born charges) give Cv 11 to 14% above Cp from 19
  to 53 K, S +2.9%, Raman frequencies as phonondb and sound velocities 2
  to 9% fast.
- Header problems of the file, to fix with any change of it: the tool name
  ncrystal_onlinedb2ncmat, no journal in the Baur and Khan reference, a
  dead phonondb address, a third author (Kolesnikov) wrongly given for the
  OCLIMAX paper, a line of 81 characters, the phase range not in the
  style wording, COD 2103615 and 9009079 (which agree) not listed as
  compatible, F at (.1976,.8024,1/2) rather than (x,x,0) of the CIF file
  (same orbit 4f).
- The file name misspells Fluoride (listed in FILE_NAMES.md).

## Review of the existing file

Structure: COD 9007539 (Baur and Khan 1971, Acta Cryst. B 27, 2133, via
AMCSD) has a=4.7048, c=3.1338 Aa and F at x=0.3024(16). Its ZnF2 values
are least-squares refinements of older hk0 film data, with beta33 not
refined (paper, Table 1). The synchrotron refinement of O'Toole and
Streltsov 2001 (COD 2103615: a=4.7038(15), c=3.1336(7) Aa, x=0.30350(9),
293 K, R=0.014) and Wyckoff 1963 (COD 9009079: 4.7034, 3.1335 Aa, x=0.303)
agree: Bragg cross sections within 0.3 to 0.9% (0.5 to 7 Aa), Zn-F
distances 2.012 and 2.045 Aa (file) against 2.019 and 2.040 Aa (COD
2103615). Stout and Catalano quote a=4.7034, c=3.1335 Aa (Stout and Reed
1954). The density, 4.9501 g/cm3, follows from the cell. The structure is
kept (published source, not shown wrong), and the two other entries are
listed as compatible in the proposed file.

mp-1873 is cited as compatible, and is: its CIF (relaxed, a=4.7029,
c=3.1329 Aa, F at x=0.3031) gives Bragg cross sections within 0.9% of
those of the file, Zn-F 2.016 and 2.042 Aa. Its phonon calculation
(pheasy) uses another cell, a=4.7193, c=3.1376 Aa, and the phonondb entry
the PBEsol cell a=4.7215, c=3.1379 Aa (0.4% and 0.1% larger than
measured), F at x=0.3038.

Phase range: 1145 K (872 C) is the melting point. Stout and Catalano
quote 875 C for melting in nitrogen (Haendler et al. 1952). Kept, in the
style wording.

Header, against `docs/ncmat_style.md`:

- "Structure converted with ncrystal_onlinedb2ncmat from:" names a tool
  which no longer exists. The Baur and Khan reference has no journal.
- "Valid temperatures for this structure are 0 to 1145 K." is not the
  style wording.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp) no longer resolves.
  The entry is in the NIMS Materials Data Repository
  (https://mdr.nims.go.jp/datasets/e9b6a153-cb57-4617-9c5d-51f828920c87).
- The OCLIMAX reference gives three authors: the paper (doi
  10.1021/acs.jctc.0c00569) has only Cheng and Ramirez-Cuesta. One of its
  lines has 81 characters.
- COD 2103615 and 9009079 agree with the structure but are not listed.
- F is at (.1976,.8024,1/2), the CIF files have (x,x,0): the same orbit
  (4f), so nothing changes without uij, but uij taken from a CIF need U12
  negated at the position of the file. The proposed file lists (x,x,0).

None of these is an error of the data, so the file stays as it is until
the maintainer decides (`open.json`). The proposed file fixes all of them.

Element data: NCrystal's free Zn cross section (scattering 4.007 b plus
1/v absorption) is within 0.5% and 0.1% of Koester et al. 1985 (EXFOR
21980010, Zn metal and compounds) at 1.26 and 5.19 eV, and 1.1% below
Dilg 1974 (20602017) at 18.8 eV. Koester's values at 18.8 and 132 eV are
1.4% and 8.2% below (resonance region, not a test of the thermal data).
F: Koester et al. 1979 (21660011, MgF2 powder) agree within 0.4% at 1.26
and 5.19 eV with free Mg plus 2 F.

## Sources

- COD 9007539, 2103615, 9009079 (CC0). phonondb mp-1873 (A. Togo, PBEsol,
  with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/e9b6a153-cb57-4617-9c5d-51f828920c87
- Materials Project mp-1873 (CC BY 4.0): CIF and the force constants of
  its phonon calculation (pheasy, 3x3x4 supercell) with the Born charges
  and dielectric tensor of the same calculation (`input/mp-1873_born.json`,
  applied by `phonons.load_mp`).
- J. W. Stout and E. Catalano 1955: heat capacity of ZnF2 by adiabatic
  calorimetry from 11 to 299 K (269.44 g of crystals grown from the melt
  in HF, crushed to 0.5 to 4 mm), Table I (measured points, Delta H /
  Delta T at the mean temperature) and Table II (smoothed Cp, S, H-H0 from
  15 to 300 K, S(298.16 K) = 17.61(3) cal/(K mol), 0.008 cal/(K mol)
  extrapolated below 10 K). Stated accuracy of the smoothed values: 3% at
  15 K, 1% at 20 K, 0.2% from 40 to 200 K, 0.5% at 300 K. From
  independent transcriptions of the tables, in
  `input/stout1955_table1.csv` and `input/stout1955_table2.csv`. These
  are the measurements behind the NBS tables (Wagman et al. 1982).
- N. J. O'Toole and V. A. Streltsov 2001 (COD 2103615): uij of Zn and F
  at 293 K from synchrotron X-ray diffraction on a single crystal sphere
  (Photon Factory BL14A, 0.84 Aa, corrected for absorption and Zachariasen
  extinction), Ueq 0.00876(5) (Zn) and 0.01231(12) Aa^2 (F).
- W. H. Baur and A. A. Khan 1971 (COD 9007539): uij of an older X-ray
  refinement of film data (hk0 only, U33 not refined), only shown in the
  uij comparison.
- S. P. S. Porto, P. A. Fleury and T. C. Damen 1967, Table I: Raman
  frequencies of ZnF2 at room temperature, B1g 70, Eg 253, A1g 350, B2g
  522 cm-1 (`input/porto1967_table1.csv`, from an independent
  transcription, checked against the page). Tables II and III (p. 523):
  infrared TO (Eu 173, 244, 380, A2u 294 cm-1) and LO frequencies (Eu
  227, 264, 498, A2u 488 cm-1) of ZnF2, quoted from A. S. Barker, Jr.,
  Phys. Rev. 136 (1964) A1290 (not read, temperature not stated by Porto
  et al.), in `input/porto1967_tables2_3.csv`.
- D. S. Rimai 1977: elastic constants of ZnF2 from 4.2 to 300 K, the room
  temperature values as given in the abstract (C11 125.5, C12 91.8, C13
  83.0, C33 192.2, C44 39.5, C66 80.7 GPa), in
  `input/rimai1977_abstract.csv`. Sound velocities from them with the
  density of the file.
- M. Steiner et al., Phys. Rev. B 50 (1994) 13355 (read): 67Zn Moessbauer
  spectroscopy (93.31 keV) of ZnF2 single crystals, Table III transcribed
  (`input/steiner1994_table3.csv`). Lamb-Moessbauer factors at 4.2 K
  along the principal axes of the electric field gradient at Zn,
  2.4(1)% along c (x), 2.3(2)% and 1.4(2)% in the ab plane (y, z: which
  of [110] and [1-10] each is is not fixed by the data), statistical
  errors only. With <x^2> = -ln(f)/k^2 (k = 47.29 1/Aa) these give
  0.00167 Aa^2 along c and 0.00169 and 0.00191 Aa^2 in the plane, a mean
  (Ueq of Zn) of 0.00175(3) Aa^2. The abstract gives the same values for
  1.1 to 4.2 K: they are those of 4.2 K. The table also gives
  the Lamb-Moessbauer factor of a powder (their earlier work, 1.23(7)% at
  4.2 K, lower than the single crystals, which they ascribe to defects)
  and the centre shift relative to 4.2 K, both at 4.2 to 55.3 K, and the
  values of the shell model of Benoit and Giordano 1988 (f along the
  three axes 2.98, 1.74 and 1.03%, mean msd 0.00181 Aa^2, more
  anisotropic than measured). The parameters of that model are not
  given. Radiation damage, which lowers f, was avoided by reducing the
  dose until no effect was seen (p. 13359).
- T. Chatterji, M. Zbiri and T. C. Hansen 2011 (arXiv 1104.3529): neutron
  powder diffraction from 1.8 to 320 K, negative thermal expansion below
  75 K, lattice parameters and expansion coefficients only in figures (not
  digitised). No displacements.
- C. K. Gan, A. I. Al-Sharif, A. Al-Shorman and A. Qteish, RSC Adv. 12
  (2022) 26588 (arXiv 2209.10087, the preprint read): expansion of ZnF2
  calculated with DFT (Grueneisen formalism), alpha_a 5.6, alpha_c 8.9,
  alpha_v 20.0e-6/K at 300 K (p. 7, text). Their Fig. 4 shows the
  measured alpha_v of Chatterji et al. above the calculated one from about
  60 to 140 K, so the calculated value at 300 K may be low. Used for
  Cp-Cv (below).
- K. V. Krishna Rao and S. V. Nagender Naidu, Proc. Indian Acad. Sci. A
  58 (1963) 296, https://doi.org/10.1007/BF03046391: X-ray thermal
  expansion of ZnF2 (not held, no free copy found, requested in
  `open.json`).
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''`):
  `'\bZNF2\b'`, `'ZN-?F2'`, `'ZINC.?FLUOR'`, `'30-ZN-CMP'`: nothing.
  `'9-F-CMP'`: Teflon, fluoropolymers and MgF2 only. No total cross
  sections of ZnF2, so no cross section plot on the validation page.
- Searched (OpenAlex, Crossref) without finding open access tables:
  inelastic neutron spectra or measured dispersion of ZnF2 (none found
  at all), infrared spectra against temperature (Balkanski et al. 1966,
  Giordano and Benoit 1988), lattice dynamics models (Benoit and
  Giordano 1988), Raman frequencies against temperature (Giordano and
  Sauvajol 1988), the elastic constants below room temperature (Rimai
  1977). Iishi 1969 (Mineral. J. 6, 77, open access) has a zone centre
  force field only.

## Structure

Rutile structure (P4_2/mnm), Zn at (0,0,0) (2a, site symmetry mmm), F at
(x,x,0) (4f, m.mm), x=0.3024. Bragg cross sections of the proposed file
(with uij), the file of NCrystal, the three COD files and the CIF of
mp-1873:

![Structures compared](results/plots/structures.svg)

The CIF files are loaded with the msd of the proposed file (and their own
uij shapes where they have them), so they differ only by structure: 0.3%
(COD 2103615), 0.4% (COD 9007539), 0.9% (COD 9009079, no uij) and 0.9%
(mp-1873, no uij) in mean absolute Bragg cross section. The file of NCrystal
differs by 3.1%, from its softer VDOS (msd 15% (F) and 18% (Zn) higher at
293 K) and its missing uij.

**uij** (Aa^2, principal values along [110], [1-10] and [001] for F at
(x,x,0) and for Zn, with anisotropy = (max-min)/Ueq):

| | F [110] | F [1-10] | F [001] | F anis. | Zn [110] | Zn [1-10] | Zn [001] | Zn anis. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| O'Toole and Streltsov 2001, X-ray, 293K | 0.0079 | 0.0182 | 0.0108 | 0.84 | 0.0081 | 0.0103 | 0.0079 | 0.27 |
| Baur and Khan 1971, X-ray film (U33 not refined) | 0.0093 | 0.0145 | 0.0105 | 0.45 | 0.0076 | 0.0090 | 0.0078 | 0.16 |
| phonondb (phonopy), 293K | 0.0071 | 0.0199 | 0.0087 | 1.08 | 0.0071 | 0.0095 | 0.0060 | 0.46 |
| Materials Project mp-1873 (phonopy), 293K | 0.0068 | 0.0196 | 0.0083 | 1.11 | 0.0067 | 0.0089 | 0.0056 | 0.47 |
| phonondb curves per axis, scaled, 293K | 0.0065 | 0.0177 | 0.0079 | 1.05 | 0.0063 | 0.0083 | 0.0054 | 0.44 |

All agree on the order of the axes: F moves most along [1-10], normal to the
Zn-F bond in the (001) plane, the displacement of the B1g mode. The phonondb
shapes are more anisotropic than measured (F 1.08 against 0.84, Materials
Project 1.11), as for MgF2, and its B1g mode is 17% below the Raman
frequency, which makes the [1-10] motion of F too large. The scaling of the
energies (below) hardly changes the shapes. So the proposed file takes the
measured shapes of O'Toole and Streltsov, the best refinement (all
components refined, extinction corrected). The structure factor check
(`compare.check_uij`) gives 5e-14 for the uij as listed and 7 with U12 of F
negated. NCrystal uses one shape at all temperatures: phonondb gives F
anisotropy 0.78 at 52 K and 1.14 at 900 K (Zn 0.33 and 0.47), so the shape
measured at 293 K is a fair choice for 50 to 900 K.

Bragg cross sections (VDOS of the file) with the measured uij, with those
of phonondb and of Baur and Khan, and without uij:

![uij compared](results/plots/uij.svg)

Without uij the Bragg cross section differs from that with the measured
ones by 1.0% rms (up to 0.037 barn/atom), with the phonondb or Baur and
Khan shapes by 0.5% rms.

## Dynamics

### Candidates

- **File** (NCrystal 4.4.6): phonondb (2018) through OCLIMAX (K. Ramic),
  grids from 6.5 (F) and 7.0 meV (Zn) to 65.5 meV, filled with E^2 below.
  msd at 293.15 K: F 0.01252, Zn 0.00808 Aa^2, mean energies F 34.74, Zn
  22.87 meV.
- **phonondb mp-1873** (NIMS repository, PBEsol, Born charges, no
  imaginary modes), analysed with phonopy (`scripts/phonons.py`): partial
  and per-axis VDOS (Gaussian smearing on a 71x71x105 mesh), uij, the
  frequencies at Gamma, the sound velocities and the branches along
  Gamma-M, Gamma-X and Gamma-Z. msd of its curves at 293.15 K: F 0.01218,
  Zn 0.00778 Aa^2 (phonopy 0.01190 and 0.00751 at 293 K on a 17x17x25
  mesh, 0.01215 and 0.00776 extrapolated in the triage), mean energies F
  35.07, Zn 23.26 meV. The curves of the file are those of the same
  calculation with the extra low energy weight of OCLIMAX seen in other
  files (triage).
- **phonondb scaled** (proposed), see below.
- **Materials Project mp-1873** (force constants of pheasy, with Born
  charges), analysed in the same way, no imaginary modes. Without the Born
  charges its TA branch along Gamma-M polarised along [1-10] was imaginary
  out to xi = 0.08 (down to -0.25 THz) and its C11 sound velocity 25% low:
  the dipole-dipole term of the Born charges stabilises it. msd of its
  curves at 293.15 K: F 0.01181, Zn 0.00729 Aa^2, mean energies F 35.07,
  Zn 23.41 meV (phonopy).

![VDOS](results/plots/vdos.svg)

VDOS of phonondb per principal axis of each site (in
`output/vdos_phonondb.txt` for a future format):

![VDOS per axis](results/plots/vdos_axes.svg)

### Against the measurements

| | file | phonondb | phonondb scaled | Materials Project | measured |
| --- | --- | --- | --- | --- | --- |
| Cv/Cp-1 at 14.7 K | +32.7% | +26.2% | -2.4% | +9.1% | Cp 0.080 cal/(K mol), 3% |
| at 19.5 K | +31.8% | +24.4% | -2.4% | +12.6% | 1% |
| at 29.7 K | +25.1% | +19.0% | -1.3% | +13.5% | |
| at 52.1 K | +15.7% | +12.2% | +0.7% | +10.6% | 0.2% |
| at 98.1 K | +6.3% | +4.9% | -0.3% | +4.6% | 0.2% |
| at 147.6 K | +3.0% | +2.2% | -0.8% | +2.1% | 0.2% |
| at 203 K | +1.1% | +0.6% | -1.3% | +0.6% | |
| at 299.4 K | -0.8% | -1.1% | -2.0% | -1.1% | 0.5% |
| S(298.16 K), J/(K mol ZnF2) | 77.09 (+4.6%) | 76.19 (+3.4%) | 73.04 (-0.9%) | 75.83 (+2.9%) | 73.68(13) |
| msd Zn at 293 K, Aa^2 | 0.00808 (-7.8%) | 0.00778 (-11.2%) | 0.00682 (-22.2%) | 0.00729 (-16.8%) | Ueq 0.00876(5), X-ray |
| msd F at 293 K, Aa^2 | 0.01251 (+1.7%) | 0.01217 (-1.1%) | 0.01085 (-11.9%) | 0.01181 (-4.1%) | Ueq 0.01231(12), X-ray |
| msd Zn at 4.2 K, Aa^2 | 0.00186 (+5.8%) | 0.00182 (+3.8%) | 0.00171 (-2.4%) | 0.00179 (+1.7%) | 0.00175(3), 67Zn Moessbauer |
| Raman B1g / Eg / A1g / B2g | | -17.4 / -3.2 / -3.6 / -2.9% | -11.1 / +0.0 / -0.4 / +0.3% | -17.4 / -3.0 / -4.0 / -2.8% | 70, 253, 350, 522 cm-1 |
| sound velocities, TA | | -7.1 to +0.2% | -0.1 to +7.8% | +3.0 to +8.6% | elastic constants, 293 K |
| sound velocities, LA | | +1.8 to +2.4% | +9.5 to +10.2% | +2.5 (C11), +2.4, +4.4% | |
| sound velocities, mean absolute deviation (all 8) | | 3.5% | 5.6% | 3.8% | |
| infrared TO, 30 to 48 meV | | -1.1 to +2.3% | +2.2 to +5.7% | -0.8 to +2.3% | Eu 244, 380, A2u 294 cm-1 (Barker 1964) |
| infrared TO, lowest Eu | | -7.6% | -1.8% | -7.0% | Eu 173 cm-1 |
| infrared LO | | -5.3 to -0.7% | -2.2 to +2.6% | -5.1 to -0.7% | Eu 227, 264, 498, A2u 488 cm-1 |
| Cv/(Cp-(Cp-Cv))-1 at 203 K | +1.4% | +0.9% | -0.9% | +0.9% | Cp-Cv at most 0.31% of Cp, 0.2% |
| at 299.4 K | -0.4% | -0.7% | -1.6% | -0.7% | Cp-Cv 0.39% of Cp, 0.5% |

The TA velocities are along [001] and [100] (C44), [100] polarised
[010] (C66, +0.2% and +7.8%) and [110] polarised [1-10] ((C11-C12)/2,
-2.9% and +4.5%, Materials Project +3.7% and +8.6%). The Cv of the
Materials Project rises from 9% above Cp at 14.7 K to 13% at 30 K. The
LO frequencies of the Eu modes are compared with the calculated ones for
wave vectors in the (001) plane, that of A2u along [001].

**Cp-Cv** (`print_cp_cv` in `scripts/plots.py`): T V beta^2 K_T with the
volume per mol of atoms of the file (6.962 cm3), the calculated volume
expansion of Gan et al. at 300 K (20.0e-6/K, no measured value in a
table is held) and the Reuss bulk modulus of the elastic constants of
Rimai (103.8 GPa, adiabatic, a little above the isothermal one) gives
0.39% of Cp at 299.4 K. With the same expansion at 203 and 247 K (an
upper bound, as it rises with temperature) 0.31% and 0.35%. Cp-Cv grows
as beta^2: 1.5 times the calculated expansion would give 0.9% at 299.4
K. Against Cp-(Cp-Cv), the scaled curves are 0.9 to 1.6% low from 203 to
299 K (accuracy 0.2% at 200 K, 0.5% at 300 K), phonondb and the
Materials Project are +0.9% at 203 K (above Cp itself by 0.6%, which no
harmonic Cv may be) and -0.7% at 299 K. So above 150 K the heat capacity
favours softer curves than the scaled ones, below 150 K stiffer ones
than phonondb.

![Heat capacity](results/plots/heatcapacity.svg)

![Heat capacity and phonon energies from the entropy](results/plots/thermo.svg)

The mean phonon energies implied by the entropy (`compare.softening`,
positive where the measured entropy is lower) are above those of the file by
8.7, 7.7, 6.2 and 5.4% at 50, 100, 200 and 300 K, above those of phonondb by
6.7, 5.9, 4.7 and 4.0%, above those of the Materials Project by 4.8, 4.8,
4.0 and 3.4%, and match the scaled curves within 1.0%. The calorimetry thus
says that both the file and phonondb are too soft, most at low energies (the
Cv excess peaks near 16 K), and so do the TA sound velocities of phonondb
(5.7 to 7.1% slow for C44) and the Raman g modes. The LA velocities of
phonondb (+1.8 to +2.4%) and its infrared TO modes from 30 to 48 meV
(-1.1 to +2.3%) do not need a stiffening, and the scaled curves are 0.9
to 1.6% below Cp minus Cp-Cv from 203 to 299 K (see Cp-Cv above).

![msd](results/plots/msd.svg)

The 67Zn Moessbauer data of Steiner et al. also test the low energy Zn
modes through their change with temperature, relative to 4.2 K: the rise
of the msd of Zn from the Lamb-Moessbauer factor of the powder, and the
second order Doppler shift (-<v^2>/(2c), from the kinetic energy of Zn
in the partial VDOS), to which the authors ascribe the measured change
of the centre shift. Candidates in the order NCrystal 4.4.6 / phonondb /
scaled (proposed) / Materials Project:

| T | msd rise, measured [1e-6 Aa^2] | candidates | -Sc, measured [um/s] | candidates |
| --- | --- | --- | --- | --- |
| 30.1 K | 84(43) | 132 / 125 / 99 / 103 | 0.72(21) | 0.51 / 0.48 / 0.39 / 0.44 |
| 40.4 K | 221(44) | 252 / 238 / 190 / 202 | 1.63(21) | 1.44 / 1.37 / 1.16 / 1.29 |
| 55.3 K | 440(46) | 480 / 454 / 366 / 395 | 3.86(22) | 3.78 / 3.63 / 3.19 / 3.50 |

Both point to softer Zn modes than the scaled curves: at 55.3 K the
scaled curves are 1.6 standard errors below the msd rise and 3.0 below
the shift, phonondb +0.3 and -1.0, NCrystal 4.4.6 +0.9 and -0.4. The
authors find the change of the centre shift fully accounted for by the
second order Doppler shift of their shell model (3.71 um/s at 55.3 K),
with no sign of a temperature dependent isomer shift (p. 13359). But the
msd rise comes from a powder whose Lamb-Moessbauer factor is 40% below
that of the single crystals (defects, according to the authors), and
the errors are statistical only. So these relative data weigh less than the calorimetry (0.2% from 40 to 200 K), which no
harmonic Cv may exceed. They are on the side of the X-ray Ueq at 293 K,
against the heat capacity.

### Scaled phonondb curves

The basis of the two factors: the heat capacity up to 150 K and the Raman
g modes. The infrared TO modes from 30 to 48 meV do not share the 3%
deficit of the g modes (-1.1 to +2.3% unscaled), and the scaling puts them
2.2 to 5.7% above the measured ones, while it brings the LO modes closer
(-2.2 to +2.6% against -5.3 to -0.7%).

The phonon energies E of the phonondb curves are mapped to f(E) =
1.033 E' with E' = E (1 + (1.076/1.033 - 1) w), w = 1 below 15 meV, 0
above 30 meV and linear in between (`phonons.warp`), and the curves
resampled with the Jacobian (`phonons.warped`, `scripts/produce.py`). The
high factor is the mean ratio of the measured (Porto et al.) to the
phonondb Raman frequencies of Eg, A1g and B2g (1.033, 1.037, 1.030). The
low factor is fitted to the measured Cp of Table I of Stout and Catalano
up to 150 K, weighted by the stated accuracy. Fits of both factors to
the heat capacity alone give 1.027 to 1.038 for the high one (with taper
ranges from 8-25 to 15-40 meV), around the value of the Raman modes. The
taper range was chosen from a grid (lower end 10 to 20 meV, upper end 30
to 45 meV): all give the same msd within 1%, and 15 to 30 meV is among
those that fit best (chi^2 within 3% of the lowest). The branches of the
dispersion plot of the scaled candidate are the phonondb branches mapped
the same way.

What the scaling cannot fix: the B1g mode stays 11% low (it needs 1.21),
the LA sound velocities become 10% too fast (phonondb has them right and
the TA ones 3 to 7% slow), and its Cv is 5.0 to 12.3% below the measured
points at 11 to 13 K, where the stated accuracy is worse than 3%. All
candidates show the same dip of Cv/Cp there (the file: from +34% at 16 K
to +17% at 11 K), so these first points may be high.

![Dispersion](results/plots/dispersion.svg)

### Choice

The measurements disagree with each other within a harmonic picture:

- For stiffer curves: the heat capacity below 150 K (0.2% accurate from
  40 to 200 K, with Cv of the file and of phonondb above Cp by 2 to 30%
  below 150 K, and phonondb still 0.6% above it at 203 K, which no
  harmonic model may do), the entropy at 298.16 K (phonondb +3.4%, the
  scaled curves -0.9%), the Raman g modes, the infrared LO modes, the TA
  sound velocities of phonondb (up to 7.1% slow) and the Zn displacement
  at 4.2 K from 67Zn Moessbauer spectroscopy (absolute, single
  crystals).
- For softer curves: the X-ray Ueq of O'Toole and Streltsov at 293 K,
  22% (Zn) and 12% (F) above the msd of the scaled curves, and 11% (Zn)
  above even phonondb, the rise of the msd of Zn and the second order
  Doppler shift from 4.2 to 55.3 K (67Zn Moessbauer, relative values,
  see above), the heat capacity from 150 to 300 K (the scaled curves 0.9
  to 1.6% below Cp minus the estimated Cp-Cv, unscaled phonondb -0.7% at
  299 K), the infrared TO modes from 30 to 48 meV (scaled 2.2 to 5.7%
  high, unscaled within 2.3%), and the elastic constants as a whole (LA
  velocities scaled 9.5 to 10.2% fast, mean absolute deviation of the 8
  velocities 5.6% scaled against 3.5% for phonondb). The entropy at
  298.16 K, which measures the phonon energies at room temperature,
  allows only 1.0% of softening against the scaled curves (about 2.0% in
  msd). Either the room temperature X-ray Ueq is too high (one
  measurement, the older one of Baur and Khan being lower), or the low
  energy modes which dominate the msd soften much more on warming than
  the entropy shows.

The Materials Project force constants are no way out: closer to the X-ray
Ueq (Zn -17%, F -4%), but with Cv 11 to 14% above Cp from 19 to 53 K and
S +2.9%.

So near room temperature, where the file is mostly used, the measurements
point to softer curves than the scaled ones, and below 150 K to stiffer
ones than phonondb. Neither candidate agrees with all of them.

Proposed: the scaled phonondb curves, as the only candidate whose harmonic
Cv is within 2.4% of Cp from 15 to 150 K (at most 0.7% above it, near 50
K), against 2 to 30% above it for the others, with the conflict stated in
the header and on the validation page. Unscaled phonondb is the close
alternative for room temperature. The total cross sections at 293.15 K
change by less than 0.5% between 1 and 4 Aa (3.905 to 3.907, 4.089 to
4.109, 3.614 to 3.600 barn/atom at 1, 1.8 and 4 Aa), so the choice matters
mostly for the Debye-Waller factors at short wavelengths and for the
inelastic spectrum at low temperatures. A decision for the maintainer
(`open.json`).

![Total cross sections](results/plots/xs.svg)

## Validation

The validation page is written for the proposed file
(`output/ZnF2_sg136_ZincFlouride.ncmat`) as the data file of the material,
as it would be published. The alternatives that lost are extra data files
with the same structure, uij and header: phonondb unscaled
(`ZnF2_sg136_ZincFlouride_phonondb.ncmat`) and the Materials Project
(`ZnF2_sg136_ZincFlouride_mp.ncmat`). The curves of NCrystal 4.4.6 are not
on the page (they are in the plots of this README).

- Heat capacity: Stout and Catalano, Table I, 11 to 299 K (all measured
  points).
- Entropy: Stout and Catalano, Table II, 15 to 300 K.
- msd of Zn: O'Toole and Streltsov (293 K) and Steiner et al. (4.2 K).
  The relative Moessbauer data from 4.2 to 55.3 K are only in this README
  (no plot kind for them). Baur and Khan left out (U33 not refined).
- msd of F: O'Toole and Streltsov (293 K).
- uij of Zn and of F: U11 (= U22), U33 and U12 of O'Toole and Streltsov
  at 293 K, and U11 and U12 of Baur and Khan (extra, U33 not refined).
  Per-axis VDOS and the phonondb uij shapes are only in this README.
- Phonon spectrum: no measurement found (`no_data_reason`).
- Dispersion: Raman frequencies at Gamma (Porto et al.), infrared TO and
  LO frequencies at Gamma (Barker 1964, as quoted by Porto et al.),
  sound velocities from the elastic constants (Rimai), and the branches
  of the scaled phonondb (of the data file), of phonondb and of the
  Materials Project (extra). No measured dispersion was found.
- No total cross section plot: none in EXFOR for ZnF2.

Missing: any inelastic neutron data, a measured dispersion, displacements
at other temperatures than 293 K (apart from Zn at 4 K), a measured
thermal expansion in tables (Cp-Cv is estimated from a calculated one).

## Upstream errors

- COD 2103615: `_cell_formula_units_Z` 16 and `_chemical_formula_weight`
  12.9232 (the cell and the CIF's density need Z=2 and 103.37), already in
  UPSTREAM_ERRORS.md.

## Open issues

- The VDOS: keep the curves of the file, take phonondb or the Materials
  Project, or take the scaled phonondb (proposed). See `open.json`.
- The uij: measured shapes (proposed) or those of phonondb.
- Papers: Benoit and Giordano 1988 (the shell model of ZnF2, which may
  beat the scaled curves) and Krishna Rao and Nagender Naidu 1963 (the
  measured thermal expansion, for Cp-Cv), requested in `open.json`.
  Steiner et al. 1994 (read) give its Lamb-Moessbauer factors but not
  its parameters.
- The relative Moessbauer data from 4.2 to 55.3 K favour softer Zn modes
  than the heat capacity allows.
- The header problems listed in the Summary, if nothing else changes.
- Renaming the file to ZnF2_sg136_ZincFluoride.ncmat (FILE_NAMES.md).

## References

- W. H. Baur and A. A. Khan, Acta Cryst. B 27 (1971) 2133,
  https://doi.org/10.1107/S0567740871005466, COD 9007539.
- N. J. O'Toole and V. A. Streltsov, Acta Cryst. B 57 (2001) 128,
  https://doi.org/10.1107/S0108768100017353, COD 2103615.
- R. W. G. Wyckoff, Crystal Structures vol. 1, 2nd ed. (1963), COD 9009079.
- J. W. Stout and E. Catalano, J. Chem. Phys. 23 (1955) 2013,
  https://doi.org/10.1063/1.1740657
- S. P. S. Porto, P. A. Fleury and T. C. Damen, Phys. Rev. 154 (1967) 522,
  https://doi.org/10.1103/PhysRev.154.522
- D. S. Rimai, Phys. Rev. B 16 (1977) 4069,
  https://doi.org/10.1103/PhysRevB.16.4069 (abstract only).
- M. Steiner, W. Potzel, M. Koefferlein, H. Karzel, W. Schiessl, G. M.
  Kalvius, D. W. Mitchell, N. Sahoo, H. H. Klauss, T. P. Das, R. S.
  Feigelson and G. Schmidt, Phys. Rev. B 50 (1994) 13355,
  https://doi.org/10.1103/PhysRevB.50.13355
- A. S. Barker, Jr., Phys. Rev. 136 (1964) A1290,
  https://doi.org/10.1103/PhysRev.136.A1290 (as quoted by Porto et al.).
- C. K. Gan, A. I. Al-Sharif, A. Al-Shorman and A. Qteish, RSC Adv. 12
  (2022) 26588, https://doi.org/10.1039/D2RA04860D
- K. V. Krishna Rao and S. V. Nagender Naidu, Proc. Indian Acad. Sci. A
  58 (1963) 296, https://doi.org/10.1007/BF03046391 (not read).
- C. Benoit and J. Giordano, J. Phys. C 21 (1988) 5209,
  https://doi.org/10.1088/0022-3719/21/29/016 (not read).
- T. Chatterji, M. Zbiri and T. C. Hansen, Appl. Phys. Lett. 98 (2011)
  181911, https://doi.org/10.1063/1.3588414 (arXiv 1104.3529).
- D. D. Wagman et al., J. Phys. Chem. Ref. Data 11, Suppl. 2 (1982) (NBS
  tables, as checked in the triage).
- A. Jain et al., APL Materials 1 (2013) 011002,
  https://doi.org/10.1063/1.4812323 (Materials Project), mp-1873,
  https://www.materialsproject.org/materials/mp-1873
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-1873,
  https://mdr.nims.go.jp/datasets/e9b6a153-cb57-4617-9c5d-51f828920c87
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569

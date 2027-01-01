# ThO2_sg225_ThoriumDioxide

A review of ThO2_sg225_ThoriumDioxide.ncmat of NCrystal 4.4.6. The data
file has no error of its data, so `results/` holds it unchanged. Proposed
for the maintainer to decide (see Dynamics and `open.json`): VDOS curves
made with phonopy from phonondb (`output/ThO2_sg225_ThoriumDioxide.ncmat`,
the data file of the validation page) and, if the curves are kept, a
header alone (`output/ThO2_sg225_ThoriumDioxide_oclimax.ncmat`).

## Summary

- `results/ThO2_sg225_ThoriumDioxide.ncmat`: the file of NCrystal 4.4.6
  as it is. Its structure is right. Its header has errors (misspelt title,
  phase range, OCLIMAX authors, dead address, tool name), which are not
  errors of the data, so a quick fix (docs/process.md) does not apply.
- **Proposed VDOS** (`output/ThO2_sg225_ThoriumDioxide.ncmat`): curves
  made with phonopy from phonondb mp-643 (PBEsol, with Born charges), with
  a header following docs/ncmat_style.md. Harmonic Cv against the measured
  heat capacity (Osborne and Westrum 1953): +0.6% at 21K, +1.3% at 31K,
  +0.7% at 50K, +1.2% at 100K, where the curves of NCrystal 4.4.6 give
  +16.4%, +12.0%, +5.8% and +2.6%. Entropy within 0.8% from 50 to 300K
  (NCrystal 4.4.6: +9.1% at 50K, +2.0% at 298K). These curves still fail
  the check Cv <= Cp beyond the uncertainty: from 20 to 150K their Cv is
  0.6 to 1.3% above every measured Cp (probable error 0.1% above 25K), and
  0.6 to 1.6% above the Cv expected from it (Cp less Cp - Cv). Their
  entropy is 0.6 to 1.1% above the measured one less that of thermal
  expansion from 100 to 298K (probable error 0.1%). So their phonon
  energies are 0.4 to 1.1% too low on average, and none of the candidates
  calculated here agrees with the calorimetry within its uncertainty from
  20 to 150K (the
  Materials Project: Cv 0.4 to 1.5% above the expected Cv). msd at 293K Th 0.0028,
  O 0.0053 Aa^2: +10% and +12% from Willis 1963 (NCrystal 4.4.6: Th
  0.0031, +23%). The Materials Project force constants and Born charges
  (mp-643, pheasy) give nearly the same curves
  (`output/ThO2_sg225_ThoriumDioxide_mp.ncmat`): closer at 10 and 15K
  (-30.2% and -8.6% against -34.0% and -10.9%) and in entropy (within
  0.7% against 0.8%), further at 21K (+1.1% against +0.6%) and in the msd
  of Th (+11.0% against +9.8%).
- **Shell model** of Clausen et al. 1987, fitted to the measured
  dispersion, as rebuilt here from the parameters of its Table 1
  (`scripts/shellmodel.py`,
  `output/ThO2_sg225_ThoriumDioxide_clausen.ncmat`): Cv -13.6% at 21K,
  -3.9% at 50K, entropy -1.6% at 298K. The rebuild is stiffer than the
  published model near the zone centre (elastic constants c11, c12, c44 of
  392, 156, 97 GPa against 377, 146, 89 GPa in Table 1, Debye temperatures
  at 0K 440.0 and 427.4K), so these numbers are of the rebuild, not of
  the published model, whose heat capacity is not known here. The
  published model is judged by its Table 1: its elastic constants are
  above those measured by Macedo et al. 1964 (367, 106, 79.7 GPa), by 3%,
  38% and 12%, while those of phonondb are within 1%, 11% and 0%
  (370, 117, 80 GPa). Not preferred on that ground, with less weight than
  a heat capacity would carry.
- **Header alone** (`output/ThO2_sg225_ThoriumDioxide_oclimax.ncmat`, data
  lines of NCrystal 4.4.6 kept as they are): title spelt right with the
  names thoria and thorianite, phase range 0 to 3643K (melting point
  recommended by Fink et al. 1977) instead of 0 to 3620K, no tool name,
  compatible entries checked (COD 1537721, 1541590, mp-643), OCLIMAX
  reference with its two authors (not Kolesnikov), phonondb at its address
  of NIMS MDR, the VDOS grid start (9.5 and 10.5 meV) with the heat
  capacity and displacements of the curves against measured ones, a note
  on the epithermal cross section of Th.
- Total cross sections (Hu et al. 2022, Beshai 1966) are 4 to 16% below
  every candidate at 2 to 30 meV and 5 to 8% below from 1 to 3.6 eV. The
  VDOS candidates differ from each other by less than 1% there. The
  epithermal part is an element-data matter of Th (also Th_sg225).

## Review of the existing file

Triage (`triage.json`) and this review:

- Structure: COD 9009046 (Wyckoff 1963), a=5.5997 Aa, Th at 4a, O at 8c.
  Correct. COD 1537721 (Chiotti and White 1967, a=5.596 Aa) and 1541590
  (Hund and Duerrwaechter 1951, a=5.592 Aa) agree within 0.14% in a, with
  Bragg cross sections within 1.0% (structures plot). mp-643 (relaxed,
  a=5.601 Aa) has the same structure.
- Header:
  - title "Thorium dixoide"
  - phase range 0 to 3620K, while Fink et al. 1977 (ANL-CEN-RSD-77-1)
    recommend a melting point of 3643(30) K
  - "converted with ncrystal_onlinedb2ncmat" (tool name)
  - phonondb address of Kyoto University, which no longer exists
  - OCLIMAX cited with Kolesnikov as an author (the paper has two
    authors, Cheng and Ramirez-Cuesta)
  - COD 1541590 not listed as compatible.
- VDOS: OCLIMAX curves from the phonondb files of 2018, grids from 9.5 meV
  (Th) and 10.5 meV (O), extended as E^2 below by NCrystal. They are too
  soft for Th: msd at 293K 0.0031 Aa^2 against 0.0027 from phonopy on the
  same force constants (+14%, as noted in STATUS.md), and Cv 16% above the
  measured heat capacity at 21K. Not an error of the data in the sense of
  docs/process.md, so `results/` keeps the curves and a replacement is
  proposed.
- NCrystal element data: Th uses its bound coherent scattering length
  (10.31 fm, free scattering cross section 13.24 b). The total cross
  section of Th measured at 1.26 eV (Waschkowski et al. 1989, EXFOR
  22138002) is 13.37(8) b, 6.4% below NCrystal's free atom (14.29 b with
  capture). Hu et al. 2022 on ThO2 are 5 to 8% below the file from 1 to
  3.6 eV. Same issue as in Th_sg225 (Olsen 1982 on Th metal, in triage).

## Sources

- Structure: COD 9009046, 1537721 (P. Chiotti and D. W. White, J. Nucl.
  Mater. 23 (1967) 37, https://doi.org/10.1016/0022-3115(67)90129-8),
  1541590 (R. Hund and W. Duerrwaechter, Z. Anorg. Allg. Chem. 265 (1951)
  67, https://doi.org/10.1002/zaac.19512650108). Materials Project mp-643 (relaxed, a=5.601
  Aa).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- Phonons: phonondb mp-643 (A. Togo, PBEsol, with Born charges, CC BY
  4.0), `https://mdr.nims.go.jp/datasets/c8f67770-6b6e-414f-b41a-8b1ae1236295`
  (relaxed cell a=5.5615 Aa, 0.7% below the measured one). Force
  constants and Born charges of the Materials Project mp-643 (pheasy,
  a=5.5601 Aa). Shell model of K. Clausen, W. Hayes, J. E. Macdonald, R.
  Osborn, P. G. Schnabel, M. T. Hutchings and A. Magerl, J. Chem. Soc.,
  Faraday Trans. 2 83 (1987) 1109, doi 10.1039/F29878301109 (Table 1,
  fitted to the dispersion measured at 293K, which is given only in their
  Fig. 1).
- Heat capacity and entropy: D. W. Osborne and E. F. Westrum, report
  ANL-5085 (1953), doi 10.2172/4428729 (open at OSTI), also J. Chem.
  Phys. 21 (1953) 1884, doi 10.1063/1.1698683: 185.504 g of fused ThO2
  powder, 10 to 305K, Table I (53 measured points in three blocks, in
  overlapping series), Table II (smoothed Cp at 10 K steps, H, S and
  -(F-H0)/T at 50 K steps, probable error 0.1% above 25K, 1% at 14K, 3%
  at 10K), S(298.16K) = 15.593(20) cal/(K mol) = 65.24 J/(K mol). Table
  II is consistent with integrals of its Cp, except -(F-H0)/T at 300K,
  printed 7.159 where S - (H-H0)/T gives 7.178 (not used here). Table I
  agrees with the smoothed Cp within 0.21% above 25K. Fink et al. 1977
  (doi 10.2172/5291605) for the melting point, Cp(298K) and the thermal
  expansion of Hoch and Momin (their Eq. 10), used for Cp - Cv. No
  NIST-JANAF table of ThO2.
- Displacements: B. T. M. Willis, Proc. R. Soc. Lond. A 274 (1963) 134,
  doi 10.1098/rspa.1963.0118, Table 5: B of Th and O for two crystals of
  fused ThO2 (I: 20 to 1020 C, J: 20 to 890 C), single crystal neutron
  diffraction (two-axis, no separation of thermal diffuse scattering),
  extinction corrected with g adjusted to the room temperature values of
  part I (B. T. M. Willis, Proc. R. Soc. Lond. A 274 (1963) 122, doi
  10.1098/rspa.1963.0117, used as quoted in Table 5), so the 20 C rows of
  the two crystals are one value, shown once. B comes from fits without
  relaxation of the O atoms. Only the
  delta column (relaxation along <111> at high temperature) comes from
  the fit with relaxation. The bracketed errors are taken as standard
  deviations, as the paper states for its Tables 2 and 4. He derives a
  Debye temperature of 393(10) K from these B above 400 C (p. 143), not
  used here (B of O carries the static relaxation there). Table 2 and 4
  of the paper are UO2 only.
- Elastic constants: P. M. Macedo, W. Capps and J. B. Wachtman, J. Am.
  Ceram. Soc. 47 (1964) 651, doi 10.1111/j.1151-2916.1964.tb13130.x
  (text, no table): sound velocities at 25 C along [110] of a single
  crystal (L 5624, T polarised [001] 2824, T polarised [1-10] 3612 m/s,
  uncertainty about 0.5%) and c11, c12, c44 = 3.67(4), 1.06(2),
  0.797(8) x 1e11 N/m^2, in `input/macedo1964_text.csv`. Their Reuss
  bound of the shear modulus of the aggregate, printed 0.956 x 1e11
  N/m^2, is 0.944 from their constants (5/(4/(c11 - c12) + 3/c44)). No
  density is given: the velocities give the constants with 9.994 to
  10.003 g/cm^3 (the cell of the file: 9.988 g/cm^3).
- The tables of Osborne and Westrum (I, II), Willis (5) and Clausen et
  al. (1) were transcribed independently from the page images and are in
  `input/` as written by `scripts/fetch.py` (provenance in
  `input/provenance.json`). They agree with the readings of this review
  in every value present in both.
- Phonons measured: the Raman (T2g) energy "approximately 465 cm-1"
  (57.65 meV), caption of Fig. S1 of the Supplementary Information of M.
  S. Bryan et al., Commun. Phys. 3 (2020) 217, doi
  10.1038/s42005-020-00483-2 (open access). Their ARCS dispersion and
  that of Clausen et al. are in figures only (Bryan et al.: data on
  request). Not read off figures.
- Total cross sections (EXFOR): Hu et al. 2022 (32865002, 32865003,
  sintered discs, 2 meV to 3.6 eV, given per Th after subtracting twice
  the O-16 total of ENDF/B-VII.1, which `scripts/fetch.py` reads from the
  NNDC ENDF/B-VII.1 archive to add it back: 3.852 b per O below 10 eV,
  Atomic Energy Science and Technology 56 (2022) 61, doi
  10.7538/yzk.2021.youxian.0434), Beshai 1966 (20161002 at 20 C, 20161005
  at 750 C, ceramic discs 8.71 g/cm^3, digitised from a figure, AE-222),
  Waschkowski et al. 1989 (22138002, Th from ThO2 and metal at 1.26 eV and
  above, Z. Naturforsch. A 44 (1989) 173, doi 10.1515/zna-1989-0302).
- Not obtained: the melting point of Ronchi and
  Hiernaut 1996, the dispersion of Bryan et al. as numbers.

## Structure

![Structures](results/plots/structures.svg)

The COD entries give the same Bragg cross sections within 1.0% (0.66% for
Chiotti and White, 0.94% for Hund and Duerrwaechter, from their smaller
cells). Both sites are cubic (Th m-3m, O -43m), so the displacements are
isotropic and the file has no uij.

## Dynamics

![VDOS](results/plots/vdos.svg)

Candidates:

1. NCrystal 4.4.6 (OCLIMAX on phonondb 2018).
2. phonondb mp-643 with phonopy (`scripts/phonons.py`, mesh 51x51x51 for
   the msd, 99x99x99 for the DOS, no imaginary modes), at its relaxed cell.
   Proposed.
3. Materials Project mp-643 (force constants and Born charges) with
   phonopy (same script).
4. The shell model of Clausen et al. 1987 (`scripts/shellmodel.py`: rigid
   ion Coulomb sums with ncdataprep.rocksalt.ewald, short range forces to
   the four shells of Table 1, shells eliminated, at a=5.597 Aa with the
   masses of NCrystal, 40x40x40 shifted mesh). It reproduces the derived
   quantities of Table 1: LO 70.69 (70.7) meV, TO 33.53 (33.4) meV,
   eps_inf 4.095 (4.12), eps_0 18.2 (18.5), shell charges 7.05 (7.1) and
   2.52 (2.4) e, but its elastic constants from the acoustic slopes, c11
   39.2, c12 15.6, c44 9.66 (1e10 N/m^2), are 4 to 9% above those of
   Table 1 (37.7, 14.6, 8.9), and its Debye temperature at 0K is 440.0K,
   against 427.4K from the constants of Table 1. So the rebuild is
   stiffer near the zone centre than the published model, and its heat
   capacity and entropy below are not those of the published model (which
   Fig. 1 of Clausen et al. draws with "parameters close to those given in
   table 1"). Table 1 parameters do not satisfy static
   equilibrium (1.5 B1 + 1.5 B2 + 3 B3 + 6 B4 = -9.69 against -11.64 from
   the Madelung energy), which may explain that difference. Unit
   conventions other than e^2/v, or other shell assignments, give unstable
   modes or worse agreement. The Raman energy of the model (57.93 meV) is
   0.5% above Bryan et al.

![Heat capacity](results/plots/heatcapacity.svg)

Cv/Cp - 1 against Table I of Osborne and Westrum:

| T (K) | 10.19 | 15.15 | 21.18 | 30.52 | 50.49 | 99.61 | 148.37 | 205.69 | 296.52 |
|---|---|---|---|---|---|---|---|---|---|
| NCrystal 4.4.6 | -15.0% | +7.8% | +16.4% | +12.0% | +5.8% | +2.6% | +1.7% | +0.7% | -0.6% |
| phonondb (proposed) | -34.0% | -10.9% | +0.6% | +1.3% | +0.7% | +1.2% | +0.8% | +0.1% | -1.0% |
| Materials Project | -30.2% | -8.6% | +1.1% | +1.0% | +0.4% | +1.0% | +0.7% | +0.0% | -1.0% |
| shell model (rebuilt) | -42.2% | -23.0% | -13.6% | -10.1% | -3.9% | +0.5% | -0.5% | -1.5% | -2.3% |

Cp - Cv (T V beta^2 K, beta from Hoch and Momin, K = 202 GPa from the
phonondb sound velocities) is 0.24% at 100K, 0.55% at 150K and 1.65% at
298K. From 20 to 150K the measured Cp has a probable error of 0.1% above
25K (Table I within 0.21% of the smoothed values), and the harmonic Cv can
only be below it, by Cp - Cv. The proposed curves are 0.6 to 1.3% above
every point of Table I there (0.6 to 1.6% above Cp less Cp - Cv), the
Materials Project 0.4 to 1.3% (0.4 to 1.5%): by the rule of
docs/process.md both are too soft, by a lower bound of about 1%. This is
small for neutron scattering, but none of the candidates calculated here
meets the rule from 20 to 150K.

At 10 and 15K the measured Cp is above every candidate: it implies a
Debye temperature of 351K at 10K. The elastic constants measured by Macedo
et al. 1964 at 25 C give 421.1K (Christoffel equation, mean 1/v^3 over
directions, at the cell of the file), against 417.4K for phonondb, 405.4K
for the Materials Project, 427.4K for the elastic constants of Table 1 of
Clausen et al. and 440.0K for the shell model as rebuilt. The sound
velocities along [110] against those measured:

| | L | T [001] | T [1-10] | c11, c12, c44 [GPa] | Debye limit [K] |
| --- | --- | --- | --- | --- | --- |
| Macedo et al. 1964 [m/s] | 5624 | 2824 | 3612 | 367, 106, 79.7 | 421.1 |
| phonondb (proposed) | +0.1% | -1.0% | -2.7% | 370, 117, 80 | 417.4 |
| Materials Project | +1.8% | -4.5% | -5.4% | 380, 141, 74 | 405.4 |
| Clausen et al. 1987, Table 1 | | | | 377, 146, 89 | 427.4 |
| shell model (rebuilt) | +8.3% | +10.1% | -4.9% | 392, 156, 97 | 440.0 |

(phonondb and the Materials Project at their relaxed cells, 0.7% below
the measured one). The acoustic branches of phonondb thus agree with the
measured elastic constants. The published shell model is too stiff in
c12 and c44 (+38% and +12%), the rebuild more so (+48% and +21%).
The elastic constants rise on cooling, so the Debye temperature at 0K is,
if anything, above 421K. The Cp measured at 10 and 15K (probable error 3%
and 1%) is therefore the doubtful side: a Debye temperature of 351K would
need sound velocities 17% lower. An excess of the sample (fused powder,
impurities or surface modes) is a possible cause, not settled here. The
low-temperature agreement of NCrystal 4.4.6 at 10K is an accident of its
E^2 extension below 9.5 meV (it is +16% at 21K).

![Entropy](results/plots/entropy.svg)

S/S(Table II) - 1:

| T (K) | 50 | 100 | 150 | 200 | 250 | 298.16 |
|---|---|---|---|---|---|---|
| NCrystal 4.4.6 | +9.1% | +5.0% | +3.7% | +3.0% | +2.4% | +2.0% |
| phonondb (proposed) | -0.2% | +0.5% | +0.8% | +0.7% | +0.5% | +0.3% |
| Materials Project | -0.2% | +0.4% | +0.6% | +0.6% | +0.4% | +0.2% |
| shell model (rebuilt) | -9.1% | -3.0% | -1.6% | -1.5% | -1.5% | -1.6% |

The probable error of these entropies is 0.2% at 50K and 0.1% above. The
measured entropy also holds that of thermal expansion (the integral of
(Cp - Cv)/T, 0.11% of S at 100K, 0.69% at 298K), which a harmonic
entropy lacks. Without it the proposed curves are +0.65, +1.02, +1.08,
+1.07 and +1.01% from 100 to 298K, the Materials Project +0.52 to
+0.97%: the energies of the proposed curves would have to be 0.40%
(100K) to 1.08% (298K) higher on average to match (compare.softening),
those of the Materials Project 0.32 to 0.98%.

![Displacements](results/plots/msd.svg)

msd calculated / measured - 1 against Willis 1963 Table 5 (B/8pi^2), at
293K (0.00253 Th and 0.00469 Aa^2 O): NCrystal 4.4.6 +22.6% and +12.0%,
phonondb +9.8% and +12.3%, Materials Project +11.0% and +12.1%, shell
model (rebuilt) -2.1% and +23.6%. The 293K rows of the two crystals in
Table 5 are one value: the extinction correction was adjusted to give the
values at 20 C of part I of the study (p. 136), so they are shown once
(with the esd of crystal I). At 1293K (crystal I): +1.2%
and -7.1%, -9.6% and -6.8%, -8.6% and -7.0%, -19.5% and +4.3%. Willis did
not separate thermal diffuse scattering (two-axis instrument), which lowers
B, and the extinction correction is tied to the room temperature values of
part I of his study, so the room temperature values are likely too low by
an unknown amount. The harmonic candidates fall below the measured values
at high temperature, as expected from thermal expansion. The O values
above room temperature also carry the static relaxation along <111>. The
msd does not separate phonondb and the Materials Project. The shell model
(rebuilt) fits Th at 293K but not O, and is 20% low for Th at 1293K.

![Dispersion](results/plots/dispersion.svg)

phonondb against the shell model as rebuilt (stiffer than the published
model near the zone centre, so the comparison at the zone boundary is
indicative only): lowest mode at X 14.4 against 15.2 meV
(-5.8%), at L 12.0 against 12.2 meV (-1.6%), TO 35.1 against 33.5 meV,
Raman 56.0 against 57.9 meV (Bryan et al.: 57.65 meV, phonondb -2.9%),
LO 70.6 against 70.7 meV. The shell model LO branch rises to 92 meV at X
as in Fig. 1 of Clausen et al. (no measured point constrains it), against
73 meV in phonondb. The Materials Project branches equal those of
phonondb within 0.2 meV at Gamma, X and L (LO 70.64 against 70.60 meV,
Raman 56.02 against 56.00 meV).

![Total cross sections](results/plots/xs_exfor.svg)

Medians of data / file (per ThO2, 293K), the same for all candidates
within 0.001: Hu et al. 32865002 (32865003): 0.84 (0.90) from 2 to 10
meV, 0.94 (0.96) from 10 to 30 meV, 0.97 (0.99) from 30 to 100 meV, 0.97
(1.00) from 0.1 to 0.3 eV, 0.96 (0.94) from 0.3 to 1 eV, 0.92 (0.95) from
1 to 3.6 eV. Beshai 0.86 and 0.91 at 20 C, 0.87 and 0.92 at 750 C (2 to
10 and 10 to 30 meV). Below 10 meV Bragg scattering is 23 to 61% of the
total of the file, and the shortfall is largest there, which suggests
extinction or texture in these coarse samples. Without Bragg scattering
the candidates differ from NCrystal 4.4.6 by -0.6 to -0.8% at 293K below
6.4 Aa.

Choice: phonondb with phonopy is proposed as the best candidate, though
none of the candidates calculated here meets the rule of docs/process.md. It is 0.6 to 1.3% above
the measured heat capacity from 20 to 150K and 0.6 to 1.1% above the
measured entropy less that of thermal expansion from 100 to 298K, beyond
their probable error of 0.1%: its phonon energies are 0.4 to 1.1% too low
on average. NCrystal 4.4.6 misses the heat capacity by up to 16% and the
entropy by up to 9%. The Materials Project is nearly equivalent on all
thermal data and fails the same check (Cv up to 1.5% above the expected
Cv): closer at 10 and 15K (3.8 and 2.3 points) and in entropy (up to 0.1
point), further at 21K (0.5 point), and 1.2 points further in the msd of
Th at 293K. The shell model of Clausen et al. is fitted to the measured
dispersion, but its rebuild here is stiffer than the published model, so
its heat capacity does not judge the published model. As published, its
elastic constants exceed the measured ones by 38% (c12) and 12% (c44),
where phonondb is within 11% and 0%. No candidate agrees with the heat
capacity at 10 and 15K. Curves spliced or adjusted by hand (e.g. phonondb
stiffened by 1%) were not made: there is no measured spectrum or
tabulated dispersion to adjust them to, and the excess is small for
neutron scattering.

## Own calculation

None (no DFT phonon calculation was made).

## Validation

On the validation page (`results/datalib/`), written for the proposed
file as the data file of the material, final:

- heat capacity: Osborne and Westrum Table I (10 to 150K), per mol of
  ThO2 (divide_by 3).
- entropy: Osborne and Westrum Table II (50 to 300K).
- msd of Th and O: Willis 1963 Table 5 (B, the value at 20 C of part I
  once, then the two crystals).
- phonon dispersion: Raman energy of Bryan et al., branches of phonondb
  (tied to the proposed file), of the shell model and of the Materials
  Project (tied to their data files).
- total cross sections: Hu et al. (literature, per ThO2 with O-16 added
  back), Beshai 20161002 and 20161005 (extra).
- the VDOS (no measured spectrum).
- the shell model as rebuilt (labelled so, with its elastic constants
  against those of Table 1) and the Materials Project as extra data
  files.

## Open issues

- Adopt the phonondb VDOS (`output/`)? Question in `open.json`.
- If the curves of NCrystal 4.4.6 are kept, adopt the header alone
  (`output/ThO2_sg225_ThoriumDioxide_oclimax.ncmat`, needs a patchid and
  changelog)? Question in `open.json`.
- Measured Cp at 10 and 15K above all candidates, while the elastic
  constants of Macedo et al. 1964 agree with those of phonondb (Debye
  limit 421K against 417K, 351K from Cp at 10K): the low temperature Cp
  is the doubtful side.
- Epithermal cross section of Th (element data, with Th_sg225).

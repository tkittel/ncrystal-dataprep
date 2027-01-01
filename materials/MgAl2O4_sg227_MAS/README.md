# MgAl2O4_sg227_MAS

## Summary

- **uij added** for Al (16d, anisotropy 0.29) and O (32e, 0.19), shapes
  at 293K from phonondb (PBEsol phonons of mp-3536). Mg (8a, -43m) is
  cubic. Bragg cross sections change by 0.05% on average.
- Al and O listed at the representative positions of COD 9005767,
  (5/8,5/8,5/8) and (u,u,u) with u=0.3873, instead of the equivalent
  (1/8,1/8,5/8) and (.1127,.1127,.3873). Cell and structure unchanged.
- Header: COD 5000120 removed from the compatible structures (it is not),
  note on Mg-Al inversion, full reference with all authors, dead phonondb
  address replaced, tool name dropped, OCLIMAX reference fixed, a note
  that the VDOS curves are too soft (against the measured heat capacity
  of Klemme and Ahrens 2007).
- VDOS curves of NCrystal 4.4.6 kept in `results/`. They are too soft:
  their harmonic Cv is 31 to 38% above the measured Cp from 8 to 50K, 13%
  from 70 to 100K, the entropy at 298.15K 4.8% above.
- **Proposed** (`output/MgAl2O4_sg227_MAS.ncmat`, a decision for the
  maintainer): the curves of phonondb mp-3536 (PBEsol, NIMS repository)
  computed with phonopy, same structure and uij. Off by half as much from
  20 to 300K (Cv 16% above Cp from 30 to 70K, entropy 3.4% above), but
  too stiff below 20K (16% below Cp from 8 to 20K).
- The elastic constants measured by Yoneda 1990 (Debye temperature 851K at
  room temperature) confirm both errors at low energies: the curves of
  NCrystal 4.4.6 give 743K (T^3 heat capacity 1.50 times too high), the
  proposal 870 to 900K at 2 to 5 meV (0.84 times), its force constants
  884K. The measured Cp from 8 to 20K is 12 to 19% above the T^3 law of
  the elastic constants, so part of the 16% of the proposal there may not
  be the VDOS.
- The file name uses an acronym (listed in FILE_NAMES.md).

## Review of the existing file

Confirmed: COD 5000120 (Yamanaka 1983, "Thermal movement of atoms in the
spinel structure", a=8.2065 Aa, u=0.3855) is not compatible: Bragg cross
sections 5.9% apart, the cell 1.6% larger than the room temperature
measurements (8.080-8.085 Aa). It is the 1660C structure of Table 1 of the
paper (a=8.2065(12) Aa, u=0.3855(1)). The cited source is fine: Ishii,
Hiraishi and Yamanaka 1982 (COD 9005767), the stoichiometric MgO.Al2O3
sample of their solid solution study, a=8.0806 Aa, u=0.3873 (origin choice
1), density 3.5818 g/cm3 (the CIF has 3.582). The anisotropic U of that
CIF (0.076-0.110 Aa^2) are exactly 10 times the U from the 20C beta of
Yamanaka 1983, Table 1 (same a and u, before TDS correction), with the
sign of U12 of O flipped: listed in UPSTREAM_ERRORS.md, not used. The
thermal parameters of Ishii et al. (Table 1, p. 65) are labelled beta
without a definition or units (0.0230, 0.0248 and 0.0333 for Mg, Al and
O): as dimensionless beta they would mean B of 6 to 9 Aa^2, so they are
not used either. The phase range 0 to 2408K agrees with NIST-JANAF
(melting at 2408K).

## Sources

- COD 9005767, 5000120, 9007115, 9001364 (CC0), mp-3536 structure and
  phonon DOS (CC BY 4.0, Materials Project).
- phonondb mp-3536 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/3ea18722-a4c2-4189-a560-cef0d58f4d0f
- NIST-JANAF table Al-089 (MgAl2O4, crystal), Cp per mol of MgAl2O4.
- S. Klemme and M. Ahrens, Phys. Chem. Miner. 34, 59 (2007): Cp of
  synthetic polycrystalline MgAl2O4, 424 points from 4.33 to 305.2K
  (Table 1, pp. 61-68, MgAl2O4 columns), quasi-adiabatic step-heating
  calorimetry (not relaxation calorimetry), uncertainty 0.5% (p. 69), and
  S298 = 80.9(6) J/(K mol) (Table 3, p. 70, T^3 law below the data, under
  0.01% of S298). Sample (p. 60): fired at 1773K, slowly cooled, held at
  973K for 24h and drop-quenched, a0 = 8.0848(90) Aa. Its inversion is not
  measured. Klemme and Ahrens (p. 70) estimate 0.35 for the sample of
  King 1955 and cite Chamberlin et al. 1995, who found Cp and S298 not
  significantly changed by the disorder. Transcribed in `scripts/fetch.py`
  (`input/klemme2007_table1_mgal2o4.csv`, `_s298_mgal2o4.csv`). Their
  integrated entropy from the points is 80.98 J/(K mol).
- E. G. King, J. Phys. Chem. 59, 218 (1955): Cp of synthetic MgO.Al2O3,
  29 points from 53.55 to 296.31K (Table I, p. 219), adiabatic
  calorimetry, and S(298.16K) = 19.26(10) cal/(K mol) (Table II, p. 219,
  of which 0.32 extrapolated below 51K). Sample (p. 218): heated 15h at
  1480-1500C, 28.33% MgO, 71.62% Al2O3, 147.77 g. 1 cal = 4.1840 J
  (stated, p. 218): S = 80.58(42) J/(K mol), as quoted in Table 2 of
  Klemme and Ahrens (80.6(4)). Transcribed in `scripts/fetch.py`
  (`input/king1955_table1_mgal2o4.csv`, `_table2_mgal2o4.csv`). King is
  within 2.1% of Klemme and Ahrens from 62 to 206K, 1.4 to 3.6% below
  them from 216 to 296K and 9% and 5% above at 53.6 and 57.7K.
- M. Ishii, J. Hiraishi and T. Yamanaka, Phys. Chem. Miner. 8, 64 (1982):
  zone centre frequencies of stoichiometric MgAl2O4 as they quote them,
  infrared TO of O'Horo et al. 1973 and LO of Grimes et al. 1978 (Table 3,
  p. 66), Raman at 180K of O'Horo et al. (Table 4, p. 66), and those they
  measured on MgO.3Al2O3, with the frequencies fitted by their rigid ion
  model (Table 5, p. 67), in `input/`. Two LO of Table 5, 428 and 309
  cm^-1, are not measured (assumed, and from an oscillator fit, p. 67).
  Table 3 pairs the TO of the two compounds by rows (494 with 428, 569
  with 485), the text (p. 66) otherwise (494 with 485, the very weak 569
  with the very weak 428).
- A. Yoneda, J. Phys. Earth 38 (1990) 19: adiabatic elastic constants of
  a stoichiometric single crystal (Union Carbide) by ultrasonic pulse
  echo at room temperature, C11 282.9, C12 155.4, C44 154.8(2) GPa (Table
  10, p. 38, with Chang and Barsch 1973 within 0.4 GPa), density 3578
  kg/m3, a = 808.36 pm (p. 22), and the volume expansion 1.9e-5 /K (Suzuki
  et al. 1979) and KT 196.5 GPa it used (Table 2, p. 29, while Table 10
  gives 196.4). In `input/yoneda1990_table10.csv`, `_table2.csv`,
  `_density.csv`. Ks = (C11 + 2 C12)/3 and Cs = (C11 - C12)/2 of the table
  hold. Misprint: the C' of Ks of Chang and Barsch is printed 5.15, their
  C' of C11 and C12 give 4.89.
- T. Yamanaka, J. Mineral. Soc. Japan 16 (1983) 221 (single author):
  single crystal X-ray refinements of flame fusion MgAl2O4 at 20, 1230,
  1390 and 1660C, harmonic beta with and without correction for thermal
  diffuse scattering (Table 1, p. 228) and with third and fourth order
  terms (Table 2), in `input/yamanaka1983_table{1,2}.csv`. Misprints: B of
  the octahedral site at 1660C (TDS corrected) printed 2.13, its beta11
  gives 2.24 Aa^2 (all other B follow from their beta within 0.02), and
  gamma123 of the tetrahedral site at 1230C, 222(9) x 1e-6, out of trend
  with -12, 31 and 49. Table 3 (distances, where three differences at
  1230C do not equal anh - h) is not used. The inversion at each
  temperature is not given.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'MGAL2O4|MG-AL2-O4|SPINEL|MGAL|MGO.?AL2O3'`,
  `'MG-AL|AL2O4|AL2-O4|MGO.AL|ALUMINATE'`, `'12-MG-CMP'`, `'13-AL-CMP'`.
  None on spinel.

## Structure

Normal spinel (Fd-3m, origin choice 1): Mg 8a (0,0,0), Al 16d
(5/8,5/8,5/8), O 32e (u,u,u), u=0.3873, a=8.0806 Aa. Bragg cross sections
of the structures compared (CIF files with their own uij shapes, where
given, and the dynamics of the file of `results/`):

| Entry | a [Aa] | u (origin 1) | Inversion | Mean difference to COD 9005767 |
| --- | --- | --- | --- | --- |
| MgAl2O4_sg227_MAS.ncmat | 8.0806 | 0.3873 | 0 | 0.06% (uij) |
| NCrystal 4.4.6 | 8.0806 | 0.3873 | 0 | 0.01% |
| COD 9007115 (Carbonin et al. 2002, X-ray, 298K) | 8.0849 | 0.38699 | 0.24 | 2.14% |
| COD 9001364 (Peterson et al. 1991, neutron, 293K) | 8.08435 | 0.38648 | 0.32 | 2.67% |
| mp-3536 (DFT) | 8.0804 | 0.38872 | 0 | 1.16% |
| COD 5000120 (Yamanaka 1983) | 8.2065 | 0.3855 | 0 | 5.94% |

![Structures compared](results/plots/structures.svg)

COD 9007115 and 9001364 have nearly the same cell (0.05% larger) and O
position (u 0.38699 and 0.38648 against 0.3873), but measured inversion
(Mg and Al exchanged on part of the sites). Treated as normal spinels
their Bragg cross sections are 0.41% and 0.77% from COD 9005767, and
Ishii's structure with inversion 0.24 is 1.95% from it: the differences
are the inversion. They are not listed as compatible (different site
occupancies). The header notes them instead. Only mp-3536 is listed.
Inversion depends on the thermal history of a sample. The file describes
the ordered, normal spinel.

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K (`scripts/phonons.py`, mesh 17x17x17, no
imaginary modes, phonondb in origin choice 2, mapped with
`phonons.match_setting`):

| Site | U11=U22=U33 | U12=U13=U23 | msd per axis | Anisotropy |
| --- | --- | --- | --- | --- |
| Al 16d (-3m) | 0.003349 | -0.000326 | 0.00270 [111], 0.00368 | 0.29 |
| O 32e (3m) | 0.003969 | -0.0002561 | 0.00346 [111], 0.00423 | 0.19 |

Both move least along the 3-fold axis. The effect on Bragg scattering is
small (0.05%):

![uij compared](results/plots/uij.svg)

`check_uij` in `scripts/plots.py` compares the structure factors of
NCrystal (d>0.6 Aa, 1149 hkl) with an independent sum over all atoms with
transformed uij: they agree to 1e-13. Negating the off-diagonal uij of O
gives deviations of up to 0.38.

## Dynamics

The VDOS curves of the file (phonondb of 2018 with OCLIMAX, by K. Ramic)
agree with those of the phonondb entry on NIMS MDR, but the file is a little
softer:

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Mg | 0.00472 | 0.00436 | 0.00428 Aa^2 | 45.36 | 45.68 meV |
| Al | 0.00365 | 0.00342 | 0.00335 Aa^2 | 51.43 | 51.72 meV |
| O | 0.00435 | 0.00404 | 0.00397 Aa^2 | 61.82 | 62.16 meV |

The phonopy column (mesh 17x17x17) is not converged: extrapolated in
1/mesh it equals the phonondb curve column.

![VDOS](results/plots/vdos.svg)

Measured Uiso at room temperature: Carbonin et al. (X-ray) Mg 0.0049, Al
0.0050, O 0.0079, and Peterson et al. (neutron) 0.0030, 0.0089, 0.0067 Aa^2,
both on inverted samples (tetrahedral and octahedral sites with mixed
occupancy). For Mg they lie on both sides of the curves (0.70 and 1.13
times the msd of the proposal). For Al (1.46 and 2.59 times) and O (1.96
and 1.66 times) both refinements are far above both curves (1.37 to 2.43
and 1.54 to 1.82 times those of NCrystal 4.4.6). A likely cause is static
displacements on the sites of mixed occupancy (Mg and Al differ in size),
which raise refined displacements. So they can not decide between curves
that differ by 6 to 8%:

![msd](results/plots/msd.svg)

### Heat capacity

Harmonic Cv per mol of atoms against the measured Cp (mean of Cv/Cp-1 over
the points of Klemme and Ahrens 2007 in each range, uncertainty 0.5%).
Cp - Cv is positive, so Cv above Cp is an error of the curves whatever its
size. At 298.15K it is 0.120 J/(K mol atoms), 0.68% of Cp (T V beta^2 KT
with beta 1.9e-5 /K and KT 196.5 GPa of Yoneda 1990, Table 2). With beta
proportional to Cv (a constant Grueneisen parameter) it is 0.5% of Cp at
250K, so from 250 to 306K a harmonic Cv should be about 0.5 to 0.7% below
Cp:

| Range [K] | 4.3-8 | 8-20 | 20-30 | 30-50 | 50-70 | 70-100 | 100-150 | 150-200 | 200-250 | 250-306 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | -12.6% | +30.7% | +37.5% | +34.0% | +23.4% | +13.3% | +8.8% | +4.7% | +1.7% | -0.7% |
| proposed (phonondb) | -48.1% | -16.0% | +3.5% | +16.4% | +15.5% | +9.7% | +7.0% | +3.7% | +1.0% | -1.1% |
| MP total DOS | -43.5% | +0.2% | +9.8% | +10.2% | +5.7% | +2.6% | +3.0% | +1.3% | -0.6% | -2.3% |

| | NCrystal 4.4.6 | proposed | MP total DOS | measured |
| --- | --- | --- | --- | --- |
| S at 298.15K [J/(K mol atoms)] | 12.11 (+4.8%) | 11.95 (+3.4%) | 11.64 (+0.7%) | 11.56(9) (Klemme), 11.51(6) (King) |
| Debye temperature at 0K [K] | 743 | 902 | (histogram) | 802 to 820 (Cp/T^3, 8 to 30K) |
| Debye temperature of Cv at 10, 20, 50K [K] | 743, 740, 733 | 872, 832, 755 | 818, 800, 777 | |

![Heat capacity against Klemme and Ahrens 2007 and King 1955](results/plots/klemme.svg)

The measured Cp/T^3 gives Debye temperatures of 802 to 806K from 8 to
12K and 817 to 820K from 12 to 30K. Below 8K the points lie above a T^3
law (646K from 4.3 to 6K) and scatter by 7% (rms about a smooth curve),
so that range decides nothing. From 8 to 16K they scatter by 2%, above
90K by up to 1.5%. Against King 1955 (from 54K) the ranking is the same.

The curves of NCrystal 4.4.6 are far too soft from 8 to 100K (Cv 31 to 38%
above Cp from 8 to 50K). The phonondb curves halve that from 30 to 300K,
but are too stiff below 20K (Debye temperature 902K against about 810K).
The MP total DOS (pheasy, the same structure) is closest from 8 to 300K,
but has no partial DOS per element, so it gives no data file. The force
constants of mp-3536, which would, have not been fetched for this material
(`open.json`).

### Zone centre frequencies

The force constants of phonondb give the zone centre modes
(`scripts/gamma.py`, `output/gamma.json`, at the phonondb cell, a=8.1085
Aa, 0.35% above the measured one). They are compared with the infrared
TO and Raman frequencies quoted by Ishii et al. 1982 (in order of
frequency per symmetry, the TO paired as in their text, see Sources).
The measured peaks are marked in the lowest panel of the VDOS plot:

| Mode | MgAl2O4 [cm^-1] | MgO.3Al2O3 (Ishii) | phonondb | phonondb/MgAl2O4-1 |
| --- | --- | --- | --- | --- |
| A1g (Raman) | 772 | 769 | 744.2 | -3.6% |
| Eg (Raman) | 410 | 410 | 397.9 | -3.0% |
| F2g (Raman) | 311 | 310 | 305.3 | -1.8% |
| F2g (Raman) | 492 (very weak) | 490 | 544.3 | +10.6% |
| F2g (Raman) | 671 | 668 | 650.2 | -3.1% |
| F1u (TO) | 305 | 308 | 296.7 | -2.7% |
| F1u (TO) | 485 | 494 | 472.4 | -2.6% |
| F1u (TO) | 428 (very weak) | 569 (very weak) | 568.3 | +32.8% |
| F1u (TO) | 670 | 685 | 662.0 | -1.2% |

phonondb is 1.2 to 3.6% below the seven strong peaks of MgAl2O4 (2.6% on
average), more than the shift between 180 and 300K in the Raman spectra
of MgO.3Al2O3 (essentially identical, p. 66). The four TO of MgO.3Al2O3
are within 4.4% of the phonondb F1u in order, while the very weak 428 of
MgAl2O4 has no F1u of phonondb within 40 cm^-1 and the very weak F2g at
492 is 11% below the one at 544. The measured LO (630 and 855 cm^-1) are
not tested: phonondb has no Born charges, and those of the Materials
Project (with its force constants) have not been fetched.

What this shows: the optic modes of the proposal are about 3% too soft
at the zone centre, which agrees in sign with its entropy at 298.15K
(3.4% too high) and with its Cv above Cp from 20 to 250K. What it cannot
show: the acoustic branches and the dispersion, which set the Cv below
30K (where the proposal is too stiff), the weights of the elements, and
the LO modes. The curves of NCrystal 4.4.6 have no force constants to
test. Their
mean energies are 0.5 to 0.7% below those of phonondb, so their optic
modes are softer still, on average. Neither the proposal nor the
decision changes.

### Elastic constants

The elastic constants of Yoneda 1990 (room temperature) fix the acoustic
branches near Gamma, and with them the VDOS at the lowest energies and the
T^3 law of Cv. Sound velocities (km/s) and the Debye temperature of the T^3
law (mean of v^-3 over 4000 directions, `elastic` in `scripts/plots.py`),
against the acoustic branches of the force constants of phonondb
(`scripts/gamma.py`, at its cell, 0.31% above that of Yoneda):

| | [100] T | [100] L | [110] T1 | [110] T2 | [110] L | [111] T | [111] L | Debye temperature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Yoneda 1990 | 6.578 | 8.892 | 4.221 | 6.578 | 10.223 | 5.128 | 10.630 | 851 K |
| phonondb mp-3536 | 6.194 | 9.140 | 5.032 | 6.194 | 9.825 | 5.446 | 10.045 | 884 K |
| difference | -5.8% | +2.8% | +19.2% | -5.8% | -3.9% | +6.2% | -5.5% | +3.9% |

The shear of (C11-C12)/2 is much too stiff in phonondb (+19% in velocity,
+42% in the constant), that of C44 too soft (-11% in the constant). The
curves themselves, as Debye temperatures of VDOS/E^2 (total, per atom):

| | 2 meV | 3 meV | 4 meV | 6 meV | 8 meV | 12 meV | T^3 law against the elastic constants |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | 743 K | 743 K | 743 K | 743 K | 743 K | 743 K | x1.50 |
| proposed (phonondb) | 902 K | 872 K | 877 K | 856 K | 846 K | 801 K | x0.84 |
| MP total DOS (histogram, 0.63 meV bins) | 841 K | 809 K | 799 K | 800 K | 804 K | 801 K | |

![Low energy VDOS against the elastic constants](results/plots/lowenergy.svg)

The curves of NCrystal 4.4.6 start at 13.5 meV (O 14.5 meV), below which
NCrystal extends them as E^2: a Debye temperature of 743K, 13% below that
of the elastic constants, so their Cv is 50% too high at the lowest
temperatures. The proposal is 2 to 6% too stiff below 5 meV, so its Cv is
16% too low there. Its first point (2 meV) gives 902K, stiffer than the
884K of its own acoustic branches: the DOS of the 61x61x61 mesh
(`dos_mesh` in `output/phonons.json`) is not exact at the lowest
energies. So the T^3 law of the data file is 0.94 times that of its force
constants, on top of their 4% stiffness against the elastic constants. It
matters below about 15K only, not for the msd or the cross sections. The
MP total DOS is 5 to 6% too soft at 3 to 12 meV (closer to the measured
Cp below 20K for that reason). The elastic constants at 0K are somewhat
stiffer than at room temperature (dKs/dT = -0.015 GPa/K, Chang and Barsch
1973 as quoted in Table 2 of Yoneda, so Ks rises by at most 2.3% to 0K),
which widens the gap of the curves of NCrystal 4.4.6 and narrows that of
the proposal a little.

What this says about the measured Cp below 20K: the Debye temperatures of
the Cp/T^3 of Klemme and Ahrens, 802 to 806K from 8 to 12K and 817 to 819K
from 12 to 20K, are below the 851K of the elastic constants, so the
measured Cp from 8 to 20K is 12 to 19% above their T^3 law, and below 8K
it lies above a T^3 law of 646K. Dispersion raises Cv/T^3 with
temperature. In the proposal its Debye temperature of Cv falls only from
884K to 872K at 10K, but its acoustic shear branches are wrong (above), so
this does not show how much dispersion does in the crystal. The measured
points below about 20K may therefore carry a part not from the phonons of
a VDOS with the measured sound velocities (the sample is a powder with an
unmeasured degree of inversion), and the 16% by which the proposal is
below them from 8 to 20K may partly be that part. This is possible, not
shown. The measured elastic constants put the proposal 16% low and the
curves of NCrystal 4.4.6 50% high in the T^3 law, so at the lowest
energies the proposal is the better of the two.

### Displacements at high temperature

Yamanaka 1983 (Table 1, TDS corrected, Ueq = beta11 a^2/(2 pi^2)) against
the msd of the curves at the same temperatures:

| | 20C | 1230C | 1390C | 1660C | rise 1230 to 1660C: measured/NCrystal 4.4.6 | measured/proposed |
| --- | --- | --- | --- | --- | --- | --- |
| Mg (8a) | 0.00784 | 0.02190 | 0.02383 | 0.02723 | 0.87 | 0.95 |
| Al (16d) | 0.00834 | 0.02204 | 0.02417 | 0.02842 | 1.38 | 1.49 |
| O | 0.01118 | 0.02701 | 0.02984 | 0.03395 | 1.34 | 1.46 |
| cations, (Mg + 2 Al)/3 | | | | | 1.18 | 1.28 |
| Ueq/msd of the proposal | 1.80 to 2.77 | 1.11 to 1.60 | 1.09 to 1.60 | 1.08 to 1.57 | | |

At 20C the Ueq are 1.7 to 2.8 times the msd of the curves and about twice
the Uiso of Carbonin et al. and Peterson et al., a temperature independent
excess of the refinement (Yamanaka gives no absorption correction or
sample size in the tables), so only the rise with temperature is compared.
From 1230 to 1660C, where the harmonic msd is proportional to T, the O
rise is 1.34 (NCrystal 4.4.6) and 1.46 (proposed) times the harmonic one,
that of the mean of the cations 1.18 and 1.28. Mg and Al exchange sites on
heating, which lowers the rise of the tetrahedral site and raises that of
the octahedral one, as measured. The excess over the harmonic rise is the
expected one of a hot crystal: the cell grows by 1.6% from 20 to 1660C
(Table 1), which with gamma 1.29 (Yoneda, Table 2) lowers the phonon
energies by about 6% and raises the msd by about 12%, and explicit
anharmonicity adds to it. Both candidates are harmonic, so these data do
not decide between them (the curves of NCrystal 4.4.6 come closer through
the softness which the heat capacity shows to be wrong). Table 2
(anharmonic refinements) gives harmonic parts within 16% of Table 1 (Ueq
of O at 20C 0.0129). Not in the validation plots (the excess at 20C),
shown in the README plot of the msd.

### Choice

Against NIST-JANAF alone (from 100K) both sets of curves are a little soft
(Cv 8 to 11% above Cp at 100K), and its entropy includes 8.075 J/(K mol)
of cation disorder, so it can not test the entropy. The measured Cp from
4K shows the curves of NCrystal 4.4.6 31 to 38% too high from 8 to 50K,
and the calorimetric entropy allows an entropy plot. The phonondb curves
are better than those of NCrystal 4.4.6 from 20 to 300K (beyond the 0.5%
uncertainty) and closer to the elastic constants at the lowest energies,
so they are the proposal (`output/MgAl2O4_sg227_MAS.ncmat`), though too
stiff from 8 to 20K. `results/` keeps the curves of NCrystal 4.4.6, with
a header note on their softness.

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
7). At 100, 200 and 298K the curves of NCrystal 4.4.6 are +10.8%, +3.8%
and +1.1% off, the phonondb curves +8.3%, +3.1% and +0.8% (see Dynamics
for the measured Cp below 100K):

![Heat capacity](results/plots/heatcapacity.svg)

No measured cross sections (EXFOR). The file of NCrystal 4.4.6 and those
of `results/` and `output/` at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file as final: plots of the heat
capacity against Klemme and Ahrens 2007 (4.33 to 305.2K), King 1955 and
NIST-JANAF (4 to 250K, where Cp - Cv reaches the difference between the
two sets of curves), of the entropy against the S298 of Klemme and Ahrens
and of King (the NIST-JANAF entropy includes 8.075 J/(K mol) at 0K,
cation disorder, so it is not shown), of the msd of
each element against the Uiso of Carbonin et al. 2002 (X-ray, 298K) and
Peterson et al. 1991 (neutron, 293K), both of inverted spinels (the
cation sites have mixed occupancy, so their Uiso are only roughly those
of Mg and Al), and of the phonon spectra, and the summary of
`results/summary.md`. The comment of the heat capacity plot gives the
Debye temperatures of the elastic constants of Yoneda 1990 and of the
acoustic branches of phonondb (no plot of ncrystal-datalib shows sound
velocities without measured dispersion, so `lowenergy.svg` stays in this
README). The Ueq of Yamanaka 1983 are left out of the msd plots, with the
reason in their comments. The curves of NCrystal 4.4.6 are an extra data
file (`output/MgAl2O4_sg227_MAS_oclimax.ncmat`, a copy of `results/`),
with the reason in numbers.

## Open issues

- Decision: replace the VDOS curves by those of phonondb mp-3536
  (`output/MgAl2O4_sg227_MAS.ncmat`). Neither agrees with the measured
  heat capacity within its uncertainty. Against the elastic constants of
  Yoneda 1990 the proposal is 2 to 6% too stiff below 5 meV, the curves
  of NCrystal 4.4.6 13% too soft. Replacing the proposal below about 7
  meV by the E^2 law of the elastic constants (851K) would remove the
  first, at the cost of a spliced curve. Not done: splicing is a last
  resort, the measured Cp below 20K may have a part not from the phonons
  (see Elastic constants), and the change hardly matters above 30K. It is
  an option for the maintainer (`open.json`).
- Above 1200C the measured displacements rise 18 to 46% faster than the
  harmonic ones (Yamanaka 1983): no harmonic VDOS describes the hot
  crystal.
- The MP total DOS is closer to the measured heat capacity, but a data
  file needs the force constants of mp-3536, not fetched for this
  material.
  An own DFT calculation is another route. The zone centre optic modes of
  phonondb are 1.2 to 3.6% below the measured infrared and Raman peaks.
  The measured LO need Born charges (Materials Project, with its force
  constants).

- The file is a normal spinel, but real crystals have some inversion, which
  changes Bragg cross sections by about 2%. A decision for the
  maintainer whether a note is enough (it is in the header).
- The file name uses an acronym (FILE_NAMES.md).

## References

- M. Ishii, J. Hiraishi, T. Yamanaka, Phys. Chem. Miner. 8, 64 (1982),
  https://doi.org/10.1007/BF00309015, COD 9005767.
- T. Yamanaka, Thermal movement of atoms in the spinel structure (in
  Japanese), J. Mineral. Soc. Japan 16, 221 (1983),
  https://doi.org/10.2465/gkk1952.16.221, COD 5000120.
- P. Carbonin, F. Martignago, G. Menegazzo, A. Dal Negro, Phys. Chem.
  Miner. 29, 503 (2002), https://doi.org/10.1007/s00269-002-0262-6,
  COD 9007115.
- R. C. Peterson, G. A. Lager, R. L. Hitterman, Am. Mineral. 76, 1455
  (1991), COD 9001364.
- S. Klemme, M. Ahrens, Low-temperature heat capacities of MgAl2O4 and
  spinels of the MgCr2O4-MgAl2O4 solid solution, Phys. Chem. Miner. 34,
  59 (2007), https://doi.org/10.1007/s00269-006-0128-4
- E. G. King, Heat capacities at low temperatures and entropies at
  298.16 K of crystalline calcium and magnesium aluminates, J. Phys. Chem.
  59, 218 (1955), https://doi.org/10.1021/j150525a005
- A. Yoneda, Pressure derivatives of elastic constants of single crystal
  MgO and MgAl2O4, J. Phys. Earth 38, 19 (1990),
  https://doi.org/10.4294/jpe1952.38.19
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  Al-089.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-3536,
  https://mdr.nims.go.jp/datasets/3ea18722-a4c2-4189-a560-cef0d58f4d0f

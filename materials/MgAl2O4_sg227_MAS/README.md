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
- VDOS curves unchanged (policy of this batch). They are too soft: their
  harmonic Cv is 31 to 38% above the measured Cp from 8 to 50K, 13% from 70
  to 100K, the entropy at 298.15K 4.8% above.
- **Proposed** (`output/MgAl2O4_sg227_MAS.ncmat`, a decision for the
  maintainer): the curves of phonondb mp-3536 (PBEsol, NIMS repository)
  computed with phonopy, same structure and uij. Off by half as much from
  20 to 300K (Cv 16% above Cp from 30 to 70K, entropy 3.4% above), but
  too stiff below 20K (16% below Cp from 8 to 20K).
- The file name uses an acronym (listed in FILE_NAMES.md).

## Review of the existing file

Confirmed: COD 5000120 (Yamanaka 1983, "Thermal movement of atoms in the
spinel structure", a=8.2065 Aa, u=0.3855) is not compatible: Bragg cross
sections 5.9% apart, the cell 1.6% larger than the room temperature
measurements (8.080-8.085 Aa). It is the 1660C structure of Table 1 of
the paper (a=8.2065(12) Aa, u=0.3855(1)). The cited source is fine: Ishii, Hiraishi
and Yamanaka 1982 (COD 9005767), the stoichiometric MgO.Al2O3 sample of
their solid solution study, a=8.0806 Aa, u=0.3873 (origin choice 1),
density 3.5818 g/cm3 (the CIF has 3.582). The anisotropic U of that CIF
(0.076-0.110 Aa^2) are exactly 10 times the U from the 20C beta of
Yamanaka 1983, Table 1 (same a and u, before TDS correction), with the sign
of U12 of O flipped: listed in UPSTREAM_ERRORS.md, not used. The thermal
parameters of Ishii et al. (Table 1, p. 65) are labelled beta without a
definition or units (0.0230, 0.0248 and 0.0333 for Mg, Al and O): as
dimensionless beta they would mean B of 6 to 9 Aa^2, so they are not
used either. The phase range 0 to
2408K agrees with NIST-JANAF (melting at 2408K).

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
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'MGAL2O4|MG-AL2-O4|SPINEL|MGAL|MGO.?AL2O3'`,
  `'MG-AL|AL2O4|AL2-O4|MGO.AL|ALUMINATE'`, `'12-MG-CMP'`, `'13-AL-CMP'`.
  None on spinel.

## Structure

Normal spinel (Fd-3m, origin choice 1): Mg 8a (0,0,0), Al 16d
(5/8,5/8,5/8), O 32e (u,u,u), u=0.3873, a=8.0806 Aa. Bragg cross sections
of the structures compared (CIF files with their own uij shapes, where
given, and the dynamics of the new file):

| Entry | a [Aa] | u (origin 1) | Inversion | Mean difference to COD 9005767 |
| --- | --- | --- | --- | --- |
| new file | 8.0806 | 0.3873 | 0 | 0.06% (uij) |
| old file | 8.0806 | 0.3873 | 0 | 0.01% |
| COD 9007115 (Carbonin et al. 2002, X-ray, 298K) | 8.0849 | 0.38699 | 0.24 | 2.14% |
| COD 9001364 (Peterson et al. 1991, neutron, 293K) | 8.08435 | 0.38648 | 0.32 | 2.67% |
| mp-3536 (DFT) | 8.0804 | 0.38872 | 0 | 1.16% |
| COD 5000120 (Yamanaka 1983) | 8.2065 | 0.3855 | 0 | 5.94% |

![Structures compared](results/plots/structures.svg)

COD 9007115 and 9001364 have the same cell (within 0.05%) and O position,
but measured inversion (Mg and Al exchanged on part of the sites). Treated
as normal spinels their Bragg cross sections are 0.41% and 0.77% from COD
9005767, and Ishii's structure with inversion 0.24 is 1.95% from it: the
differences are the inversion. They are not listed as compatible
(different site occupancies). The header notes them instead. Only mp-3536
is listed. Inversion depends on the thermal history of a sample. The
file describes the ordered, normal spinel.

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
occupancy). They scatter around both curves:

![msd](results/plots/msd.svg)

### Heat capacity

Harmonic Cv per mol of atoms against the measured Cp (mean of Cv/Cp-1 over
the points of Klemme and Ahrens 2007 in each range, uncertainty 0.5%).
Cp - Cv is not known here (no thermal expansion data in `input/`), but it
is positive, so Cv above Cp is an error of the curves whatever its size:

| Range [K] | 4.3-8 | 8-20 | 20-30 | 30-50 | 50-70 | 70-100 | 100-150 | 150-200 | 200-250 | 250-306 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| old file | -12.6% | +30.7% | +37.5% | +34.0% | +23.4% | +13.3% | +8.8% | +4.7% | +1.7% | -0.7% |
| proposed (phonondb) | -48.3% | -16.3% | +3.4% | +16.3% | +15.5% | +9.7% | +7.0% | +3.7% | +1.0% | -1.1% |
| MP total DOS | -45.6% | -0.6% | +9.5% | +10.2% | +5.7% | +2.6% | +3.0% | +1.3% | -0.6% | -2.3% |

| | old file | proposed | MP total DOS | measured |
| --- | --- | --- | --- | --- |
| S at 298.15K [J/(K mol atoms)] | 12.11 (+4.8%) | 11.95 (+3.4%) | 11.64 (+0.7%) | 11.56(9) (Klemme), 11.51(6) (King) |
| Debye temperature at 0K [K] | 744 | 902 | (histogram) | 802 to 820 (Cp/T^3, 8 to 30K) |
| Debye temperature of Cv at 10, 20, 50K [K] | 743, 740, 733 | 874, 832, 755 | 821, 801, 778 | |

![Heat capacity against Klemme and Ahrens 2007 and King 1955](results/plots/klemme.svg)

The measured Cp/T^3 gives Debye temperatures of 802 to 806K from 8 to
12K and 817 to 820K from 12 to 30K. Below 8K the points lie above a T^3
law (646K from 4.3 to 6K) and scatter by 7% (rms about a smooth curve),
so that range decides nothing. From 8 to 16K they scatter by 2%, above
90K by up to 1.5%. Against King 1955 (from 54K) the ranking is the same.

The old curves are far too soft from 8 to 100K (Cv 31 to 38% above Cp
from 8 to 50K). The phonondb curves halve that from 30 to 300K, but are
too stiff below 20K (Debye temperature 902K against about 810K). The MP total
DOS (pheasy, the same structure) is closest from 8 to 300K, but has no
partial DOS per element, so it gives no data file. The force constants
of mp-3536, which would, need a Materials Project API key (not in this
environment, `open.json`).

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
Project need its API key.

What this shows: the optic modes of the proposal are about 3% too soft
at the zone centre, which agrees in sign with its entropy at 298.15K
(3.4% too high) and with its Cv above Cp from 20 to 250K. What it cannot
show: the acoustic branches and the dispersion, which set the Cv below
30K (where the proposal is too stiff), the weights of the elements, and
the LO modes. The old curves have no force constants to test. Their
mean energies are 0.5 to 0.7% below those of phonondb, so their optic
modes are softer still, on average. Neither the proposal nor the
decision changes.

### Earlier checks

Earlier the curves were checked against NIST-JANAF only, from 100K, where
both looked a little soft (Cv 8 to 11% above Cp at 100K), and the
entropy could not be checked (NIST-JANAF includes 8.075 J/(K mol) of
cation disorder). The measured Cp from 4K shows the old curves 31 to 38%
too high from 8 to 50K, and the calorimetric entropy allows an entropy
plot. The phonondb curves are clearly better than the old ones over 20 to
300K (beyond the 0.5% uncertainty), so they are the proposal
(`output/MgAl2O4_sg227_MAS.ncmat`). `results/` keeps the curves of
NCrystal 4.4.6, with a header note on their softness.

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
7). At 100, 200 and 298K the old curves are +10.8%, +3.8% and +1.1% off,
the phonondb curves +8.3%, +3.1% and +0.8% (see Dynamics for the measured
Cp below 100K):

![Heat capacity](results/plots/heatcapacity.svg)

No measured cross sections (EXFOR). Old, delivered and proposed file at
293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file as final: plots of the heat
capacity against Klemme and Ahrens 2007 (4.33 to 305.2K), King 1955 and
NIST-JANAF (4 to 500K: above about 400K Cv is below Cp, and the two sets
of curves differ by at most 0.2% up to 1000K), of the entropy against the
S298 of Klemme and Ahrens and of King (the NIST-JANAF entropy includes
8.075 J/(K mol) at 0K, cation disorder, so it is not shown), of the msd of
each element against the Uiso of Carbonin et al. 2002 (X-ray, 298K) and
Peterson et al. 1991 (neutron, 293K), both of inverted spinels (the
cation sites have mixed occupancy, so their Uiso are only roughly those
of Mg and Al), and of the phonon spectra, and the summary of
`results/summary.md`. The old curves are mentioned in the comments only.

## Open issues

- Decision: replace the VDOS curves by those of phonondb mp-3536
  (`output/MgAl2O4_sg227_MAS.ncmat`). Neither agrees with the measured
  heat capacity within its uncertainty.
- The MP total DOS is closer to the measured heat capacity, but a data
  file needs the force constants of mp-3536 (Materials Project API key).
  An own DFT calculation is another route. The zone centre optic modes of
  phonondb are 1.2 to 3.6% below the measured infrared and Raman peaks.
  The measured LO need Born charges (Materials Project, API key).

- The file is a normal spinel, but real crystals have some inversion, which
  changes Bragg cross sections by about 2%. A decision for the
  maintainer whether a note is enough (it is in the header).
- The file name uses an acronym (FILE_NAMES.md).

## References

- M. Ishii, J. Hiraishi, T. Yamanaka, Phys. Chem. Miner. 8, 64 (1982),
  https://doi.org/10.1007/BF00309015, COD 9005767.
- T. Yamanaka, J. Mineral. Soc. Japan 16, 221 (1983),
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
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  Al-089.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-3536,
  https://mdr.nims.go.jp/datasets/3ea18722-a4c2-4189-a560-cef0d58f4d0f

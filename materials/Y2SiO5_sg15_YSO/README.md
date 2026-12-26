# Y2SiO5_sg15_YSO

A quick fix (see `docs/process.md`): cell, positions and header, with
uij from phonondb (already in this folder).

## Summary

Changes of `results/Y2SiO5_sg15_YSO.ncmat` against Y2SiO5_sg15_YSO.ncmat
of NCrystal 4.4.6:

- **Cell**: the measured cell of Maksimov et al. 1970 (COD 1542007):
  a=14.402, b=6.721, c=10.410 Aa, beta=122.201 (C2/c, 15:b1), instead of
  an early DFT (PBE) cell of mp-3520, 4.4% too large in volume. Density
  from 4.267 to 4.454 g/cm3 (+4.4%, literature 4.44-4.45), so cross
  sections per volume 4.4% higher. Bragg edges about 1.2% shorter in
  wavelength (first edge, (200), from 12.333 to 12.187 Aa).
- **Positions** from the PBEsol phonon calculation of phonondb (mp-3520),
  rounded to 4 decimals. They agree within 0.033 Aa (rms 0.020) with the
  single crystal X-ray refinement of Leonyuk et al. 1999 (read). Bragg
  cross sections agree with COD 1542007 within 0.56% on average (NCrystal
  4.4.6: 2.76%), with Leonyuk et al. within 0.93%.
- **uij added** for all 8 sites (monoclinic, all sites anisotropic: 0.44 to
  1.51), shapes at 293K from the same phonondb calculation. They change
  Bragg by 0.60% on average.
- **Header**: phase notes (X2 form, metastable below about 1460K), the
  melting point with its source (Brandle et al. 1986), the wrong "also
  compatible" entries replaced, the agreement with Leonyuk et al. and
  their misprint, notes on the msd of the VDOS against measured ones,
  dead phonondb address and OCLIMAX authors fixed, five references.
- VDOS curves unchanged (same numbers, reformatted by `NCMATComposer`).
  Cross sections per atom off the Bragg edges change little (same VDOS,
  denser cell).

Not changed: the VDOS curves, whose msd at 293K are 24 to 37% above the
X-ray values of Leonyuk et al. (later phonondb curves: 0 to 11%), see
Dynamics and `open.json`.

## Review of the existing file

The file of NCrystal 4.4.6 was the MP structure of 2018 (PBE relaxation, V=890.0 Aa^3,
density 4.267), listed as compatible with COD 1001838 and COD 1542007.
Neither agrees with it:

| Source | V [Aa^3] | Density | Si-O [Aa] | Y-O shortest | Bragg, mean diff. to COD 1542007 |
| --- | --- | --- | --- | --- | --- |
| COD 1542007 (Maksimov et al. 1970) | 852.7 | 4.454 | 1.623-1.655 | 2.152 | |
| COD 1001838 (Michel et al. 1967) | 885.3 | 4.290 | 1.505-1.726 | 2.062 | 4.16% |
| NCrystal 4.4.6 (mp-3520, 2018 PBE) | 890.0 | 4.267 | 1.634-1.663 | 2.224 | 2.76% |
| mp-3520 (current) | 858.4 | 4.424 | 1.616-1.646 | 2.207 | 0.88% |
| phonondb mp-3520 (PBEsol) | 847.6 | 4.481 | | | |
| Leonyuk et al. 1999 (Cr:Y2SiO5, X-ray, RT, y(Y1) corrected) | 847.9 | 4.479 | 1.602-1.636 | 2.199 | 0.84% |
| O'Bryan et al. 1988 (powder cell quoted, 25C) | 850.9 | 4.463 | | | |
| `results/` | 852.7 | 4.454 | 1.623-1.657 | 2.198 | 1.08% (0.56% without uij) |

COD 1001838 (R=0.114) has a 3.8% larger cell and implausible Si-O
distances (1.505 and 1.726 Aa). That is likely the paper itself, not an
error of COD, so it is not listed in UPSTREAM_ERRORS.md. It is dropped
from the header. mp-3520 (current relaxation) is kept as compatible.

The phase range 0 to 2343K is kept: Brandle et al. 1986 (read, Table 1)
give a melting point of 2070C (2343K) for Y2SiO5. Sun et al. 2009 quote
1950C from Levin et al. 1969 (not read). The X1 to X2 transition is at
1190C (1463K), as quoted by Leonyuk et al. 1999: the header says that X2
is metastable below about 1460K.

The cell of Maksimov et al. (Kristallografiya, not read, temperature not
stated in COD) agrees within 0.2% in volume with the powder cell O'Bryan
et al. 1988 quote for undoped Y2SiO5 at 25C (a=14.3797, b=6.7180,
c=10.4077 Aa, beta=122.19, from their ref. 1), and within 0.55% with
Leonyuk et al. 1999 (Cr-doped, a=14.371(3), b=10.388(3), c=6.710(4) Aa,
gamma=122.17(4) in B2/b, V=848(1) Aa^3). It is kept.

## Sources

- COD 1542007: B. A. Maksimov, V. V. Ilyukhin, Yu. A. Kharitonov, N. V.
  Belov, Kristallografiya 15, 926 (1970), in setting I2/a (a=10.41,
  b=6.721, c=12.49 Aa, beta=102.65). Cell used.
- COD 1001838: Michel et al., C. R. Acad. Sci. Paris B 264, 397 (1967).
  Compared only.
- Z. Sun, M. Li, Y. Zhou, J. Eur. Ceram. Soc. 29, 551 (2009): Cp of a
  sintered polycrystal (98% dense, 3 mol% LiYO2 added), laser flash
  against graphite, about 470 to 1170K. The points are only in Fig. 4.
  The fit Eq. (4), Cp = 177.48 + 29.68e-3 T - 59.2e5 T^-2 J/(mol K), is
  compared. No uncertainties given.
- A. Mirzai, A. Ahadi, S. Melin, P. A. T. Olsson, Mech. Mater. 154,
  103739 (2021): DFT (PBE) cell, 3.3% too large, no positions. Its Table
  2 quotes the cell of O'Bryan et al. 1988 rounded (V=848.65 Aa^3).
- H. M. O'Bryan, P. K. Gallagher and G. W. Berkstresser, J. Am. Ceram.
  Soc. 71 (1988) C42, https://doi.org/10.1111/j.1151-2916.1988.tb05779.x
  (read): powder cell of undoped Y2SiO5 (quoted from their ref. 1),
  thermal expansion from 25 to 700C (volume about 17e-6/K).
- N. I. Leonyuk et al., Cryst. Res. Technol. 34 (1999) 1175,
  https://doi.org/10.1002/(SICI)1521-4079(199911)34:9<1175::AID-CRAT1175>3.0.CO;2-2
  (read): single crystal X-ray refinement of Cr:Y2SiO5 at room
  temperature (MoKa, 1300 reflections, R=4.77%, absorption mu=283/cm on
  a sphere of r=0.15 mm), Tables 4 to 6 (cell, positions and Beq,
  distances), typed into `scripts/plots.py` and checked against the page
  image. Two misprints in Table 5 (UPSTREAM_ERRORS.md): y of Y1 is
  printed .3458, but .03458 gives the distances of Table 6 (all 16 of
  Y1, Y2 and Si within 0.001 Aa) and matches the DFT position within
  0.014 Aa. The Beq column lost its leading decimal points (39 for 0.39
  Aa^2, 7 for 0.7 Aa^2).
- C. D. Brandle, A. J. Valentino and G. W. Berkstresser, J. Cryst.
  Growth 79 (1986) 308, https://doi.org/10.1016/0022-0248(86)90454-9
  (read): melting point 2070C (Table 1).
- K. A. Denault et al., ACS Appl. Mater. Interfaces 7 (2015) 7264
  (read): Y2SiO5 in the X1 form (P2_1/c), so not used.
- D. Serrano et al., Phys. Rev. Applied 25 (2026) 044032 (read): Cp of
  Eu:Y2SiO5 from 2 to 250K, figure only.
- mp-3520 (CC BY 4.0), CIF and phonon DOS (pheasy).
- phonondb mp-3520 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/941d3c98-49cb-4c0f-84f0-6d7b6292752b.
  Mesh 15x15x9, 8 slightly imaginary modes (lowest -0.224 THz), ignored.
- EXFOR: no data. Searched for Y2SiO5, YSO, yttrium silicate,
  orthosilicate, Y and Si compound targets (only SiC and Er2O3 found).

## Structure

The Maksimov cell with the phonondb positions. The 15:b1 setting (C 1 2/c
1) is that of NCrystal 4.4.6. Its positions in the Maksimov cell would
also do (0.76%), but give too short Si-O distances (mean 1.624 Aa). The
phonondb positions give 1.642, Maksimov et al. 1.635, Leonyuk et al.
1.618 Aa.

Positions against Leonyuk et al. 1999 (B2/b converted to C2/c by x,
1/2-z, y, which is a, -c, b and an origin shift): Y1 0.014, Y2 0.018, Si
0.008, O 0.010 to 0.033 Aa apart (their O2, O3, O5 are O3, O5, O2 here).
With the measured positions in the Maksimov cell, Bragg changes by 0.52%
on average (0.93% with their cell too). The DFT positions are kept, as
the uij belong to them:

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Y1 | 0.00424 0.00496 0.00705 | 0.52 |
| Y2 | 0.00408 0.00501 0.00883 | 0.80 |
| Si | 0.00359 0.00512 0.00571 | 0.44 |
| O1 | 0.00487 0.00634 0.00847 | 0.55 |
| O2 | 0.00444 0.00774 0.02119 | 1.51 |
| O3 | 0.00489 0.00850 0.01038 | 0.69 |
| O4 | 0.00575 0.00759 0.01634 | 1.07 |
| O5 | 0.00445 0.00804 0.01380 | 1.07 |

The uij change the Bragg cross section by 0.59% on average:

![uij compared](results/plots/uij.svg)

They belong to the listed positions: `compare.check_uij` (structure
factors of NCrystal against a sum over all 64 atoms with the uij
transformed by the operations of spglib, d>0.8 Aa, 1514 hkl) agrees to
2e-13. Negating the off-diagonal uij of O gives deviations of 5.4.

## Dynamics

The curves of the file (phonondb of 2018, PBE, with OCLIMAX, by K. Ramic)
have nearly the same shape as those of the later phonondb entry
(PBEsol), but a little more weight below about 15 meV:

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Y | 0.00701 | 0.00569 | 0.00569 Aa^2 | 22.17 | 23.30 meV |
| Si | 0.00598 | 0.00481 | 0.00481 Aa^2 | 70.21 | 71.68 meV |
| O | 0.01072 | 0.00883 | 0.00885 Aa^2 | 54.65 | 55.90 meV |

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

The file is softer, as expected of the larger PBE cell. The Beq of
Leonyuk et al. 1999 (X-ray, room temperature) as msd:

| msd at 293K [Aa^2] | file | phonondb | Leonyuk et al. (sites) | mean |
| --- | --- | --- | --- | --- |
| Y | 0.00701 | 0.00569 | 0.00494(13), 0.00532(25) | 0.00513 |
| Si | 0.00598 | 0.00481 | 0.00481(63) | 0.00481 |
| O | 0.01072 | 0.00883 | 0.0046(16), 0.0089(25), 0.0076(13), 0.0089(13), 0.0101(25) | 0.00800 |

The file is 37, 24 and 34% above, phonondb 11, 0 and 10%. X-ray Beq can
be low from absorption corrections (here mu r = 4.2) and the crystal is
Cr-doped, but the difference is large. No neutron spectra of Y2SiO5 were
found. The only measured heat capacity starts at 473K (Sun et al. 2009),
where the Cv of the two differ by 0.5% (172.3 and 171.4 J/(K mol
Y2SiO5)), and by 0.3% or less above 673K:

![Heat capacity](results/plots/heatcapacity.svg)

Against the fit of Sun et al., both are 4% above Cp at 473K (Cp must
exceed Cv, so the low end of the data is doubtful), within 0.2% at 673K,
and 3 and 5% below at 873 and 1073K (Cp - Cv and anharmonicity).
The curves are kept: re-evaluating the dynamics is outside a quick fix,
and the decision rests on one X-ray study (question in `open.json`).
`output/Y2SiO5_sg15_YSO_phonondb.ncmat` has the phonondb curves instead,
shown on the validation page on request. The MP (pheasy) total VDOS is
shown as a third calculation.

## Validation

On the validation page (`results/datalib/`):

- msd of Y and Si, and of O, against the Beq of the sites of Leonyuk et
  al. 1999 (two plots).
- heat capacity: the fit of Sun et al. 2009 (Eq. 4, 473 to 1173K,
  values of a fit, shown as calculated), per mol of Y2SiO5 (divide_by
  8).
- the VDOS (no measured spectrum).
- the phonondb curves as an extra data file.

Missing: neutron cross sections (none in EXFOR), a heat capacity below
470K (Serrano et al. 2026, figure only), any measured phonon spectrum.

Files of NCrystal 4.4.6 and of `results/` at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

## Open issues

- VDOS curves of the file or of the later phonondb entry (question in
  `open.json`): the X-ray msd favour phonondb.
- The file name uses an acronym (see FILE_NAMES.md).
- At 20K NCrystal warns that the uij shape of O (O2: largest/smallest msd
  4.78 at 293K) is only reproduced up to 4.07 by the VDOS: the shapes are
  for 293K. Harmless, as for MgD2.

## References

- B. A. Maksimov, V. V. Ilyukhin, Yu. A. Kharitonov, N. V. Belov,
  Kristallografiya 15, 926 (1970), COD 1542007.
- N. I. Leonyuk et al., Cryst. Res. Technol. 34 (1999) 1175,
  https://doi.org/10.1002/(SICI)1521-4079(199911)34:9<1175::AID-CRAT1175>3.0.CO;2-2
- C. D. Brandle, A. J. Valentino, G. W. Berkstresser, J. Cryst. Growth
  79 (1986) 308, https://doi.org/10.1016/0022-0248(86)90454-9
- Z. Sun, M. Li, Y. Zhou, J. Eur. Ceram. Soc. 29, 551 (2009),
  https://doi.org/10.1016/j.jeurceramsoc.2008.07.026
- A. Mirzai, A. Ahadi, S. Melin, P. A. T. Olsson, Mech. Mater. 154,
  103739 (2021), https://doi.org/10.1016/j.mechmat.2020.103739
- A. Togo, phonondb, mp-3520,
  https://mdr.nims.go.jp/datasets/941d3c98-49cb-4c0f-84f0-6d7b6292752b
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
